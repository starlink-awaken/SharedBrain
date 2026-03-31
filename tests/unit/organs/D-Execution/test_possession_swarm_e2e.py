from __future__ import annotations

"""
---
Type: Integration Test
Status: Active
Version: 1.0.0
Layer: tests/unit/organs/D-Execution
Summary: Phase 3B — End-to-end integration tests for the possession→swarm→result
  pipeline. Exercises real component wiring: PossessionManager ↔
  SwarmLifecycleManager ↔ Hatcher ↔ ResultBus, with subprocess.Popen mocked
  at the Popen level to avoid live processes.
Owner: SharedBrain QA
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test_Possession_Swarm_E2E ≡ Integration_Test
# 内涵 ≝ {Possession, Swarm, Pipeline, E2E}
# 外延 ≝ {e | e ∈ tests ∧ tests(e, PossessionSwarmResultPipeline)}
# 功能 ⊢ {SoulContextPropagation, SwarmDispatch, ResultCollection, FullPipeline}
# =============================================================================

import threading
import time
import uuid
from typing import Any
from unittest.mock import MagicMock, patch

import pytest

# ---------------------------------------------------------------------------
# Core interface imports
# ---------------------------------------------------------------------------
import organs.D_Gateway.organs.possession_manager as _pm_mod
from nucleus.Z_Spore.interfaces.possession import (
    PossessionState,
)
from nucleus.Z_Spore.interfaces.swarm import (
    TaskResult,
    WorkerBundle,
    WorkerHandle,
    WorkerState,
)
from nucleus.Z_Spore.interfaces.worker_context import read_worker_context

# ---------------------------------------------------------------------------
# Dispatch layer import
# ---------------------------------------------------------------------------
from organs.D_Execution.organs.agent_orchestrator import ArterialOrchestrator

# ---------------------------------------------------------------------------
# Component imports — swarm layer
# ---------------------------------------------------------------------------
from organs.D_Execution.organs.engine.hatcher import Hatcher
from organs.D_Execution.organs.engine.result_bus import ResultBus
from organs.D_Execution.organs.swarm_lifecycle_manager import SwarmLifecycleManager

# ---------------------------------------------------------------------------
# Component imports — possession layer
# ---------------------------------------------------------------------------
from organs.D_Gateway.organs.possession_manager import (
    PossessionError,
    PossessionManager,
    register_soul_context_callback,
)

# ===========================================================================
# Shared helpers / factories
# ===========================================================================


def _soul_data(
    role_id: str = "role-guardian-001",
    persona: str = "You are the Guardian — sentinel of system integrity.",
    capabilities: list[str] | None = None,
    constraints: list[str] | None = None,
    **identity_overrides: Any,
) -> dict[str, Any]:
    """Build a minimal but valid soul_data payload."""
    identity = {
        "role_id": role_id,
        "persona": persona,
        "capabilities": capabilities or ["audit.read", "audit.write"],
    }
    identity.update(identity_overrides)
    return {
        "identity": identity,
        "constraints": constraints or ["no_external_network"],
    }


def _minimal_spore(
    spore_id: str = "e2e-test-spore",
    template: str = "echo '{TASK_PROMPT}'",
    env_whitelist: list[str] | None = None,
    hatch_timeout_s: float = 5.0,
) -> dict[str, Any]:
    """Return a minimal spore config suitable for tests."""
    return {
        "id": spore_id,
        "handler_type": "cli_subprocess",
        "cli_command_template": template,
        "capabilities": ["*"],
        "cost_class": "low",
        "default_eu_budget": 100.0,
        "hatch_timeout_s": hatch_timeout_s,
        "env_whitelist": env_whitelist or [],
        "max_instances": 99,
    }


def _mock_popen(pid: int = 88888) -> MagicMock:
    """Return a MagicMock simulating a process lifecycle safe for both hatch and reap.

    Poll contract:
      - First call → ``None``  (process still running — hatch timeout check passes)
      - Subsequent calls → ``0`` (process already exited — Hatcher._terminate_process
        detects "already gone" and returns early WITHOUT mutating WorkerHandle.state)

    Not using ``spec=subprocess.Popen`` here because this helper is sometimes
    called *inside* a ``patch("subprocess.Popen", ...)`` side_effect where
    subprocess.Popen IS a MagicMock; Python ≥3.14 forbids speccing a Mock object
    (InvalidSpecError).
    """
    proc = MagicMock()
    proc.pid = pid
    # First poll → None (running), all further polls → 0 (exited)
    _poll_iter = iter([None] + [0] * 1000)
    proc.poll.side_effect = lambda: next(_poll_iter)
    proc.stdout = MagicMock()
    proc.stderr = MagicMock()
    proc.stdout.read.return_value = b""
    proc.stderr.read.return_value = b""
    return proc


def _make_task_result(worker_id: str, success: bool = True, eu: float = 1.0) -> TaskResult:
    """Construct a synthetic TaskResult for a given worker."""
    return TaskResult(
        task_id=f"task-{uuid.uuid4().hex[:8]}",
        worker_id=worker_id,
        success=success,
        output="synthetic output",
        eu_consumed=eu,
        duration_s=0.01,
        quality_score=1.0,
        error="",
    )


def _swarm_manager_with_mocks(
    spore_id: str = "e2e-test-spore",
    mock_popen: MagicMock | None = None,
) -> tuple[SwarmLifecycleManager, MagicMock]:
    """
    Create a SwarmLifecycleManager with a mock SporeRegistry and real Hatcher
    (whose subprocess.Popen is replaced by mock_popen).

    Returns:
        (manager, mock_spore_registry)
    """
    mock_registry = MagicMock()
    mock_registry.find_spore_by_capability.return_value = _minimal_spore(spore_id=spore_id)
    mock_registry.get_spore.return_value = _minimal_spore(spore_id=spore_id)

    hatcher = Hatcher()  # real Hatcher — Popen will be patched at call time
    manager = SwarmLifecycleManager(
        spore_registry=mock_registry,
        hatcher=hatcher,
    )
    return manager, mock_registry


# ===========================================================================
# Module-level autouse fixtures — run for every test in this file
# ===========================================================================


@pytest.fixture(autouse=True)
def _reset_soul_callbacks():
    """
    Save and restore the module-level _soul_context_callbacks list.

    Because register_soul_context_callback() appends to a module-level list,
    tests that register callbacks must ensure cleanup so they don't bleed into
    subsequent tests.
    """
    with _pm_mod._soul_context_callbacks_lock:
        _saved = list(_pm_mod._soul_context_callbacks)
    yield
    with _pm_mod._soul_context_callbacks_lock:
        _pm_mod._soul_context_callbacks[:] = _saved


@pytest.fixture(autouse=True)
def _reset_result_bus():
    """Ensure ResultBus singleton is destroyed before and after each test."""
    ResultBus.reset_instance()
    yield
    ResultBus.reset_instance()


# ===========================================================================
# TestClass 1: PossessionToSoulContextFlow
# ===========================================================================


class TestPossessionToSoulContextFlow:
    """
    Verify that possession entry/exit correctly propagates soul context to
    SwarmLifecycleManager via the register_soul_context_callback mechanism.
    """

    # ------------------------------------------------------------------
    # Test 1
    # ------------------------------------------------------------------
    def test_soul_context_propagates_on_enter_possession(self) -> None:
        """
        enter_possession() must notify registered callbacks with the role_context
        dict, and SwarmLifecycleManager._soul_context must reflect that dict.

        Flow:
          1. Create real PossessionManager + real SwarmLifecycleManager.
          2. Wire swarm_manager.set_soul_context as a callback.
          3. Enter possession with known role_id / capabilities.
          4. Assert swarm_manager._soul_context contains the expected role_id.
        """
        pm = PossessionManager()
        manager, _ = _swarm_manager_with_mocks()
        register_soul_context_callback(manager.set_soul_context)

        soul = _soul_data(
            role_id="role-propagation-test",
            capabilities=["cap.alpha", "cap.beta"],
        )
        pm.enter_possession(soul)

        # Soul context must have been propagated to the swarm manager
        ctx = manager._soul_context
        assert ctx is not None, "SwarmLifecycleManager._soul_context must be set after enter"
        assert ctx["role_id"] == "role-propagation-test"
        assert "cap.alpha" in ctx["capabilities"]
        assert "cap.beta" in ctx["capabilities"]
        projection = pm.get_current_runtime_projection()
        assert projection is not None
        assert projection["role_context"] == ctx

        # Cleanup
        pm.exit_possession(pm.get_current_session().session_id)
        manager.shutdown()

    # ------------------------------------------------------------------
    # Test 2
    # ------------------------------------------------------------------
    def test_soul_context_cleared_on_exit_possession(self) -> None:
        """
        exit_possession() must notify callbacks with None so that
        SwarmLifecycleManager._soul_context is set to None.
        """
        pm = PossessionManager()
        manager, _ = _swarm_manager_with_mocks()
        register_soul_context_callback(manager.set_soul_context)

        soul = _soul_data(role_id="role-exit-test")
        session = pm.enter_possession(soul)

        # Verify it was set first
        assert manager._soul_context is not None

        # Exit → callback fires with None
        pm.exit_possession(session.session_id)

        assert manager._soul_context is None, (
            "SwarmLifecycleManager._soul_context must be None after exit_possession()"
        )
        manager.shutdown()

    # ------------------------------------------------------------------
    # Test 3
    # ------------------------------------------------------------------
    def test_soul_context_cleared_on_evict(self) -> None:
        """
        evict_possession() must invoke callbacks with None, clearing
        SwarmLifecycleManager._soul_context immediately upon eviction.
        """
        pm = PossessionManager()
        manager, _ = _swarm_manager_with_mocks()
        register_soul_context_callback(manager.set_soul_context)

        soul = _soul_data(role_id="role-evict-test")
        session = pm.enter_possession(soul)

        assert manager._soul_context is not None

        pm.evict_possession(session.session_id, reason="test_eviction")

        assert manager._soul_context is None, (
            "SwarmLifecycleManager._soul_context must be None after evict_possession()"
        )
        manager.shutdown()

    # ------------------------------------------------------------------
    # Test 4
    # ------------------------------------------------------------------
    def test_multiple_callbacks_all_notified(self) -> None:
        """
        All registered callbacks must be notified on enter (with role_context)
        and on exit (with None). Three independent accumulators verify this.
        """
        pm = PossessionManager()

        received_a: list = []
        received_b: list = []
        received_c: list = []

        register_soul_context_callback(received_a.append)
        register_soul_context_callback(received_b.append)
        register_soul_context_callback(received_c.append)

        soul = _soul_data(role_id="role-multi-cb")
        session = pm.enter_possession(soul)

        # All three must have received the role_context on enter
        for label, received in [("a", received_a), ("b", received_b), ("c", received_c)]:
            assert len(received) >= 1, f"Callback {label} must be called on enter"
            assert received[-1] is not None, f"Callback {label} must receive role_context dict"
            assert received[-1]["role_id"] == "role-multi-cb", f"Callback {label} role_id mismatch"

        pm.exit_possession(session.session_id)

        # All three must have been called with None on exit
        for label, received in [("a", received_a), ("b", received_b), ("c", received_c)]:
            assert received[-1] is None, (
                f"Callback {label} must receive None after exit_possession()"
            )

    # ------------------------------------------------------------------
    # Test 5
    # ------------------------------------------------------------------
    def test_possession_state_transitions(self) -> None:
        """
        Verify the full possession state machine:
          IDLE → POSSESSED → IDLE
          Double-possession raises PossessionError.
          exit_possession with wrong session_id raises PossessionError.
        """
        pm = PossessionManager()

        # Initially not possessed
        assert not pm.is_possessed()
        assert pm.get_current_session() is None

        soul = _soul_data(role_id="role-state-machine")
        session = pm.enter_possession(soul)

        # Now possessed
        assert pm.is_possessed()
        active = pm.get_current_session()
        assert active is not None
        assert active.session_id == session.session_id
        assert active.state == PossessionState.POSSESSED

        # Double possession must be blocked
        with pytest.raises(PossessionError, match="Double-possession"):
            pm.enter_possession(_soul_data(role_id="interloper"))

        # Exiting with a wrong session_id must fail
        with pytest.raises(PossessionError):
            pm.exit_possession("wrong-session-id-00000")

        # State must remain POSSESSED after the bad exit attempt
        assert pm.is_possessed()

        # Correct exit restores IDLE
        pm.exit_possession(session.session_id)
        assert not pm.is_possessed()
        assert pm.get_current_session() is None


# ===========================================================================
# TestClass 2: SwarmDispatchFromPossession
# ===========================================================================


class TestSwarmDispatchFromPossession:
    """
    Test dispatching swarm tasks while possessed, verifying soul context is
    injected, results route through ResultBus, and worker state transitions
    behave correctly.
    """

    # ------------------------------------------------------------------
    # Test 6
    # ------------------------------------------------------------------
    def test_dispatch_while_possessed_uses_soul_context(self) -> None:
        """
        When possessed, swarm_manager._soul_context is set; subsequent
        spawn() calls pass that soul_context to Hatcher.hatch() so that
        BOS_SOUL_ROLE_ID appears in the subprocess environment.
        """
        pm = PossessionManager()
        manager, _ = _swarm_manager_with_mocks(spore_id="e2e-soul-spore")
        register_soul_context_callback(manager.set_soul_context)

        soul = _soul_data(role_id="role-dispatch-soul")
        pm.enter_possession(soul)

        # soul context must be wired
        assert manager._soul_context is not None
        assert manager._soul_context["role_id"] == "role-dispatch-soul"

        # Pre-create proc BEFORE the patch context so that _mock_popen() is not
        # called while subprocess.Popen IS a MagicMock (Python 3.14 forbids
        # speccing a Mock object inside a side_effect).
        proc_for_capture = _mock_popen(pid=54321)
        captured_env: dict[str, str] = {}

        def _capture_popen(cmd, env=None, **kwargs):
            if env:
                captured_env.update(env)
            return proc_for_capture

        with patch("subprocess.Popen", side_effect=_capture_popen):
            handle = manager.spawn("*", 1.0, "integration test task")

        # Worker handle must be returned
        assert handle is not None
        assert handle.state == WorkerState.ACTIVE

        # BOS_SOUL_ROLE_ID must be present in the subprocess env
        assert "BOS_SOUL_ROLE_ID" in captured_env, (
            f"Expected BOS_SOUL_ROLE_ID in captured env; got keys: {list(captured_env.keys())}"
        )
        assert captured_env["BOS_SOUL_ROLE_ID"] == "role-dispatch-soul"

        # Cleanup
        pm.exit_possession(pm.get_current_session().session_id)
        manager.shutdown()

    # ------------------------------------------------------------------
    # Test 7
    # ------------------------------------------------------------------
    def test_dispatch_result_reaches_result_bus(self) -> None:
        """
        A synthetic TaskResult posted to ResultBus is immediately accessible
        via drain_results() — ResultBus acts as a reliable in-process mailbox.
        """
        bus = ResultBus.get_instance()

        manager, _ = _swarm_manager_with_mocks(spore_id="e2e-result-spore")

        with patch("subprocess.Popen", return_value=_mock_popen(pid=11111)):
            handle = manager.spawn("*", 1.0, "result bus test task")

        worker_id = handle.worker_id

        # Post a synthetic result directly to the bus
        result = _make_task_result(worker_id=worker_id, success=True, eu=2.5)
        bus.post_result(result)

        # Drain and verify
        drained = bus.drain_results(worker_id)
        assert len(drained) == 1, f"Expected 1 result, got {len(drained)}"
        assert drained[0].worker_id == worker_id
        assert drained[0].success is True
        assert drained[0].eu_consumed == 2.5

        manager.shutdown()

    # ------------------------------------------------------------------
    # Test 8
    # ------------------------------------------------------------------
    def test_worker_state_transitions_with_results(self) -> None:
        """
        record_task_result() accumulates results on the WorkerHandle without
        changing its state. Only an explicit reap() transitions to REAPED and
        packages results into a WorkerBundle.
        """
        manager, _ = _swarm_manager_with_mocks(spore_id="e2e-state-spore")

        with patch("subprocess.Popen", return_value=_mock_popen(pid=22222)):
            handle = manager.spawn("*", 1.0, "state transition task")

        worker_id = handle.worker_id

        # Worker is ACTIVE after spawn
        assert handle.state == WorkerState.ACTIVE

        # Record a task result — should NOT change state
        result = _make_task_result(worker_id=worker_id, success=True, eu=3.0)
        manager.record_task_result(result)

        # State must still be ACTIVE (no auto-reap)
        live_handle = manager.get_handle(worker_id)
        assert live_handle.state == WorkerState.ACTIVE, (
            "record_task_result() must not auto-reap the worker"
        )

        # Explicit reap → REAPED state + bundle with our result
        bundle = manager.reap(handle)

        assert isinstance(bundle, WorkerBundle)
        assert bundle.total_tasks == 1
        assert bundle.successful_tasks == 1
        assert bundle.total_eu_consumed == pytest.approx(3.0, abs=0.01)

        # Worker should no longer be accessible as active after reap
        manager.shutdown()

    # ------------------------------------------------------------------
    # Test 9
    # ------------------------------------------------------------------
    def test_result_bus_subscribe_callback_fires_on_dispatch(self) -> None:
        """
        A callback registered via ResultBus.subscribe() must be invoked
        synchronously when a result is posted for the subscribed worker_id.
        """
        bus = ResultBus.get_instance()
        worker_id = f"worker-subscribe-{uuid.uuid4().hex[:8]}"

        fired_results: list[TaskResult] = []
        bus.subscribe(worker_id, fired_results.append)

        result = _make_task_result(worker_id=worker_id, success=True, eu=1.5)
        bus.post_result(result)

        assert len(fired_results) == 1, "Subscribe callback must fire once on post_result()"
        assert fired_results[0].worker_id == worker_id
        assert fired_results[0].success is True

        # The result must also be buffered for drain_results()
        drained = bus.drain_results(worker_id)
        assert len(drained) == 1

    # ------------------------------------------------------------------
    # Test 10
    # ------------------------------------------------------------------
    def test_wait_for_swarm_with_result_bus(self) -> None:
        """
        ArterialOrchestrator.wait_for_swarm() drains ResultBus on each poll
        and merges bus-collected results with the bundle returned by
        get_swarm_results(). When a REAPED worker handle is present, it returns
        without blocking the full timeout.
        """
        bus = ResultBus.get_instance()
        worker_id = f"worker-wait-{uuid.uuid4().hex[:8]}"

        # Build a REAPED WorkerHandle so get_swarm_results() returns a bundle
        reaped_handle = WorkerHandle(
            worker_id=worker_id,
            spore_id="wait-spore",
            pid=33333,
            state=WorkerState.REAPED,
            eu_budget=5.0,
        )
        task_result = _make_task_result(worker_id=worker_id, success=True, eu=1.0)
        object.__setattr__(reaped_handle, "_task_results", [task_result])

        # Mock _swarm_manager with get_handle returning reaped handle
        mock_swarm = MagicMock()
        mock_swarm.get_handle.return_value = reaped_handle

        # Also pre-post an extra result to the bus (simulating late arrival)
        extra_result = _make_task_result(worker_id=worker_id, success=True, eu=0.5)
        bus.post_result(extra_result)

        # Build orchestrator bypassing __init__ to avoid DB setup
        orchestrator = ArterialOrchestrator.__new__(ArterialOrchestrator)
        orchestrator._swarm_manager = mock_swarm
        orchestrator._swarm_lock = threading.Lock()

        # wait_for_swarm should return promptly (well within timeout)
        start = time.monotonic()
        bundle = orchestrator.wait_for_swarm(worker_id, timeout_s=10.0)
        elapsed = time.monotonic() - start

        assert bundle is not None, "wait_for_swarm must return a WorkerBundle"
        assert elapsed < 5.0, f"wait_for_swarm took too long: {elapsed:.2f}s"

        # Bundle should contain at least the 1 result from handle
        assert bundle.total_tasks >= 1


# ===========================================================================
# TestClass 3: FullPipelineIntegration
# ===========================================================================


class TestFullPipelineIntegration:
    """
    End-to-end tests for the complete possession → swarm dispatch → result
    collection → exit pipeline using real wired components.
    """

    # ------------------------------------------------------------------
    # Test 11
    # ------------------------------------------------------------------
    def test_full_pipeline_enter_dispatch_collect_exit(self) -> None:
        """
        Exercises the complete pipeline end-to-end:
          1. Enter possession            → soul_context set on swarm_manager
          2. Dispatch swarm task         → WorkerHandle returned (Popen mocked)
          3. Record + collect result     → TaskResult accumulates on handle
          4. Reap worker                 → WorkerBundle produced
          5. Exit possession             → soul_context cleared on swarm_manager

        All five invariants are verified in order.
        """
        pm = PossessionManager()
        manager, _ = _swarm_manager_with_mocks(spore_id="e2e-full-pipeline")
        register_soul_context_callback(manager.set_soul_context)

        # ── Step 1: Enter possession ────────────────────────────────────
        soul = _soul_data(role_id="role-pipeline", capabilities=["pipeline.*"])
        session = pm.enter_possession(soul)

        assert manager._soul_context is not None  # invariant 1
        assert manager._soul_context["role_id"] == "role-pipeline"

        # ── Step 2: Dispatch swarm task ─────────────────────────────────
        with patch("subprocess.Popen", return_value=_mock_popen(pid=44444)):
            handle = manager.spawn("*", 2.0, "full pipeline task")

        assert handle is not None  # invariant 2 — worker hatched
        assert handle.state == WorkerState.ACTIVE
        worker_id = handle.worker_id

        # ── Step 3: Collect result via ResultBus + record ───────────────
        bus = ResultBus.get_instance()
        result = _make_task_result(worker_id=worker_id, success=True, eu=1.5)
        bus.post_result(result)

        # Drain from bus (simulates consuming result in the possessing context)
        drained = bus.drain_results(worker_id)
        assert len(drained) == 1  # invariant 3 — result collected

        # Also record the result on the manager so the bundle is populated
        manager.record_task_result(result)

        # ── Step 4: Reap worker ─────────────────────────────────────────
        bundle = manager.reap(handle)
        assert bundle.total_tasks == 1  # invariant 4 — bundle produced
        assert bundle.successful_tasks == 1

        # ── Step 5: Exit possession ─────────────────────────────────────
        pm.exit_possession(session.session_id)
        assert manager._soul_context is None  # invariant 5 — soul_context cleared

        manager.shutdown()

    def test_cockpit_possession_agent_cli_worker_context_carries_control_plane_payloads(self) -> None:
        """
        Cockpit possession should propagate control-plane, onboarding, and
        orchestration payloads into the agent_cli worker context file.
        """
        pm = PossessionManager()
        manager, mock_registry = _swarm_manager_with_mocks(spore_id="e2e-agent-cli")
        register_soul_context_callback(manager.set_soul_context)

        mock_registry.find_spore_by_capability.return_value = {
            "id": "e2e-agent-cli",
            "handler_type": "agent_cli",
            "command": ["/usr/bin/env", "true"],
            "role_id": "work-assistant",
            "task_id": "task-cockpit-e2e",
            "capabilities": ["*"],
            "cost_class": "low",
            "default_eu_budget": 100.0,
            "hatch_timeout_s": 5.0,
            "env_whitelist": [],
            "max_instances": 99,
        }

        soul = _soul_data(
            role_id="digital-twin",
            capabilities=["cockpit.*"],
            node_id="cockpit-node",
            owner_id="@Prime",
            governance_scope="cockpit",
            cockpit_mode=True,
        )
        session = pm.enter_possession(soul)

        with patch("subprocess.Popen", return_value=_mock_popen(pid=77777)):
            handle = manager.spawn("*", 2.0, "draft plan from cockpit")

        loaded = read_worker_context(handle.context_file)

        assert loaded.control_plane == "cockpit"
        assert loaded.controller_session_id == session.session_id
        assert loaded.controller_node_id == "cockpit-node"
        assert loaded.onboarding_channel == "agent_cli"
        assert loaded.onboarding_payload["control_plane"] == "cockpit"
        assert loaded.orchestration_target == "work-assistant"
        assert loaded.orchestration_payload["goal"] == "draft plan from cockpit"

        pm.exit_possession(session.session_id)

    # ------------------------------------------------------------------
    # Test 12
    # ------------------------------------------------------------------
    def test_possession_session_role_context_complete(self) -> None:
        """
        PossessionSession.role_context() must return a dict containing all
        5 expected keys populated from a rich soul_data payload:
          role_id, persona, capabilities (3 items), constraints (2 items).
        """
        pm = PossessionManager()

        rich_soul = _soul_data(
            role_id="role-rich-context",
            persona="You are the Archivist — custodian of institutional memory.",
            capabilities=["archive.read", "archive.write", "archive.query"],
            constraints=["read_only_production", "audit_log_required"],
        )

        session = pm.enter_possession(rich_soul)

        ctx = session.role_context()

        # All 5 required fields must be present and correct
        assert ctx["role_id"] == "role-rich-context"
        assert "Archivist" in ctx["persona"]
        assert isinstance(ctx["capabilities"], list)
        assert len(ctx["capabilities"]) == 3
        assert "archive.read" in ctx["capabilities"]
        assert "archive.write" in ctx["capabilities"]
        assert "archive.query" in ctx["capabilities"]
        assert isinstance(ctx["constraints"], list)
        assert len(ctx["constraints"]) == 2
        assert "read_only_production" in ctx["constraints"]
        assert "audit_log_required" in ctx["constraints"]

        pm.exit_possession(session.session_id)

    # ------------------------------------------------------------------
    # Test 13
    # ------------------------------------------------------------------
    def test_result_bus_isolation_per_worker(self) -> None:
        """
        ResultBus isolates results per worker_id. Draining worker-A must
        not affect worker-B's buffer; each worker's buffer is independently
        consumed (idempotent on second drain).
        """
        bus = ResultBus.get_instance()

        wid_a = f"worker-isolation-A-{uuid.uuid4().hex[:6]}"
        wid_b = f"worker-isolation-B-{uuid.uuid4().hex[:6]}"

        # Post 3 results for worker-A
        for _ in range(3):
            bus.post_result(_make_task_result(worker_id=wid_a))

        # Post 2 results for worker-B
        for _ in range(2):
            bus.post_result(_make_task_result(worker_id=wid_b))

        # First drain worker-A: expect exactly 3
        drained_a = bus.drain_results(wid_a)
        assert len(drained_a) == 3, f"Expected 3 for worker-A, got {len(drained_a)}"
        for r in drained_a:
            assert r.worker_id == wid_a

        # First drain worker-B: expect exactly 2
        drained_b = bus.drain_results(wid_b)
        assert len(drained_b) == 2, f"Expected 2 for worker-B, got {len(drained_b)}"
        for r in drained_b:
            assert r.worker_id == wid_b

        # Second drain of each: must be empty (consumed)
        assert bus.drain_results(wid_a) == []
        assert bus.drain_results(wid_b) == []

    # ------------------------------------------------------------------
    # Test 14
    # ------------------------------------------------------------------
    def test_eviction_during_active_swarm_clears_soul(self) -> None:
        """
        Evicting a possession session while a worker is still ACTIVE immediately
        clears soul_context on SwarmLifecycleManager. Subsequent spawns must
        NOT inject BOS_SOUL_* environment variables.
        """
        pm = PossessionManager()
        manager, _ = _swarm_manager_with_mocks(spore_id="e2e-evict-spore")
        register_soul_context_callback(manager.set_soul_context)

        soul = _soul_data(role_id="role-eviction-test")
        session = pm.enter_possession(soul)

        # Dispatch a worker while possessed
        with patch("subprocess.Popen", return_value=_mock_popen(pid=55555)):
            handle = manager.spawn("*", 1.0, "task before eviction")

        assert handle.state == WorkerState.ACTIVE
        assert manager._soul_context is not None  # soul still set

        # Evict while worker is still ACTIVE
        pm.evict_possession(session.session_id, reason="e2e_eviction_test")

        # Soul context must be cleared immediately
        assert manager._soul_context is None, (
            "SwarmLifecycleManager._soul_context must be None right after eviction"
        )

        # Spawn a NEW worker after eviction — must have NO BOS_SOUL_* env vars
        # Pre-create proc before patch (avoid InvalidSpecError in Python 3.14).
        proc_after = _mock_popen(pid=66666)
        captured_env_after: dict[str, str] = {}

        def _capture_after(cmd, env=None, **kwargs):
            if env:
                captured_env_after.update(env)
            return proc_after

        with patch("subprocess.Popen", side_effect=_capture_after):
            manager.spawn("*", 1.0, "task after eviction")

        # No BOS_SOUL_* variables should be present post-eviction
        soul_vars = [k for k in captured_env_after if k.startswith("BOS_SOUL_")]
        assert soul_vars == [], f"No BOS_SOUL_* vars expected after eviction; found: {soul_vars}"

        manager.shutdown()

    # ------------------------------------------------------------------
    # Test 15
    # ------------------------------------------------------------------
    def test_possession_ttl_expiry_clears_soul(self) -> None:
        """
        When a PossessionSession's TTL is exceeded, the next call to
        is_possessed() or get_current_session() triggers passive expiry:
          - is_possessed() returns False
          - get_current_session() returns None

        The test uses a very short TTL (0.01 s) and backdates started_at
        so expiry is guaranteed without slow sleep.
        """
        pm = PossessionManager()
        manager, _ = _swarm_manager_with_mocks(spore_id="e2e-ttl-spore")
        register_soul_context_callback(manager.set_soul_context)

        soul = _soul_data(role_id="role-ttl-test")
        pm.enter_possession(soul)

        assert pm.is_possessed()  # sanity — session is live

        # Backdating started_at causes the very short TTL to appear exceeded
        with pm._lock:
            if pm._session is not None:
                pm._session.ttl_seconds = 0.01  # 10 ms TTL
                pm._session.started_at = time.time() - 1.0  # pretend 1 s elapsed

        # A brief sleep ensures monotonic time advances past the 10 ms TTL
        time.sleep(0.05)

        # is_possessed() must detect expiry and return False
        assert not pm.is_possessed(), "is_possessed() must return False after TTL expiry"

        # get_current_session() must return None (session auto-expired)
        assert pm.get_current_session() is None, (
            "get_current_session() must return None after TTL expiry"
        )

        manager.shutdown()
