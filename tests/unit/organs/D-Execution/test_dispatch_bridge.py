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

import asyncio
import sqlite3
import sys
import threading
import types
import uuid
from unittest.mock import MagicMock, patch

import pytest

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
    from organs.D_Execution.organs.agent_orchestrator import (
        ArterialOrchestrator,
        SwarmDispatchError,
    )

from nucleus.Z_Spore.interfaces.swarm import (
    TaskResult,
    WorkerBundle,
    WorkerHandle,
    WorkerState,
)

# ResultBus
from organs.D_Execution.organs.engine.result_bus import ResultBus

# SwarmResultCollector
from organs.D_Execution.organs.engine.swarm_result_collector import SwarmResultCollector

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


def _register_module(
    monkeypatch: pytest.MonkeyPatch, name: str, **attrs: object
) -> types.ModuleType:
    """Install a synthetic module for lazy imports used by the orchestrator."""
    module = types.ModuleType(name)
    for key, value in attrs.items():
        setattr(module, key, value)
    monkeypatch.setitem(sys.modules, name, module)
    return module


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

    def test_dispatch_to_swarm_forwards_soul_context(self):
        """dispatch_to_swarm() forwards cockpit/sovereignty context to spawn()."""
        orch = _make_orchestrator()
        expected_handle = _make_worker_handle()
        soul_context = {
            "role_id": "work-assistant",
            "node_id": "node-cockpit",
            "owner_id": "@prime",
            "session_id": "sess-cockpit",
            "cockpit_mode": True,
            "governance_scope": "cockpit",
            "risk_tier": "high",
        }

        mock_swarm = MagicMock()
        mock_swarm.spawn.return_value = expected_handle
        orch._swarm_manager = mock_swarm

        handle = orch.dispatch_to_swarm(
            "Draft the executive plan",
            capability="agent.cli.work",
            eu_budget=2.5,
            soul_context=soul_context,
        )

        passed_context = mock_swarm.spawn.call_args.kwargs["soul_context"]
        assert passed_context["role_id"] == soul_context["role_id"]
        assert passed_context["node_id"] == soul_context["node_id"]
        assert passed_context["owner_id"] == soul_context["owner_id"]
        assert passed_context["session_id"] == soul_context["session_id"]
        assert passed_context["cockpit_mode"] is True
        assert handle is expected_handle

    def test_dispatch_to_swarm_enriches_soul_context_with_orchestration_hint(self):
        """dispatch_to_swarm() injects orchestration metadata without mutating caller input."""
        orch = _make_orchestrator()
        expected_handle = _make_worker_handle()
        soul_context = {
            "role_id": "work-assistant",
            "node_id": "node-cockpit",
            "owner_id": "@prime",
            "session_id": "sess-cockpit",
            "cockpit_mode": True,
            "governance_scope": "cockpit",
            "risk_tier": "high",
        }

        mock_swarm = MagicMock()
        mock_swarm.spawn.return_value = expected_handle
        orch._swarm_manager = mock_swarm

        orch.dispatch_to_swarm(
            "Draft the executive plan",
            capability="agent.cli.work",
            eu_budget=2.5,
            soul_context=soul_context,
        )

        passed_context = mock_swarm.spawn.call_args.kwargs["soul_context"]
        assert passed_context is not soul_context
        assert "orchestration" not in soul_context
        assert passed_context["orchestration"]["goal"] == "Draft the executive plan"
        assert passed_context["orchestration"]["target"] == "agent.cli.work"
        assert passed_context["orchestration"]["input_payload"] == {
            "dispatch_capability": "agent.cli.work",
            "dispatch_eu_budget": 2.5,
        }

    def test_dispatch_to_swarm_projects_orchestration_metadata_onto_handle(self):
        """dispatch_to_swarm() annotates the returned handle with orchestration metadata."""
        orch = _make_orchestrator()
        expected_handle = _make_worker_handle(WorkerState.ACTIVE)
        soul_context = {
            "role_id": "work-assistant",
            "node_id": "node-cockpit",
            "owner_id": "@prime",
            "session_id": "sess-cockpit",
            "cockpit_mode": True,
            "governance_scope": "cockpit",
            "risk_tier": "high",
        }

        mock_swarm = MagicMock()
        mock_swarm.spawn.return_value = expected_handle
        orch._swarm_manager = mock_swarm

        handle = orch.dispatch_to_swarm(
            "Draft the executive plan",
            capability="agent.cli.work",
            eu_budget=2.5,
            soul_context=soul_context,
        )

        assert getattr(handle, "orchestration_target", "") == "agent.cli.work"
        assert getattr(handle, "control_plane", "") == "cockpit"
        assert getattr(handle, "controller_session_id", "") == "sess-cockpit"
        assert getattr(handle, "orchestration_id", "").startswith("orch-")

    def test_dispatch_to_swarm_frozen_governance_blocks_dispatch(self):
        """Frozen governance state should block swarm dispatch before spawn()."""
        orch = _make_orchestrator()
        soul_context = {
            "role_id": "work-assistant",
            "node_id": "node-cockpit",
            "owner_id": "@prime",
            "session_id": "sess-cockpit",
            "cockpit_mode": True,
            "governance_scope": "cockpit",
            "governance_status": "FROZEN",
        }

        mock_swarm = MagicMock()
        orch._swarm_manager = mock_swarm

        with pytest.raises(SwarmDispatchError, match="FROZEN"):
            orch.dispatch_to_swarm(
                "Do not dispatch this frozen worker",
                capability="agent.cli.work",
                eu_budget=2.5,
                soul_context=soul_context,
            )

        mock_swarm.spawn.assert_not_called()

    def test_dispatch_to_swarm_degraded_governance_caps_budget(self):
        """Degraded governance state should lower the runtime budget before spawn()."""
        orch = _make_orchestrator()
        expected_handle = _make_worker_handle(WorkerState.ACTIVE)
        soul_context = {
            "role_id": "work-assistant",
            "node_id": "node-cockpit",
            "owner_id": "@prime",
            "session_id": "sess-cockpit",
            "cockpit_mode": True,
            "governance_scope": "cockpit",
            "governance_status": "DEGRADED",
        }

        mock_swarm = MagicMock()
        mock_swarm.spawn.return_value = expected_handle
        orch._swarm_manager = mock_swarm

        orch.dispatch_to_swarm(
            "Run in safe mode",
            capability="agent.cli.work",
            eu_budget=2.5,
            soul_context=soul_context,
        )

        assert mock_swarm.spawn.call_args.args[1] == 0.5
        passed_context = mock_swarm.spawn.call_args.kwargs["soul_context"]
        assert passed_context["governance_status"] == "DEGRADED"
        assert passed_context["orchestration"]["input_payload"]["dispatch_eu_budget"] == 0.5

    def test_dispatch_to_swarm_rejects_non_mapping_orchestration_context(self):
        """Invalid orchestration payloads should fail fast with a contract error."""
        orch = _make_orchestrator()
        mock_swarm = MagicMock()
        mock_swarm.spawn.return_value = _make_worker_handle(WorkerState.ACTIVE)
        orch._swarm_manager = mock_swarm

        with pytest.raises(SwarmDispatchError, match="orchestration"):
            orch.dispatch_to_swarm(
                "Run in safe mode",
                capability="agent.cli.work",
                eu_budget=2.5,
                soul_context={"governance_status": "ACTIVE", "orchestration": []},
            )

        mock_swarm.spawn.assert_not_called()

    def test_dispatch_to_swarm_rejects_non_list_governance_history(self):
        """Governance history must be list-shaped when present."""
        orch = _make_orchestrator()
        mock_swarm = MagicMock()
        mock_swarm.spawn.return_value = _make_worker_handle(WorkerState.ACTIVE)
        orch._swarm_manager = mock_swarm

        with pytest.raises(SwarmDispatchError, match="governance_history"):
            orch.dispatch_to_swarm(
                "Run in safe mode",
                capability="agent.cli.work",
                eu_budget=2.5,
                soul_context={
                    "governance_status": "DEGRADED",
                    "governance_history": "invalid",
                },
            )

        mock_swarm.spawn.assert_not_called()

    def test_dispatch_to_swarm_swarm_unavailable_raises_error(self):
        """SwarmDispatchError is raised when SwarmLifecycleManager cannot be loaded."""
        orch = _make_orchestrator()
        orch._swarm_manager = None  # force lazy init

        # Make both import paths unavailable
        with patch.dict(
            sys.modules,
            {
                "organs.D_Execution.organs.swarm_lifecycle_manager": None,  # type: ignore[dict-item]
                "swarm_lifecycle_manager": None,  # type: ignore[dict-item]
            },
        ):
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
            except Exception as exc:  # noqa: BLE001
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

    def test_get_swarm_results_preserves_orchestration_metadata(self):
        """Returned bundle keeps orchestration metadata from the worker handle."""
        orch = _make_orchestrator()
        handle = _make_worker_handle(WorkerState.REAPED)
        handle.orchestration_id = "orch-bridge-001"
        handle.orchestration_target = "agent.cli.work"
        handle.control_plane = "cockpit"
        tr = _make_task_result(handle.worker_id)
        object.__setattr__(handle, "_task_results", [tr])

        mock_swarm = MagicMock()
        mock_swarm.get_handle.return_value = handle
        orch._swarm_manager = mock_swarm

        bundle = orch.get_swarm_results(handle.worker_id)

        assert getattr(bundle, "orchestration_id", "") == "orch-bridge-001"
        assert getattr(bundle, "orchestration_target", "") == "agent.cli.work"
        assert getattr(bundle, "control_plane", "") == "cockpit"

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
        from nucleus.Z_Spore.interfaces.structured_error import BosError as StructuredBosError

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


class TestAggregateResults:
    def test_aggregate_results_projects_orchestration_metadata(self):
        """aggregate_results() keeps per-worker orchestration metadata on the report."""
        orch = _make_orchestrator()
        handle = _make_worker_handle(WorkerState.REAPED)
        handle.orchestration_id = "orch-bridge-002"
        handle.orchestration_target = "agent.cli.work"
        handle.control_plane = "cockpit"
        object.__setattr__(handle, "_task_results", [_make_task_result(handle.worker_id)])

        mock_swarm = MagicMock()
        mock_swarm.get_handle.return_value = handle
        orch._swarm_manager = mock_swarm

        report = orch.aggregate_results([handle.worker_id], task_id="TASK-AGG-001")

        metadata = getattr(report, "orchestration_metadata", {})
        assert handle.worker_id in metadata
        assert metadata[handle.worker_id]["orchestration_id"] == "orch-bridge-002"
        assert metadata[handle.worker_id]["orchestration_target"] == "agent.cli.work"
        assert metadata[handle.worker_id]["control_plane"] == "cockpit"

    def test_aggregate_results_renders_orchestration_metadata_in_markdown(self):
        """Rendered markdown includes orchestration metadata for audit visibility."""
        orch = _make_orchestrator()
        handle = _make_worker_handle(WorkerState.REAPED)
        handle.orchestration_id = "orch-bridge-003"
        handle.orchestration_target = "agent.cli.work"
        handle.control_plane = "cockpit"
        object.__setattr__(handle, "_task_results", [_make_task_result(handle.worker_id)])

        mock_swarm = MagicMock()
        mock_swarm.get_handle.return_value = handle
        orch._swarm_manager = mock_swarm

        report = orch.aggregate_results([handle.worker_id], task_id="TASK-AGG-002")

        assert "## Orchestration Metadata" in report.markdown_report
        assert "orch-bridge-003" in report.markdown_report
        assert "agent.cli.work" in report.markdown_report
        assert "cockpit" in report.markdown_report


class TestExceptionBoundaries:
    """Unexpected programmer errors should surface instead of being silently swallowed."""

    @pytest.mark.asyncio
    async def test_handle_spawn_propagates_unexpected_runtime_error(
        self, monkeypatch: pytest.MonkeyPatch
    ):
        orch = _make_orchestrator()
        monkeypatch.setattr(orch, "receive_vision", lambda _intent: "VIS-RED")
        task_calls: list[object] = []

        def _discard_task(coro):
            task_calls.append(coro)
            coro.close()
            return MagicMock()

        monkeypatch.setattr(asyncio, "create_task", _discard_task)

        class BrokenGraph:
            @staticmethod
            def add_fact(*_args, **_kwargs) -> None:
                raise RuntimeError("graph exploded")

        _register_module(
            monkeypatch,
            "organs.D_Memory.organs.fact_graph",
            Graph=BrokenGraph,
        )

        with pytest.raises(RuntimeError, match="graph exploded"):
            await orch._handle_spawn({"intent": "repair memory", "parent_id": "VIS-PARENT"})

        assert task_calls == []

    @pytest.mark.asyncio
    async def test_handover_baton_propagates_unexpected_top_node_error(
        self,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        orch = _make_orchestrator()

        class BrokenRouter:
            @staticmethod
            async def call(*_args, **_kwargs):
                raise RuntimeError("top-node lookup exploded")

        _register_module(
            monkeypatch,
            "nucleus.Z_Microkernel.organs.uri_router",
            Router=BrokenRouter,
        )

        with pytest.raises(RuntimeError, match="top-node lookup exploded"):
            await orch.handover_baton("VIS-RED")

    @pytest.mark.asyncio
    async def test_execute_symphony_propagates_unexpected_reputation_report_error(
        self,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        orch = _make_orchestrator()
        orch._arena = MagicMock()
        orch._arena.perform_final_review.return_value = {"verdict": "PASSED"}
        orch._evolver = None

        async def _noop_phase(_vision_id: str) -> None:
            return None

        async def _approve(*_args, **_kwargs) -> bool:
            return True

        monkeypatch.setattr(orch, "_phase_anchoring", _noop_phase)
        monkeypatch.setattr(orch, "_phase_scaffolding", _noop_phase)
        monkeypatch.setattr(orch, "_phase_implementation", _noop_phase)
        monkeypatch.setattr(orch, "_phase_polishing", _noop_phase)
        monkeypatch.setattr(orch, "_master_approve", _approve)
        monkeypatch.setattr(orch, "_recruit_symphony_master", lambda _vision_id: None)
        monkeypatch.setattr(orch, "checkpoint_vision", lambda *_args, **_kwargs: None)

        async def _passthrough_inject(_vid: str, _content: str, ctx: dict) -> dict:
            return ctx

        monkeypatch.setattr(orch, "_inject_harvest_knowledge", _passthrough_inject)
        monkeypatch.setattr(
            orch._store,
            "get",
            lambda _vision_id: types.SimpleNamespace(
                task_id="VIS-RED",
                intent="repair reputation",
                metadata={},
            ),
        )

        db_conn = MagicMock()
        db_conn.execute.return_value.fetchone.return_value = {
            "current_phase": "COMPLETED",
            "context_snapshot": "{}",
        }
        db_conn.row_factory = sqlite3.Row
        monkeypatch.setattr(sqlite3, "connect", lambda *_args, **_kwargs: db_conn)

        class BrokenRouter:
            @staticmethod
            async def call(*_args, **_kwargs):
                raise RuntimeError("reputation report exploded")

        _register_module(
            monkeypatch,
            "nucleus.Z_Microkernel.organs.uri_router",
            Router=BrokenRouter,
        )

        with pytest.raises(RuntimeError, match="reputation report exploded"):
            await orch.execute_symphony("VIS-RED")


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

    def test_result_bus_isolates_runtime_callback_failures(self):
        """Runtime callback failures should be logged and isolated, not stop other subscribers."""
        bus = ResultBus.get_instance()
        fired: list[str] = []

        def _runtime_failure(_result: TaskResult) -> None:
            raise RuntimeError("callback offline")

        bus.subscribe("w-runtime", _runtime_failure)
        bus.subscribe("w-runtime", lambda r: fired.append(r.task_id))

        with patch.object(sys.modules[ResultBus.__module__]._log, "warning") as log_warning:
            result = _make_task_result("w-runtime")
            bus.post_result(result)

        assert fired == [result.task_id]
        log_warning.assert_called_once()

    def test_result_bus_bubbles_programming_callback_bug(self):
        """Programming bugs in callbacks should surface instead of being flattened into warnings."""
        bus = ResultBus.get_instance()

        def _buggy_callback(_result: TaskResult) -> None:
            raise TypeError("callback programming bug")

        bus.subscribe("w-buggy", _buggy_callback)

        with pytest.raises(TypeError, match="callback programming bug"):
            bus.post_result(_make_task_result("w-buggy"))

    def test_result_bus_callback_not_called_for_other_worker(self):
        """Callback registered for 'w-4' is NOT called when 'w-5' posts a result."""
        bus = ResultBus.get_instance()
        fired: list = []

        bus.subscribe("w-4", lambda r: fired.append(r))
        bus.post_result(_make_task_result("w-5"))

        assert fired == []

    def test_result_bus_unsubscribe_task_removes_only_matching_subscription(self):
        """Task-scoped cleanup should preserve unrelated subscriptions for the same worker."""
        bus = ResultBus.get_instance()
        fired: list[str] = []

        bus.subscribe("w-task", lambda r: fired.append("task-a"), task_id="task-a")
        bus.subscribe("w-task", lambda r: fired.append("task-b"), task_id="task-b")

        assert bus.subscription_count("w-task") == 2
        assert bus.unsubscribe_task("w-task", "task-a") is True
        assert bus.subscription_count("w-task") == 1

        result = _make_task_result("w-task")
        result.task_id = "task-b"
        bus.post_result(result)

        assert fired == ["task-b"]

    def test_result_bus_unsubscribe_by_callback_preserves_legacy_semantics(self):
        """Callback-based unsubscribe remains available for existing callers."""
        bus = ResultBus.get_instance()
        fired: list[str] = []

        def _callback(result: TaskResult) -> None:
            fired.append(result.task_id)

        bus.subscribe("w-unsub", _callback)

        assert bus.unsubscribe("w-unsub", _callback) is True
        assert bus.subscription_count("w-unsub") == 0

        bus.post_result(_make_task_result("w-unsub"))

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

    def test_result_bus_list_results_preserves_orchestration_metadata(self):
        """Persisted result snapshots retain orchestration and control-plane fields."""
        bus = ResultBus.get_instance()
        result = _make_task_result("w-meta")
        result.orchestration_id = "orch-777"
        result.orchestration_target = "agent_cli:review"
        result.orchestration_goal = "Review synthesis"
        result.control_plane = "cockpit"
        result.controller_session_id = "sess-123"
        result.controller_node_id = "node-abc"

        bus.post_result(result)

        listed = bus.list_results()
        assert listed
        record = next(item for item in listed if item["worker_id"] == "w-meta")
        assert record["orchestration_id"] == "orch-777"
        assert record["orchestration_target"] == "agent_cli:review"
        assert record["orchestration_goal"] == "Review synthesis"
        assert record["control_plane"] == "cockpit"
        assert record["controller_session_id"] == "sess-123"
        assert record["controller_node_id"] == "node-abc"

    def test_result_bus_apply_governance_action_updates_persisted_status(self):
        """Governance action should update persisted result state and history."""
        bus = ResultBus.get_instance()
        result = _make_task_result("w-govern")
        result.task_id = "task-govern"
        bus.post_result(result)

        updated = bus.apply_governance_action(
            task_id="task-govern",
            worker_id="w-govern",
            action="freeze",
            actor_id="governance-core",
            reason="manual freeze",
        )

        assert updated["governance_status"] == "FROZEN"
        assert updated["last_action"] == "FREEZE"
        listed = bus.list_results()
        record = next(item for item in listed if item["worker_id"] == "w-govern")
        assert record["governance_status"] == "FROZEN"
        assert record["governance_history"][-1]["reason"] == "manual freeze"

    def test_result_bus_apply_governance_action_returns_task_scope_batch_metadata(self):
        """Task-scoped governance updates should report affected workers explicitly."""
        bus = ResultBus.get_instance()
        result_a = _make_task_result("w-batch-a")
        result_a.task_id = "task-batch"
        result_b = _make_task_result("w-batch-b")
        result_b.task_id = "task-batch"
        bus.post_result(result_a)
        bus.post_result(result_b)

        updated = bus.apply_governance_action(
            task_id="task-batch",
            worker_id=None,
            action="downgrade",
            actor_id="governance-core",
            reason="safe mode",
        )

        assert updated["target_scope"] == "task"
        assert updated["affected_count"] == 2
        assert updated["affected_workers"] == ["w-batch-a", "w-batch-b"]
        assert updated["governance_status"] == "DEGRADED"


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
            except Exception as exc:  # noqa: BLE001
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

        collector = SwarmResultCollector(result_callback=lambda r: received_by_primary_cb.append(r))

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

    def test_swarm_result_collector_preserves_orchestration_metadata(self):
        """TASK_RESULT payload metadata is carried through callback and ResultBus."""
        received_by_primary_cb: list[TaskResult] = []
        collector = SwarmResultCollector(result_callback=lambda r: received_by_primary_cb.append(r))

        worker_id = f"w-{uuid.uuid4().hex[:6]}"
        msg = {
            "id": "msg-003",
            "source": worker_id,
            "content": {
                "type": "TASK_RESULT",
                "task_id": "task-meta",
                "worker_id": worker_id,
                "success": True,
                "output": "all good",
                "eu_consumed": 1.5,
                "duration_s": 0.3,
                "quality_score": 0.95,
                "error": "",
                "orchestration_id": "orch-888",
                "orchestration_target": "agent_cli:writer",
                "orchestration_goal": "Write summary",
                "control_plane": "cockpit",
                "controller_session_id": "sess-456",
                "controller_node_id": "node-def",
            },
        }

        collector._handle_message(msg)

        result = received_by_primary_cb[0]
        assert result.orchestration_id == "orch-888"
        assert result.orchestration_target == "agent_cli:writer"
        assert result.orchestration_goal == "Write summary"
        assert result.control_plane == "cockpit"
        assert result.controller_session_id == "sess-456"
        assert result.controller_node_id == "node-def"

        bus_results = ResultBus.get_instance().drain_results(worker_id)
        assert bus_results[0].orchestration_id == "orch-888"
