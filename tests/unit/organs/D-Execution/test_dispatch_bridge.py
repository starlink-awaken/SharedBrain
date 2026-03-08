from __future__ import annotations

"""
---
Type: Test
Status: Active
Layer: D-Execution
Summary: Unit tests for Phase 2A+B dispatch bridge — AgentOrchestrator → SwarmLifecycleManager
  and the SwarmResultCollector → ResultBus return path.
Owner: bos-core
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test_DispatchBridge ≡ Test
# 内涵 ≝ {Dispatch, Bridge, Result, Bus}
# 外延 ≝ {e | e ∈ D-Execution ∧ tests(e, DispatchBridge)}
# 功能 ⊢ {Dispatch_To_Swarm, Get_Results, Wait_For_Swarm, ResultBus}
# =============================================================================

import sys
import threading
import types
import uuid
from unittest.mock import MagicMock, patch

import pytest

# ---------------------------------------------------------------------------
# sys.path bootstrap — mirrors the pattern used by other D-Execution tests
# ---------------------------------------------------------------------------
sys.path.insert(0, ".")
sys.path.insert(0, "organs/D-Execution/organs")
sys.path.insert(0, "organs/D-Execution/organs/engine")

# ---------------------------------------------------------------------------
# Pre-load stubs for optional heavy dependencies so the module-level
# ``Orchestrator = ArterialOrchestrator()`` in agent_orchestrator.py does
# not fail on missing infrastructure during the test collection phase.
# ---------------------------------------------------------------------------

def _stub_module(name: str, **attrs) -> types.ModuleType:
    """Idempotently register a stub module in sys.modules."""
    if name in sys.modules:
        return sys.modules[name]  # type: ignore[return-value]
    m = types.ModuleType(name)
    for k, v in attrs.items():
        setattr(m, k, v)
    sys.modules[name] = m
    return m


# Minimal BaseMembrane — needed by agent_orchestrator.py's top-level import
# ``from base_membrane import BaseMembrane``.
if "base_membrane" not in sys.modules:
    class _MinimalBaseMembrane:  # noqa: D101
        def __init__(self, metadata_path: str = "unknown") -> None:
            self.metadata_path = metadata_path
            self.organ_name = metadata_path.split("/")[-1].replace(".py", "")

        def initialize(self) -> None:  # noqa: D102
            pass

        def shutdown(self) -> None:  # noqa: D102
            pass

        def call(self, action: str, params: dict | None = None) -> dict:  # noqa: D102
            handler = getattr(self, f"_handle_{action}", None)
            if handler is None:
                raise NotImplementedError(f"No handler for action '{action}'")
            return handler(params or {})

    _bm_stub = types.ModuleType("base_membrane")
    _bm_stub.BaseMembrane = _MinimalBaseMembrane  # type: ignore[attr-defined]
    sys.modules["base_membrane"] = _bm_stub

# Stub optional organs only if they genuinely cannot be imported.
# IMPORTANT: do NOT stub modules that exist in the codebase (e.g. holo_memory,
# arena_engine) — doing so at module level bleeds into later test suites and
# causes AttributeError failures.  agent_orchestrator.py guards all these with
# try/except or lazy in-method imports, so no stubs are needed here.

# ---------------------------------------------------------------------------
# Shared SQLite mock — prevents filesystem access during ArterialOrchestrator
# instantiation (the module-level singleton at the end of agent_orchestrator.py)
# ---------------------------------------------------------------------------
_sqlite_mock = MagicMock()
_sqlite_mock.execute = MagicMock(return_value=_sqlite_mock)
_sqlite_mock.fetchall = MagicMock(return_value=[])
_sqlite_mock.fetchone = MagicMock(return_value=None)
_sqlite_mock.commit = MagicMock()
_sqlite_mock.close = MagicMock()
_sqlite_mock.row_factory = None

# ---------------------------------------------------------------------------
# Imports under test  (done inside patched sqlite3.connect)
# ---------------------------------------------------------------------------
with patch("sqlite3.connect", return_value=_sqlite_mock):
    try:
        from organs.D_Execution.organs.agent_orchestrator import (
            ArterialOrchestrator,
            SwarmDispatchError,
        )
    except ImportError:
        from agent_orchestrator import (  # type: ignore[no-redef]
            ArterialOrchestrator,
            SwarmDispatchError,
        )

from nucleus.interfaces.swarm import (
    TaskResult,
    WorkerBundle,
    WorkerHandle,
    WorkerState,
)

# ResultBus
try:
    from organs.D_Execution.organs.engine.result_bus import ResultBus
except ImportError:
    from result_bus import ResultBus  # type: ignore[no-redef]

# SwarmResultCollector
try:
    from organs.D_Execution.organs.engine.swarm_result_collector import SwarmResultCollector
except ImportError:
    from swarm_result_collector import SwarmResultCollector  # type: ignore[no-redef]


# ===========================================================================
# Test helpers
# ===========================================================================

def _make_worker_handle(state: WorkerState = WorkerState.ACTIVE) -> WorkerHandle:
    """Return a lightweight WorkerHandle for testing."""
    return WorkerHandle(
        worker_id=f"worker_{uuid.uuid4().hex[:8]}",
        spore_id="test-spore",
        pid=12345,
        state=state,
        eu_budget=10.0,
        eu_consumed=1.0,
    )


def _make_task_result(worker_id: str = "worker-001", success: bool = True) -> TaskResult:
    return TaskResult(
        task_id=f"task_{uuid.uuid4().hex[:6]}",
        worker_id=worker_id,
        success=success,
        output="done",
        eu_consumed=0.5,
        duration_s=0.1,
        quality_score=0.9,
        error="",
    )


def _make_orchestrator() -> ArterialOrchestrator:
    """Create a fresh ArterialOrchestrator with SQLite stubbed out."""
    with patch("sqlite3.connect", return_value=_sqlite_mock):
        return ArterialOrchestrator()


# ===========================================================================
# Part A: AgentOrchestrator ↔ SwarmLifecycleManager bridge tests
# ===========================================================================


class TestDispatchToSwarm:
    """Tests for ArterialOrchestrator.dispatch_to_swarm()."""

    def test_dispatch_to_swarm_returns_worker_handle(self):
        """dispatch_to_swarm() should return the WorkerHandle from spawn()."""
        orch = _make_orchestrator()
        expected_handle = _make_worker_handle(WorkerState.ACTIVE)

        mock_swarm = MagicMock()
        mock_swarm.spawn.return_value = expected_handle
        orch._swarm_manager = mock_swarm

        handle = orch.dispatch_to_swarm("Write a sort algorithm", capability="code.python")

        mock_swarm.spawn.assert_called_once_with("code.python", 1.0, "Write a sort algorithm")
        assert handle is expected_handle

    def test_dispatch_to_swarm_uses_default_capability_and_budget(self):
        """Default capability='*' and eu_budget=1.0 are passed to spawn()."""
        orch = _make_orchestrator()
        expected_handle = _make_worker_handle()

        mock_swarm = MagicMock()
        mock_swarm.spawn.return_value = expected_handle
        orch._swarm_manager = mock_swarm

        orch.dispatch_to_swarm("Test task")

        mock_swarm.spawn.assert_called_once_with("*", 1.0, "Test task")

    def test_dispatch_to_swarm_swarm_unavailable_raises_error(self):
        """SwarmDispatchError is raised when SwarmLifecycleManager cannot be loaded."""
        orch = _make_orchestrator()
        orch._swarm_manager = None  # force lazy init

        # Make both import paths unavailable
        with patch.dict(sys.modules, {
            "organs.D_Execution.organs.swarm_lifecycle_manager": None,  # type: ignore[dict-item]
            "swarm_lifecycle_manager": None,  # type: ignore[dict-item]
        }):
            with pytest.raises(SwarmDispatchError):
                orch.dispatch_to_swarm("task that cannot be dispatched")

    def test_dispatch_to_swarm_spawn_failure_raises_error(self):
        """If spawn() raises, the exception is wrapped in SwarmDispatchError."""
        orch = _make_orchestrator()
        mock_swarm = MagicMock()
        mock_swarm.spawn.side_effect = RuntimeError("No matching spore found")
        orch._swarm_manager = mock_swarm

        with pytest.raises(SwarmDispatchError, match="No matching spore found"):
            orch.dispatch_to_swarm("task requiring missing spore")

    def test_dispatch_to_swarm_is_thread_safe(self):
        """Multiple threads calling dispatch_to_swarm concurrently must not error."""
        orch = _make_orchestrator()
        handles: list[WorkerHandle] = []
        errors: list[Exception] = []

        def _worker():
            mock_swarm = MagicMock()
            mock_swarm.spawn.return_value = _make_worker_handle()
            orch._swarm_manager = mock_swarm  # intentional shared assignment
            try:
                h = orch.dispatch_to_swarm("parallel task")
                handles.append(h)
            except Exception as exc:
                errors.append(exc)

        threads = [threading.Thread(target=_worker) for _ in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        assert not errors, f"Thread errors: {errors}"
        assert len(handles) == 10


# ===========================================================================


class TestGetSwarmResults:
    """Tests for ArterialOrchestrator.get_swarm_results()."""

    def test_get_swarm_results_returns_none_when_no_swarm_manager(self):
        """Returns None if _swarm_manager is not initialised."""
        orch = _make_orchestrator()
        orch._swarm_manager = None

        assert orch.get_swarm_results("worker-001") is None

    def test_get_swarm_results_returns_none_while_active(self):
        """Returns None when the worker is still in ACTIVE state."""
        orch = _make_orchestrator()
        handle = _make_worker_handle(WorkerState.ACTIVE)

        mock_swarm = MagicMock()
        mock_swarm.get_handle.return_value = handle
        orch._swarm_manager = mock_swarm

        assert orch.get_swarm_results(handle.worker_id) is None

    def test_get_swarm_results_returns_bundle_when_reaped(self):
        """Returns a populated WorkerBundle when the worker is in REAPED state."""
        orch = _make_orchestrator()
        handle = _make_worker_handle(WorkerState.REAPED)
        tr = _make_task_result(handle.worker_id)
        object.__setattr__(handle, "_task_results", [tr])

        mock_swarm = MagicMock()
        mock_swarm.get_handle.return_value = handle
        orch._swarm_manager = mock_swarm

        bundle = orch.get_swarm_results(handle.worker_id)

        assert bundle is not None
        assert isinstance(bundle, WorkerBundle)
        assert bundle.total_tasks == 1
        assert bundle.successful_tasks == 1
        assert bundle.total_eu_consumed == pytest.approx(tr.eu_consumed)

    def test_get_swarm_results_returns_bundle_when_crystallizing(self):
        """Returns a WorkerBundle when the worker is in CRYSTALLIZING state."""
        orch = _make_orchestrator()
        handle = _make_worker_handle(WorkerState.CRYSTALLIZING)
        object.__setattr__(handle, "_task_results", [])

        mock_swarm = MagicMock()
        mock_swarm.get_handle.return_value = handle
        orch._swarm_manager = mock_swarm

        bundle = orch.get_swarm_results(handle.worker_id)
        assert bundle is not None
        assert bundle.total_tasks == 0

    def test_get_swarm_results_handles_exception_gracefully(self):
        """Returns None (does not raise) if get_handle() throws."""
        orch = _make_orchestrator()
        mock_swarm = MagicMock()
        mock_swarm.get_handle.side_effect = KeyError("unknown worker")
        orch._swarm_manager = mock_swarm

        assert orch.get_swarm_results("ghost-worker") is None


# ===========================================================================


class TestWaitForSwarm:
    """Tests for ArterialOrchestrator.wait_for_swarm()."""

    def test_wait_for_swarm_returns_bundle_on_completion(self):
        """Returns the bundle as soon as the worker reaches REAPED state."""
        orch = _make_orchestrator()
        handle = _make_worker_handle(WorkerState.REAPED)
        tr = _make_task_result(handle.worker_id)
        object.__setattr__(handle, "_task_results", [tr])

        mock_swarm = MagicMock()
        mock_swarm.get_handle.return_value = handle
        orch._swarm_manager = mock_swarm

        bundle = orch.wait_for_swarm(handle.worker_id, timeout_s=5.0)

        assert isinstance(bundle, WorkerBundle)
        assert bundle.total_tasks == 1

    def test_wait_for_swarm_raises_timeout(self):
        """Raises BosError(E1001) when the worker never reaches a terminal state."""
        from nucleus.interfaces.structured_error import BosError as StructuredBosError

        orch = _make_orchestrator()
        handle = _make_worker_handle(WorkerState.ACTIVE)

        mock_swarm = MagicMock()
        mock_swarm.get_handle.return_value = handle
        orch._swarm_manager = mock_swarm

        with pytest.raises(StructuredBosError) as exc_info:
            orch.wait_for_swarm(handle.worker_id, timeout_s=0.2)
        assert exc_info.value.code == "E1001"

    def test_wait_for_swarm_merges_result_bus_results(self):
        """Extra results arriving via ResultBus are merged into the returned bundle."""
        ResultBus.reset_instance()
        try:
            orch = _make_orchestrator()
            handle = _make_worker_handle(WorkerState.REAPED)
            object.__setattr__(handle, "_task_results", [])  # no inline results

            mock_swarm = MagicMock()
            mock_swarm.get_handle.return_value = handle
            orch._swarm_manager = mock_swarm

            # Pre-populate the ResultBus with an extra result
            extra = _make_task_result(handle.worker_id, success=True)
            ResultBus.get_instance().post_result(extra)

            bundle = orch.wait_for_swarm(handle.worker_id, timeout_s=5.0)

            # The bundle should include the bus-sourced result
            assert bundle.total_tasks >= 1
        finally:
            ResultBus.reset_instance()

    def test_wait_for_swarm_polls_multiple_times(self):
        """get_swarm_results is called more than once while the worker is running."""
        orch = _make_orchestrator()
        call_count = 0

        def _get_results_side_effect(worker_id: str):
            nonlocal call_count
            call_count += 1
            # Return bundle on the 3rd call
            if call_count >= 3:
                h = _make_worker_handle(WorkerState.REAPED)
                return WorkerBundle(
                    handle=h,
                    task_results=[],
                    total_eu_consumed=0.0,
                    total_tasks=0,
                    successful_tasks=0,
                )
            return None

        # Monkey-patch the method on this specific instance
        orch.get_swarm_results = _get_results_side_effect  # type: ignore[method-assign]

        bundle = orch.wait_for_swarm("any-worker", timeout_s=5.0)
        assert bundle is not None
        assert call_count == 3


# ===========================================================================
# Part B: ResultBus unit tests
# ===========================================================================


class TestResultBusSingleton:
    """Singleton semantics of ResultBus."""

    def setup_method(self):
        ResultBus.reset_instance()

    def teardown_method(self):
        ResultBus.reset_instance()

    def test_result_bus_singleton(self):
        """Two calls to get_instance() return the identical object."""
        a = ResultBus.get_instance()
        b = ResultBus.get_instance()
        assert a is b

    def test_result_bus_reset_creates_new_instance(self):
        """After reset_instance(), a subsequent get_instance() returns a fresh object."""
        first = ResultBus.get_instance()
        ResultBus.reset_instance()
        second = ResultBus.get_instance()
        assert first is not second


class TestResultBusPostAndDrain:
    """Post/drain round-trip semantics."""

    def setup_method(self):
        ResultBus.reset_instance()

    def teardown_method(self):
        ResultBus.reset_instance()

    def test_result_bus_post_and_drain(self):
        """Posted results are returned by drain_results and then cleared."""
        bus = ResultBus.get_instance()
        tr1 = _make_task_result("w-1")
        tr2 = _make_task_result("w-1")

        bus.post_result(tr1)
        bus.post_result(tr2)

        drained = bus.drain_results("w-1")
        assert len(drained) == 2
        assert tr1 in drained
        assert tr2 in drained

        # Second drain must return [] — results were consumed
        assert bus.drain_results("w-1") == []

    def test_drain_empty_returns_empty_list(self):
        """drain_results on an unknown worker returns []."""
        bus = ResultBus.get_instance()
        assert bus.drain_results("ghost-worker") == []

    def test_result_bus_subscribe_callback_called(self):
        """Registered callback is invoked when a matching result is posted."""
        bus = ResultBus.get_instance()
        received: list[TaskResult] = []

        bus.subscribe("w-2", lambda r: received.append(r))

        tr = _make_task_result("w-2")
        bus.post_result(tr)

        assert len(received) == 1
        assert received[0] is tr

    def test_result_bus_subscribe_callback_called_multiple_posts(self):
        """Callback fires for every posted result, not just the first."""
        bus = ResultBus.get_instance()
        fired: list[str] = []

        bus.subscribe("w-3", lambda r: fired.append(r.task_id))

        for _ in range(5):
            bus.post_result(_make_task_result("w-3"))

        assert len(fired) == 5

    def test_result_bus_callback_not_called_for_other_worker(self):
        """Callback registered for 'w-4' is NOT called when 'w-5' posts a result."""
        bus = ResultBus.get_instance()
        fired: list = []

        bus.subscribe("w-4", lambda r: fired.append(r))
        bus.post_result(_make_task_result("w-5"))

        assert fired == []

    def test_result_bus_clear_removes_state(self):
        """clear() removes both buffered results and callbacks for a worker."""
        bus = ResultBus.get_instance()
        fired: list = []

        bus.post_result(_make_task_result("w-6"))
        bus.subscribe("w-6", lambda r: fired.append(r))
        bus.clear("w-6")

        # Drain returns nothing after clear
        assert bus.drain_results("w-6") == []

        # Old callback must have been removed — subsequent post does not fire it
        bus.post_result(_make_task_result("w-6"))
        assert fired == [], "Cleared callback should not fire on new posts"


class TestResultBusThreadSafety:
    """Concurrent access must be race-condition-free."""

    def setup_method(self):
        ResultBus.reset_instance()

    def teardown_method(self):
        ResultBus.reset_instance()

    def test_result_bus_thread_safety(self):
        """Concurrent posts from many threads produce an exact result count."""
        bus = ResultBus.get_instance()
        worker_id = "w-concurrent"
        NUM_THREADS = 20
        RESULTS_PER_THREAD = 50

        barrier = threading.Barrier(NUM_THREADS)
        errors: list[Exception] = []

        def _poster():
            try:
                barrier.wait()
                for _ in range(RESULTS_PER_THREAD):
                    bus.post_result(_make_task_result(worker_id))
            except Exception as exc:
                errors.append(exc)

        threads = [threading.Thread(target=_poster) for _ in range(NUM_THREADS)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        assert not errors, f"Thread errors: {errors}"

        all_results = bus.drain_results(worker_id)
        assert len(all_results) == NUM_THREADS * RESULTS_PER_THREAD


# ===========================================================================
# Part B: SwarmResultCollector → ResultBus integration
# ===========================================================================


class TestSwarmResultCollectorPostsToResultBus:
    """Verify the collector calls ResultBus.get_instance().post_result()."""

    def setup_method(self):
        ResultBus.reset_instance()

    def teardown_method(self):
        ResultBus.reset_instance()

    def test_swarm_result_collector_posts_to_result_bus(self):
        """When collector processes a TASK_RESULT message, it posts to ResultBus."""
        received_by_primary_cb: list[TaskResult] = []

        collector = SwarmResultCollector(
            result_callback=lambda r: received_by_primary_cb.append(r)
        )

        worker_id = f"w-{uuid.uuid4().hex[:6]}"
        msg = {
            "id": "msg-001",
            "source": worker_id,
            "content": {
                "type": "TASK_RESULT",
                "task_id": "task-xyz",
                "worker_id": worker_id,
                "success": True,
                "output": "all good",
                "eu_consumed": 1.5,
                "duration_s": 0.3,
                "quality_score": 0.95,
                "error": "",
            },
        }

        # Drive the collector synchronously (no thread needed)
        collector._handle_message(msg)

        # Primary callback must have fired
        assert len(received_by_primary_cb) == 1

        # ResultBus must have received the same result
        bus_results = ResultBus.get_instance().drain_results(worker_id)
        assert len(bus_results) == 1
        assert bus_results[0].worker_id == worker_id
        assert bus_results[0].success is True
        assert bus_results[0].eu_consumed == pytest.approx(1.5)

    def test_swarm_result_collector_ignores_non_task_result_messages(self):
        """Messages with type != TASK_RESULT are NOT forwarded to ResultBus."""
        collector = SwarmResultCollector(result_callback=lambda r: None)

        msg = {
            "id": "msg-002",
            "source": "some-worker",
            "content": {"type": "HEARTBEAT", "worker_id": "some-worker"},
        }
        collector._handle_message(msg)

        assert ResultBus.get_instance().drain_results("some-worker") == []

