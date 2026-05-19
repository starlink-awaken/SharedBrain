from __future__ import annotations

"""
---
Type: test
Status: active
Layer: D-Execution
Summary: Comprehensive unit tests for SwarmLifecycleManager — state machine,
  lifecycle methods, callbacks, and error handling.
Owner: SharedBrain
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test_SwarmLifecycleManager ≡ Test
# 内涵 ≝ {Test, Swarm, Lifecycle}
# 外延 ≝ {e | e ∈ D-Execution ∧ tests(e, SwarmLifecycleManager)}
# 功能 ⊢ {State_Machine, Hatch, Spawn, Reap, Callbacks}
# =============================================================================

import importlib
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

# ---------------------------------------------------------------------------
# Imports under test
# ---------------------------------------------------------------------------
from nucleus.Z_Spore.interfaces.swarm import (
    TaskResult,
    WorkerBundle,
    WorkerHandle,
    WorkerState,
)
from organs.D_Execution.organs.swarm_lifecycle_manager import (
    InvalidTransitionError,
    SwarmLifecycleManager,
    WorkerNotFoundError,
)

# ---------------------------------------------------------------------------
# Helpers / factories
# ---------------------------------------------------------------------------


def _make_spore_config(
    spore_id: str = "test-spore",
    handler_type: str = "cli_subprocess",
    capabilities: list[str] | None = None,
    cost_class: str = "low",
    eu_budget: float = 500.0,
) -> dict:
    """Return a minimal spore config dict suitable for Hatcher."""
    return {
        "id": spore_id,
        "handler_type": handler_type,
        "cli_command_template": "echo '{TASK_PROMPT}'",
        "capabilities": capabilities or ["test.capability.*"],
        "cost_class": cost_class,
        "default_eu_budget": eu_budget,
        "hatch_timeout_s": 5,
        "env_whitelist": [],
    }


def _make_handle(
    worker_id: str = "worker_test_abc12345",
    spore_id: str = "test-spore",
    state: WorkerState = WorkerState.ACTIVE,
    eu_budget: float = 500.0,
    capabilities: list[str] | None = None,
) -> WorkerHandle:
    """Return a WorkerHandle with no real process attached."""
    return WorkerHandle(
        worker_id=worker_id,
        spore_id=spore_id,
        pid=12345,
        state=state,
        eu_budget=eu_budget,
        eu_consumed=0.0,
        capabilities=capabilities or ["test.capability.*"],
        process=None,
    )


def _make_task_result(
    worker_id: str = "worker_test_abc12345",
    task_id: str = "task-001",
    success: bool = True,
    eu_consumed: float = 10.0,
) -> TaskResult:
    return TaskResult(
        task_id=task_id,
        worker_id=worker_id,
        success=success,
        output="result output",
        eu_consumed=eu_consumed,
        duration_s=1.5,
        quality_score=0.9,
        error="",
    )


def _make_manager_with_mocks(
    spore_registry: MagicMock | None = None,
    hatcher: MagicMock | None = None,
    mock_handle: WorkerHandle | None = None,
    spore_id: str = "test-spore",
) -> tuple[SwarmLifecycleManager, MagicMock, MagicMock]:
    """
    Create a SwarmLifecycleManager with fully-mocked dependencies.

    Returns (manager, mock_registry, mock_hatcher).
    """
    if spore_registry is None:
        spore_registry = MagicMock()
        spore_registry.get_spore.return_value = _make_spore_config(spore_id=spore_id)
        spore_registry.find_spore_by_capability.return_value = _make_spore_config(spore_id=spore_id)

    if hatcher is None:
        hatcher = MagicMock()
        if mock_handle is None:
            mock_handle = _make_handle(worker_id=f"worker_{spore_id}_deadbeef", spore_id=spore_id)
        hatcher.hatch.return_value = mock_handle

    # Patch optional integrations so __init__ doesn't fail
    with patch("organs.D_Execution.organs.swarm_lifecycle_manager._HAS_WATCHDOG", False):
        pass

    manager = SwarmLifecycleManager(
        spore_registry=spore_registry,
        hatcher=hatcher,
    )
    return manager, spore_registry, hatcher


# ---------------------------------------------------------------------------
# Fixture: a manager with mocked deps (no watchdog, no synapse, no result collector)
# ---------------------------------------------------------------------------


@pytest.fixture
def mgr():
    """Return a SwarmLifecycleManager with fully-mocked sub-components."""
    registry = MagicMock()
    registry.get_spore.return_value = _make_spore_config()
    registry.find_spore_by_capability.return_value = _make_spore_config()

    hatcher = MagicMock()
    # Will be updated per-test if needed
    hatcher.hatch.return_value = _make_handle()

    manager = SwarmLifecycleManager(spore_registry=registry, hatcher=hatcher)
    yield manager
    # Cleanup: stop result collector if started
    try:
        if manager._result_collector is not None:
            manager._result_collector.stop()
    except Exception:  # noqa: BLE001
        pass


# ===========================================================================
# 1. hatch()
# ===========================================================================


class TestHatch:
    """Tests for SwarmLifecycleManager.hatch() — direct spore-id based hatching."""

    def test_hatch_valid_spore_returns_active_handle(self, mgr):
        """hatch() with a known spore_id returns a WorkerHandle in ACTIVE state."""
        handle = mgr.hatch("test-spore", "do something", eu_budget=100.0)
        assert handle is not None
        assert isinstance(handle, WorkerHandle)
        assert handle.state == WorkerState.ACTIVE

    def test_hatch_valid_spore_registers_worker(self, mgr):
        """hatch() adds the new worker to the internal registry."""
        handle = mgr.hatch("test-spore", "do something", eu_budget=100.0)
        assert handle.worker_id in mgr._workers

    def test_hatch_unknown_spore_raises_error(self, mgr):
        """hatch() with an unknown spore_id raises SporeNotFoundError (or similar)."""
        from organs.D_Execution.organs.engine.spore_registry import SporeNotFoundError

        mgr._spore_registry.get_spore.side_effect = SporeNotFoundError("no such spore")
        with pytest.raises((SporeNotFoundError, ValueError, LookupError)):
            mgr.hatch("no-such-spore", "task", eu_budget=100.0)

    def test_hatch_delegates_to_hatcher(self, mgr):
        """hatch() calls Hatcher.hatch() with the resolved spore config."""
        mgr.hatch("test-spore", "my task", eu_budget=250.0)
        mgr._hatcher.hatch.assert_called_once()
        call_args = mgr._hatcher.hatch.call_args
        # Second positional arg is task_prompt
        assert call_args[0][1] == "my task"

    def test_hatch_zero_eu_uses_spore_default(self, mgr):
        """hatch() with eu_budget=0 falls back to spore's default_eu_budget."""
        spore_cfg = _make_spore_config(eu_budget=999.0)
        mgr._spore_registry.get_spore.return_value = spore_cfg
        expected_handle = _make_handle(eu_budget=999.0)
        mgr._hatcher.hatch.return_value = expected_handle

        mgr.hatch("test-spore", "task", eu_budget=0.0)
        call_args = mgr._hatcher.hatch.call_args
        eu_passed = call_args[0][2]  # third positional: eu_budget
        assert eu_passed == 999.0

    def test_hatch_rejects_when_max_instances_reached(self, mgr):
        """hatch() blocks when the live worker count already meets max_instances."""
        limited_spore = _make_spore_config()
        limited_spore["max_instances"] = 1
        mgr._spore_registry.get_spore.return_value = limited_spore
        existing = _make_handle(worker_id="worker_existing", spore_id="test-spore")
        mgr._workers[existing.worker_id] = existing

        with pytest.raises(RuntimeError, match="Max instances \\(1\\) reached"):
            mgr.hatch("test-spore", "task", eu_budget=100.0)

        mgr._hatcher.hatch.assert_not_called()

    def test_hatch_raises_permission_error_when_approval_denied(self, mgr):
        """hatch() respects ApprovalRouter denial when the spore requires approval."""
        gated_spore = _make_spore_config()
        gated_spore["requires_approval"] = True
        mgr._spore_registry.get_spore.return_value = gated_spore
        approval_module = MagicMock()
        approval_module.ApprovalRouter.return_value.request_approval.return_value = MagicMock(
            approved=False,
            reason="review denied",
            request_id="req-42",
        )

        with patch(
            "organs.D_Execution.organs.swarm_lifecycle_manager.importlib.import_module",
            return_value=approval_module,
        ):
            with pytest.raises(PermissionError, match="review denied"):
                mgr.hatch("test-spore", "task", eu_budget=100.0)

        mgr._hatcher.hatch.assert_not_called()


# ===========================================================================
# 2. spawn()
# ===========================================================================


class TestSpawn:
    """Tests for SwarmLifecycleManager.spawn() — capability-based worker creation."""

    def test_spawn_by_capability_returns_active_handle(self, mgr):
        """spawn() with a matching capability glob returns an ACTIVE WorkerHandle."""
        handle = mgr.spawn("test.capability.python", 200.0, "write code")
        assert isinstance(handle, WorkerHandle)
        assert handle.state == WorkerState.ACTIVE

    def test_spawn_calls_find_spore_by_capability(self, mgr):
        """spawn() calls find_spore_by_capability with the requested capability."""
        mgr.spawn("code.generation.python", 300.0, "write sort")
        mgr._spore_registry.find_spore_by_capability.assert_called_once_with(
            "code.generation.python", cost_class=None
        )

    def test_spawn_passes_cost_class_filter(self, mgr):
        """spawn() with cost_class filters spore selection correctly."""
        mgr.spawn("code.generation.python", 300.0, "write sort", cost_class="high")
        mgr._spore_registry.find_spore_by_capability.assert_called_once_with(
            "code.generation.python", cost_class="high"
        )

    def test_spawn_no_matching_capability_propagates_error(self, mgr):
        """spawn() propagates SporeNotFoundError when no spore matches capability."""
        from organs.D_Execution.organs.engine.spore_registry import SporeNotFoundError

        mgr._spore_registry.find_spore_by_capability.side_effect = SporeNotFoundError("no match")
        with pytest.raises(SporeNotFoundError):
            mgr.spawn("unknown.capability", 100.0, "task")

    def test_spawn_registers_worker_in_internal_map(self, mgr):
        """spawn() registers the new worker in _workers dict."""
        handle = mgr.spawn("test.capability.*", 100.0, "task")
        assert handle.worker_id in mgr._workers

    def test_spawn_persists_metadata_via_default_unified_memory_api(self, mgr, monkeypatch):
        """spawn() 应通过 get_default_unified_memory_api 持久化 worker metadata。"""
        fake_api = SimpleNamespace(store=AsyncMock())
        memory_module = SimpleNamespace(
            UnifiedMemoryAPI=lambda: (_ for _ in ()).throw(
                AssertionError("spawn must not instantiate UnifiedMemoryAPI directly")
            ),
            get_default_unified_memory_api=lambda: fake_api,
        )
        original_import_module = importlib.import_module

        def _fake_import_module(name: str, package: str | None = None) -> object:
            if name == "organs.D_Memory.organs.unified_memory_api":
                return memory_module
            return original_import_module(name, package)

        monkeypatch.setattr(importlib, "import_module", _fake_import_module)

        handle = mgr.spawn("test.capability.*", 100.0, "persist metadata")

        assert handle.worker_id in mgr._workers
        fake_api.store.assert_awaited_once()


class TestLazyOptionalIntegrations:
    def test_init_does_not_start_optional_integrations(self):
        registry = MagicMock()
        registry.get_spore.return_value = _make_spore_config()
        registry.find_spore_by_capability.return_value = _make_spore_config()
        hatcher = MagicMock()
        hatcher.hatch.return_value = _make_handle()

        with (
            patch("organs.D_Execution.organs.swarm_lifecycle_manager._HAS_WATCHDOG", True),
            patch("organs.D_Execution.organs.swarm_lifecycle_manager._HAS_RESULT_COLLECTOR", True),
            patch("organs.D_Execution.organs.swarm_lifecycle_manager._HAS_REWARD_ENGINES", True),
            patch("organs.D_Execution.organs.swarm_lifecycle_manager._HAS_CONSENSUS_MONITOR", True),
            patch(
                "organs.D_Execution.organs.swarm_lifecycle_manager.MetabolicWatchdog"
            ) as watchdog_cls,
            patch(
                "organs.D_Execution.organs.swarm_lifecycle_manager.SwarmResultCollector"
            ) as collector_cls,
            patch("organs.D_Execution.organs.swarm_lifecycle_manager.NectarEngine") as nectar_cls,
            patch(
                "organs.D_Execution.organs.swarm_lifecycle_manager.CrystallizationGate"
            ) as crystal_cls,
            patch(
                "organs.D_Execution.organs.swarm_lifecycle_manager.ConsensusMonitor"
            ) as monitor_cls,
        ):
            manager = SwarmLifecycleManager(spore_registry=registry, hatcher=hatcher)
            assert manager._watchdog is None
            assert manager._result_collector is None
            assert manager._nectar_engine is None
            assert manager._crystal_gate is None
            assert manager._consensus_monitor is None
            watchdog_cls.assert_not_called()
            collector_cls.assert_not_called()
            nectar_cls.assert_not_called()
            crystal_cls.assert_not_called()
            monitor_cls.assert_not_called()

    def test_hatch_initializes_watchdog_and_collector_lazily(self):
        registry = MagicMock()
        registry.get_spore.return_value = _make_spore_config()
        hatcher = MagicMock()
        hatcher.hatch.return_value = _make_handle()
        watchdog = MagicMock()
        collector = MagicMock()

        with (
            patch("organs.D_Execution.organs.swarm_lifecycle_manager._HAS_WATCHDOG", True),
            patch("organs.D_Execution.organs.swarm_lifecycle_manager._HAS_RESULT_COLLECTOR", True),
            patch(
                "organs.D_Execution.organs.swarm_lifecycle_manager.MetabolicWatchdog",
                return_value=watchdog,
            ),
            patch(
                "organs.D_Execution.organs.swarm_lifecycle_manager.SwarmResultCollector",
                return_value=collector,
            ),
        ):
            manager = SwarmLifecycleManager(spore_registry=registry, hatcher=hatcher)
            manager.hatch("test-spore", "do something", eu_budget=100.0)
            collector.start.assert_called_once()
            watchdog.start.assert_called_once()
            watchdog.watch.assert_called_once()

    def test_dispatch_parallel_initializes_consensus_monitor_lazily(self):
        registry = MagicMock()
        registry.find_spore_by_capability.return_value = _make_spore_config()
        hatcher = MagicMock()
        hatcher.hatch.return_value = _make_handle()
        monitor = MagicMock()

        with (
            patch("organs.D_Execution.organs.swarm_lifecycle_manager._HAS_CONSENSUS_MONITOR", True),
            patch(
                "organs.D_Execution.organs.swarm_lifecycle_manager.ConsensusMonitor",
                return_value=monitor,
            ),
        ):
            manager = SwarmLifecycleManager(spore_registry=registry, hatcher=hatcher)
            manager.dispatch_parallel(["test.capability.python"], "write code")
            monitor.create_group.assert_called_once()

    def test_reap_initializes_reward_engines_lazily(self):
        registry = MagicMock()
        registry.get_spore.return_value = _make_spore_config()
        hatcher = MagicMock()
        handle = _make_handle()
        hatcher.hatch.return_value = handle
        nectar = MagicMock()
        nectar.calculate_reward.return_value = 1.0
        crystal = MagicMock()
        proposal = MagicMock()
        proposal.approved = False
        crystal.propose.return_value = proposal

        with (
            patch("organs.D_Execution.organs.swarm_lifecycle_manager._HAS_REWARD_ENGINES", True),
            patch(
                "organs.D_Execution.organs.swarm_lifecycle_manager.NectarEngine",
                return_value=nectar,
            ),
            patch(
                "organs.D_Execution.organs.swarm_lifecycle_manager.CrystallizationGate",
                return_value=crystal,
            ),
        ):
            manager = SwarmLifecycleManager(spore_registry=registry, hatcher=hatcher)
            manager.hatch("test-spore", "do something", eu_budget=100.0)
            manager.record_task_result(_make_task_result(worker_id=handle.worker_id))
            manager.reap_by_id(handle.worker_id)
            nectar.calculate_reward.assert_called()
            nectar.distribute.assert_called_once()
            crystal.propose.assert_called_once()


# ===========================================================================
# 3. reap() and reap_by_id()
# ===========================================================================


class TestReap:
    """Tests for reap() and reap_by_id() — worker teardown and bundle collection."""

    def test_reap_transitions_worker_to_reaped(self, mgr):
        """reap() transitions the worker's state to REAPED."""
        handle = mgr.hatch("test-spore", "task", eu_budget=100.0)
        mgr.reap(handle)
        assert mgr._workers[handle.worker_id].state == WorkerState.REAPED

    def test_reap_returns_worker_bundle(self, mgr):
        """reap() returns a WorkerBundle instance."""
        handle = mgr.hatch("test-spore", "task", eu_budget=100.0)
        bundle = mgr.reap(handle)
        assert isinstance(bundle, WorkerBundle)

    def test_reap_by_id_works(self, mgr):
        """reap_by_id() accepts worker_id string and returns WorkerBundle."""
        handle = mgr.hatch("test-spore", "task", eu_budget=100.0)
        bundle = mgr.reap_by_id(handle.worker_id)
        assert isinstance(bundle, WorkerBundle)
        assert mgr._workers[handle.worker_id].state == WorkerState.REAPED

    def test_reap_by_id_unknown_worker_raises_worker_not_found(self, mgr):
        """reap_by_id() raises WorkerNotFoundError for an unknown worker_id."""
        with pytest.raises(WorkerNotFoundError):
            mgr.reap_by_id("nonexistent-worker-id")

    def test_reap_calls_hatcher_terminate(self, mgr):
        """reap() calls Hatcher.terminate() to kill the subprocess."""
        handle = mgr.hatch("test-spore", "task", eu_budget=100.0)
        mgr.reap(handle)
        mgr._hatcher.terminate.assert_called_once_with(handle.worker_id, reason="explicit_reap")

    def test_reap_bundle_includes_task_results(self, mgr):
        """reap() bundle includes any previously recorded task results."""
        handle = mgr.hatch("test-spore", "task", eu_budget=100.0)
        result = _make_task_result(worker_id=handle.worker_id)
        mgr.record_task_result(result)
        bundle = mgr.reap(handle)
        assert len(bundle.task_results) == 1
        assert bundle.task_results[0].task_id == "task-001"


# ===========================================================================
# 4. list_active()
# ===========================================================================


class TestListActive:
    """Tests for list_active() — enumeration of live workers."""

    def test_list_active_returns_only_active_and_starving(self, mgr):
        """list_active() returns workers in ACTIVE or STARVING state only."""
        handle = mgr.hatch("test-spore", "task", eu_budget=100.0)
        active = mgr.list_active()
        assert handle in active

    def test_list_active_excludes_reaped_workers(self, mgr):
        """list_active() excludes REAPED workers."""
        handle = mgr.hatch("test-spore", "task", eu_budget=100.0)
        mgr.reap(handle)
        active = mgr.list_active()
        assert handle not in active

    def test_list_active_includes_starving_workers(self, mgr):
        """list_active() includes workers in STARVING state."""
        handle = mgr.hatch("test-spore", "task", eu_budget=100.0)
        mgr.update_state(handle.worker_id, WorkerState.STARVING)
        active = mgr.list_active()
        assert any(h.worker_id == handle.worker_id for h in active)

    def test_list_active_empty_when_no_workers(self, mgr):
        """list_active() returns empty list when no workers have been spawned."""
        assert mgr.list_active() == []


# ===========================================================================
# 5. update_state()
# ===========================================================================


class TestUpdateState:
    """Tests for update_state() — state machine transition enforcement."""

    def test_update_state_valid_transition_active_to_starving(self, mgr):
        """update_state() allows ACTIVE→STARVING (valid transition)."""
        handle = mgr.hatch("test-spore", "task", eu_budget=100.0)
        mgr.update_state(handle.worker_id, WorkerState.STARVING)
        assert mgr._workers[handle.worker_id].state == WorkerState.STARVING

    def test_update_state_valid_transition_active_to_reaped(self, mgr):
        """update_state() allows ACTIVE→REAPED (valid terminal transition)."""
        handle = mgr.hatch("test-spore", "task", eu_budget=100.0)
        mgr.update_state(handle.worker_id, WorkerState.REAPED)
        assert mgr._workers[handle.worker_id].state == WorkerState.REAPED

    def test_update_state_invalid_transition_raises_invalid_transition_error(self, mgr):
        """update_state() raises InvalidTransitionError for illegal transitions."""
        handle = mgr.hatch("test-spore", "task", eu_budget=100.0)
        # ACTIVE → HATCHING is not permitted
        with pytest.raises(InvalidTransitionError):
            mgr.update_state(handle.worker_id, WorkerState.HATCHING)

    def test_update_state_reaped_terminal_raises_invalid_transition_error(self, mgr):
        """update_state() raises InvalidTransitionError from terminal REAPED state."""
        handle = mgr.hatch("test-spore", "task", eu_budget=100.0)
        mgr.update_state(handle.worker_id, WorkerState.REAPED)
        with pytest.raises(InvalidTransitionError):
            mgr.update_state(handle.worker_id, WorkerState.ACTIVE)

    def test_update_state_unknown_worker_raises_worker_not_found(self, mgr):
        """update_state() raises WorkerNotFoundError for unknown worker_id."""
        with pytest.raises(WorkerNotFoundError):
            mgr.update_state("ghost-worker", WorkerState.REAPED)

    def test_update_state_starving_can_recover_to_active(self, mgr):
        """update_state() allows STARVING→ACTIVE (recovery transition)."""
        handle = mgr.hatch("test-spore", "task", eu_budget=100.0)
        mgr.update_state(handle.worker_id, WorkerState.STARVING)
        mgr.update_state(handle.worker_id, WorkerState.ACTIVE)
        assert mgr._workers[handle.worker_id].state == WorkerState.ACTIVE


class TestGovernanceActions:
    """Tests for runtime governance actions on active swarm workers."""

    def test_apply_governance_action_freeze_reaps_active_worker(self, mgr):
        """freeze should terminate the worker and mark runtime governance as FROZEN."""
        handle = mgr.hatch("test-spore", "task", eu_budget=100.0)

        outcome = mgr.apply_governance_action(
            handle.worker_id,
            action="freeze",
            actor_id="governance-core",
            reason="manual freeze",
        )

        assert outcome["worker_id"] == handle.worker_id
        assert outcome["governance_status"] == "FROZEN"
        assert outcome["runtime_effect"] == "reaped"
        assert mgr._workers[handle.worker_id].state == WorkerState.REAPED
        assert getattr(mgr._workers[handle.worker_id], "governance_status", "") == "FROZEN"
        assert mgr._workers[handle.worker_id].governance_history[-1]["action"] == "FREEZE"
        mgr._hatcher.terminate.assert_called_once_with(
            handle.worker_id,
            reason="governance:freeze:manual freeze",
        )

    def test_apply_governance_action_reclaim_reaps_active_worker(self, mgr):
        """reclaim should terminate the worker and mark runtime governance as RECLAIMED."""
        handle = mgr.hatch("test-spore", "task", eu_budget=100.0)

        outcome = mgr.apply_governance_action(
            handle.worker_id,
            action="reclaim",
            actor_id="governance-core",
            reason="retire worker",
        )

        assert outcome["governance_status"] == "RECLAIMED"
        assert outcome["runtime_effect"] == "reaped"
        assert mgr._workers[handle.worker_id].state == WorkerState.REAPED
        assert mgr._workers[handle.worker_id].governance_history[-1]["action"] == "RECLAIM"

    def test_apply_governance_action_downgrade_caps_budget_and_marks_starving(self, mgr):
        """downgrade should cap budget and force worker into STARVING safe mode."""
        handle = mgr.hatch("test-spore", "task", eu_budget=100.0)

        outcome = mgr.apply_governance_action(
            handle.worker_id,
            action="downgrade",
            actor_id="governance-core",
            reason="safe mode",
        )

        assert outcome["governance_status"] == "DEGRADED"
        assert outcome["runtime_effect"] == "budget_capped"
        assert mgr._workers[handle.worker_id].state == WorkerState.STARVING
        assert mgr._workers[handle.worker_id].eu_budget == 0.5
        assert mgr._workers[handle.worker_id].governance_history[-1]["action"] == "DOWNGRADE"

    def test_apply_governance_action_restore_recovers_starving_worker(self, mgr):
        """restore should return a downgraded worker to ACTIVE governance/runtime state."""
        handle = mgr.hatch("test-spore", "task", eu_budget=100.0)
        mgr.apply_governance_action(
            handle.worker_id,
            action="downgrade",
            actor_id="governance-core",
            reason="safe mode",
        )

        outcome = mgr.apply_governance_action(
            handle.worker_id,
            action="restore",
            actor_id="governance-core",
            reason="resume normal operation",
        )

        assert outcome["governance_status"] == "ACTIVE"
        assert outcome["runtime_effect"] == "restored"
        assert mgr._workers[handle.worker_id].state == WorkerState.ACTIVE
        assert getattr(mgr._workers[handle.worker_id], "governance_status", "") == "ACTIVE"
        assert mgr._workers[handle.worker_id].governance_history[-1]["action"] == "RESTORE"

    def test_handle_governance_action_returns_ok_payload(self, mgr):
        """BaseMembrane handler should expose runtime governance action results."""
        handle = mgr.hatch("test-spore", "task", eu_budget=100.0)

        payload = mgr._handle_governance_action(
            {
                "worker_id": handle.worker_id,
                "action": "downgrade",
                "actor_id": "governance-core",
                "reason": "safe mode",
            }
        )

        assert payload["status"] == "ok"
        assert payload["worker_id"] == handle.worker_id
        assert payload["governance_status"] == "DEGRADED"
        assert payload["runtime_effect"] == "budget_capped"


# ===========================================================================
# 6. record_task_result()
# ===========================================================================


class TestRecordTaskResult:
    """Tests for record_task_result() — result accumulation."""

    def test_record_task_result_accumulates_on_handle(self, mgr):
        """record_task_result() appends the result to the worker's task list."""
        handle = mgr.hatch("test-spore", "task", eu_budget=100.0)
        result = _make_task_result(worker_id=handle.worker_id)
        mgr.record_task_result(result)
        stored_results = getattr(mgr._workers[handle.worker_id], "_task_results", [])
        assert len(stored_results) == 1

    def test_record_task_result_multiple_results_accumulate(self, mgr):
        """record_task_result() accumulates multiple results correctly."""
        handle = mgr.hatch("test-spore", "task", eu_budget=100.0)
        for i in range(3):
            result = _make_task_result(worker_id=handle.worker_id, task_id=f"task-{i:03d}")
            mgr.record_task_result(result)
        stored = getattr(mgr._workers[handle.worker_id], "_task_results", [])
        assert len(stored) == 3

    def test_record_task_result_unknown_worker_raises_worker_not_found(self, mgr):
        """record_task_result() raises WorkerNotFoundError for unknown worker_id."""
        result = _make_task_result(worker_id="ghost-worker")
        with pytest.raises(WorkerNotFoundError):
            mgr.record_task_result(result)

    def test_record_task_result_state_store_errors_are_swallowed(self, mgr):
        """State-store persistence failures must not block in-memory result tracking."""
        handle = mgr.hatch("test-spore", "task", eu_budget=100.0)
        mgr._state_store = MagicMock()
        mgr._state_store.save_task_result.side_effect = RuntimeError("db down")

        mgr.record_task_result(_make_task_result(worker_id=handle.worker_id))

        stored_results = getattr(mgr._workers[handle.worker_id], "_task_results", [])
        assert len(stored_results) == 1

    def test_record_task_result_consensus_monitor_errors_are_swallowed(self, mgr):
        """Consensus monitor callback failures must not prevent result recording."""
        handle = mgr.hatch("test-spore", "task", eu_budget=100.0)
        mgr._consensus_monitor = MagicMock()
        mgr._consensus_monitor.on_result.side_effect = RuntimeError("consensus down")

        mgr.record_task_result(_make_task_result(worker_id=handle.worker_id))

        stored_results = getattr(mgr._workers[handle.worker_id], "_task_results", [])
        assert len(stored_results) == 1


class TestBestEffortPersistenceBoundaries:
    def test_touch_heartbeat_state_store_errors_are_swallowed(self, mgr):
        """Heartbeat persistence failures must not break heartbeat refresh."""
        handle = mgr.hatch("test-spore", "task", eu_budget=100.0)
        previous = mgr._workers[handle.worker_id].last_heartbeat
        mgr._state_store = MagicMock()
        mgr._state_store.save_worker.side_effect = OSError("disk full")

        mgr.touch_heartbeat(handle.worker_id)

        assert mgr._workers[handle.worker_id].last_heartbeat >= previous

    def test_update_state_state_store_errors_are_swallowed(self, mgr):
        """Transition persistence failures must not block the in-memory state machine."""
        handle = mgr.hatch("test-spore", "task", eu_budget=100.0)
        mgr._state_store = MagicMock()
        mgr._state_store.record_transition.side_effect = ValueError("bad transition row")

        mgr.update_state(handle.worker_id, WorkerState.STARVING)

        assert mgr._workers[handle.worker_id].state == WorkerState.STARVING

    def test_reap_state_store_errors_are_swallowed(self, mgr):
        """mark_reaped persistence failures must not block terminal reap."""
        handle = mgr.hatch("test-spore", "task", eu_budget=100.0)
        mgr._state_store = MagicMock()
        mgr._state_store.mark_reaped.side_effect = RuntimeError("store unavailable")

        bundle = mgr.reap_by_id(handle.worker_id)

        assert isinstance(bundle, WorkerBundle)
        assert mgr._workers[handle.worker_id].state == WorkerState.REAPED

    def test_emit_lifecycle_event_errors_are_swallowed(self, mgr):
        """EventBus failures must not surface from best-effort lifecycle emission."""
        with patch(
            "organs.D_Execution.organs.engine.event_bus.EventBus.get_instance",
            side_effect=RuntimeError("event bus offline"),
        ):
            mgr._emit_lifecycle_event("test.event", {"worker_id": "w-1"})


# ===========================================================================
# 7. get_handle()
# ===========================================================================


class TestGetHandle:
    """Tests for get_handle() — handle retrieval by worker_id."""

    def test_get_handle_returns_correct_handle(self, mgr):
        """get_handle() returns the WorkerHandle for the given worker_id."""
        handle = mgr.hatch("test-spore", "task", eu_budget=100.0)
        retrieved = mgr.get_handle(handle.worker_id)
        assert retrieved.worker_id == handle.worker_id

    def test_get_handle_missing_id_raises_worker_not_found(self, mgr):
        """get_handle() raises WorkerNotFoundError for unknown worker_id."""
        with pytest.raises(WorkerNotFoundError):
            mgr.get_handle("does-not-exist")


# ===========================================================================
# 8. register_state_change_callback()
# ===========================================================================


class TestStateChangeCallback:
    """Tests for register_state_change_callback() — observer pattern."""

    def test_callback_invoked_on_state_change(self, mgr):
        """register_state_change_callback() causes callback to fire on state change."""
        events: list[tuple] = []
        mgr.register_state_change_callback(lambda wid, old, new: events.append((wid, old, new)))

        handle = mgr.hatch("test-spore", "task", eu_budget=100.0)
        mgr.update_state(handle.worker_id, WorkerState.STARVING)

        # At minimum the ACTIVE→STARVING transition should be captured
        assert any(new == WorkerState.STARVING for _, _, new in events)

    def test_multiple_callbacks_all_invoked(self, mgr):
        """All registered callbacks are invoked on state change."""
        calls_a: list = []
        calls_b: list = []
        mgr.register_state_change_callback(lambda *a: calls_a.append(a))
        mgr.register_state_change_callback(lambda *a: calls_b.append(a))

        handle = mgr.hatch("test-spore", "task", eu_budget=100.0)
        mgr.update_state(handle.worker_id, WorkerState.STARVING)

        assert len(calls_a) >= 1
        assert len(calls_b) >= 1


# ===========================================================================
# 9. Multiple workers simultaneously active
# ===========================================================================


class TestMultipleWorkers:
    """Tests for concurrent multi-worker scenarios."""

    def test_multiple_workers_active_simultaneously(self, mgr):
        """Multiple workers can be active at the same time."""
        # Configure hatcher to return distinct handles
        handles = []
        for i in range(3):
            h = _make_handle(worker_id=f"worker_test_{i:08x}", spore_id="test-spore")
            handles.append(h)

        mgr._hatcher.hatch.side_effect = handles

        hatched = [mgr.hatch("test-spore", f"task-{i}", eu_budget=100.0) for i in range(3)]
        active = mgr.list_active()
        active_ids = {h.worker_id for h in active}

        for h in hatched:
            assert h.worker_id in active_ids

    def test_reap_one_worker_does_not_affect_others(self, mgr):
        """Reaping one worker leaves other workers in ACTIVE state."""
        h1 = _make_handle(worker_id="worker_test_00000001")
        h2 = _make_handle(worker_id="worker_test_00000002")
        mgr._hatcher.hatch.side_effect = [h1, h2]

        handle1 = mgr.hatch("test-spore", "task1", eu_budget=100.0)
        handle2 = mgr.hatch("test-spore", "task2", eu_budget=100.0)

        mgr.reap(handle1)

        assert mgr._workers[handle2.worker_id].state == WorkerState.ACTIVE
        active = mgr.list_active()
        assert any(h.worker_id == handle2.worker_id for h in active)


# ===========================================================================
# 10. shutdown()
# ===========================================================================


class TestShutdown:
    """Tests for shutdown() — clean teardown of all active workers."""

    def test_shutdown_terminates_all_active_workers(self, mgr):
        """shutdown() reaps all workers that are still active."""
        h1 = _make_handle(worker_id="worker_test_00000011")
        h2 = _make_handle(worker_id="worker_test_00000022")
        mgr._hatcher.hatch.side_effect = [h1, h2]

        mgr.hatch("test-spore", "task1", eu_budget=100.0)
        mgr.hatch("test-spore", "task2", eu_budget=100.0)

        mgr.shutdown()

        assert mgr.list_active() == []

    def test_shutdown_no_workers_is_safe(self, mgr):
        """shutdown() with no active workers completes without error."""
        # Should not raise
        mgr.shutdown()


# ===========================================================================
# 8. Reap → Nectar → Crystallization integration
# ===========================================================================


class TestReapNectarCrystallizationPipeline:
    """End-to-end tests for the reap → nectar → crystallize pipeline.

    Validates that:
    - NectarEngine.calculate_reward() is called for each task result
    - NectarEngine.distribute() is called with total nectar
    - CrystallizationGate.propose() is called with the bundle
    - When proposal is approved, commit_with_bundle() is called
    - Worker transitions through CRYSTALLIZING state before REAPED
    """

    @staticmethod
    def _setup(
        nectar_mock: MagicMock,
        crystal_mock: MagicMock,
    ) -> tuple[SwarmLifecycleManager, WorkerHandle]:
        """Create a manager with injected reward engines and 6 task results."""
        registry = MagicMock()
        registry.get_spore.return_value = _make_spore_config()
        hatcher = MagicMock()
        handle = _make_handle()
        hatcher.hatch.return_value = handle

        mgr = SwarmLifecycleManager(spore_registry=registry, hatcher=hatcher)
        # Inject mocked engines directly (bypass _ensure_reward_engines)
        mgr._nectar_engine = nectar_mock
        mgr._crystal_gate = crystal_mock

        mgr.hatch("test-spore", "task", eu_budget=100.0)
        for i in range(6):
            mgr.record_task_result(
                _make_task_result(
                    worker_id=handle.worker_id,
                    task_id=f"task-{i:03d}",
                    eu_consumed=5.0 + i,
                )
            )
        return mgr, handle

    def test_reap_distributes_nectar_for_all_tasks(self):
        """Nectar is calculated per task and distributed as a total."""
        nectar = MagicMock()
        nectar.calculate_reward.return_value = 2.5  # 2.5 per task × 6 = 15
        crystal = MagicMock()
        proposal = MagicMock()
        proposal.approved = False
        crystal.propose.return_value = proposal

        mgr, handle = self._setup(nectar, crystal)
        bundle = mgr.reap_by_id(handle.worker_id)

        assert nectar.calculate_reward.call_count == 6
        nectar.distribute.assert_called_once_with(handle.worker_id, 15.0)
        assert bundle.nectar_earned == 15.0

    def test_reap_crystallizes_approved_proposal(self):
        """When proposal is approved, commit_with_bundle is called."""
        nectar = MagicMock()
        nectar.calculate_reward.return_value = 0.0  # no nectar
        crystal = MagicMock()
        proposal = MagicMock()
        proposal.approved = True
        proposal.omega_score = 0.88
        crystal.propose.return_value = proposal
        crystal.commit_with_bundle.return_value = True

        mgr, handle = self._setup(nectar, crystal)
        bundle = mgr.reap_by_id(handle.worker_id)

        crystal.propose.assert_called_once_with(bundle)
        crystal.commit_with_bundle.assert_called_once_with(proposal, bundle)

    def test_reap_skips_commit_when_proposal_not_approved(self):
        """When proposal is not approved, commit_with_bundle is NOT called."""
        nectar = MagicMock()
        nectar.calculate_reward.return_value = 0.0
        crystal = MagicMock()
        proposal = MagicMock()
        proposal.approved = False
        proposal.omega_score = 0.50
        crystal.propose.return_value = proposal

        mgr, handle = self._setup(nectar, crystal)
        mgr.reap_by_id(handle.worker_id)

        crystal.propose.assert_called_once()
        crystal.commit_with_bundle.assert_not_called()

    def test_reap_transitions_through_crystallizing_state(self):
        """Worker passes through CRYSTALLIZING before reaching terminal REAPED."""
        nectar = MagicMock()
        nectar.calculate_reward.return_value = 0.0
        crystal = MagicMock()
        proposal = MagicMock()
        proposal.approved = False
        crystal.propose.return_value = proposal

        states_seen: list[WorkerState] = []

        mgr, handle = self._setup(nectar, crystal)

        def _track(wid: str, old: WorkerState, new: WorkerState) -> None:
            states_seen.append(new)

        mgr.register_state_change_callback(_track)
        mgr.reap_by_id(handle.worker_id)

        assert WorkerState.CRYSTALLIZING in states_seen
        assert states_seen[-1] == WorkerState.REAPED

    def test_reap_terminal_reaped_when_no_crystal_gate(self):
        """Without crystal_gate, worker goes directly to REAPED."""
        registry = MagicMock()
        registry.get_spore.return_value = _make_spore_config()
        hatcher = MagicMock()
        handle = _make_handle()
        hatcher.hatch.return_value = handle

        mgr = SwarmLifecycleManager(spore_registry=registry, hatcher=hatcher)
        mgr.hatch("test-spore", "task", eu_budget=100.0)
        bundle = mgr.reap_by_id(handle.worker_id)

        assert mgr._workers[handle.worker_id].state == WorkerState.REAPED
        assert isinstance(bundle, WorkerBundle)

    def test_crystallization_error_does_not_prevent_reap(self):
        """If crystallization raises a caught exception, the worker still reaches REAPED."""
        nectar = MagicMock()
        nectar.calculate_reward.return_value = 0.0
        crystal = MagicMock()
        crystal.propose.side_effect = AttributeError("scorer exploded")

        mgr, handle = self._setup(nectar, crystal)
        bundle = mgr.reap_by_id(handle.worker_id)

        assert mgr._workers[handle.worker_id].state == WorkerState.REAPED
        assert isinstance(bundle, WorkerBundle)

    def test_nectar_and_crystal_both_execute(self):
        """Both nectar distribution AND crystallization commit happen on same reap."""
        nectar = MagicMock()
        nectar.calculate_reward.return_value = 3.0
        crystal = MagicMock()
        proposal = MagicMock()
        proposal.approved = True
        proposal.omega_score = 0.92
        crystal.propose.return_value = proposal
        crystal.commit_with_bundle.return_value = True

        mgr, handle = self._setup(nectar, crystal)
        bundle = mgr.reap_by_id(handle.worker_id)

        # Nectar distributed
        assert bundle.nectar_earned == 18.0  # 3.0 × 6 tasks
        nectar.distribute.assert_called_once()

        # Crystallization committed
        crystal.propose.assert_called_once()
        crystal.commit_with_bundle.assert_called_once()
