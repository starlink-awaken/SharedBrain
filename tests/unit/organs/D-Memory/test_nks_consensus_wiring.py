from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# ---
# domain: D-Memory
# layer: test
# status: active
# ---

"""Tests for ConsensusMonitor wiring in NKSTaskPlanner.

Verifies:
- importlib-based ConsensusMonitor import succeeds
- EventBus publish is called on task completion
- NKSTaskPlanner can be instantiated and runs basic tasks
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# NKSTaskPlanner ≡ Test
# 内涵 ≝ {ConsensusMonitor, EventBus, TaskPlanning}
# 外延 ≝ {t | t ∈ D-Memory ∧ tests(t, NKSTaskPlanner)}
# 功能 ⊢ {Import, Emit, Instantiate}
# =============================================================================

import importlib
import sys
import types
from unittest.mock import MagicMock, patch

_EVENT_BUS_MODULE = "nucleus.Z_Microkernel.organs.event_bus"


def _make_event_bus_module(bus: MagicMock, *, bus_factory=None):
    module = types.ModuleType(_EVENT_BUS_MODULE)
    module.BosEvent = lambda **kwargs: kwargs
    module.EventType = types.SimpleNamespace(
        TASK_SUBMITTED="task.submitted",
        TASK_STARTED="task.started",
        TASK_COMPLETED="task.completed",
        TASK_FAILED="task.failed",
    )
    if bus_factory is not None:
        module.get_event_bus = bus_factory
    else:
        module.get_event_bus = MagicMock(return_value=bus)
    return module


def _fresh_nks_task_planner_module():
    module_name = "organs.D_Memory.organs.nks_task_planner"
    # Fail-fast import tests can leave a partially initialized module cached.
    # Always reload a fresh module for consensus wiring checks.
    sys.modules.pop(module_name, None)
    return importlib.import_module(module_name)


class TestConsensusMonitorImportViaImportlib:
    """ConsensusMonitor can be imported via importlib (no direct cross-organ import)."""

    def test_consensus_monitor_import_via_importlib(self):
        mod = importlib.import_module("organs.D_Execution.organs.engine.consensus_monitor")
        assert hasattr(mod, "ConsensusMonitor"), "ConsensusMonitor class must exist"
        monitor = mod.ConsensusMonitor(threshold=0.5, max_agents=5)
        assert monitor is not None

    def test_consensus_monitor_create_group(self):
        mod = importlib.import_module("organs.D_Execution.organs.engine.consensus_monitor")
        monitor = mod.ConsensusMonitor(threshold=0.5, max_agents=5)
        group = monitor.create_group("test-group", ["w1", "w2", "w3"])
        assert group is not None
        assert group.group_id == "test-group"

    def test_consensus_monitor_has_consensus_method(self):
        mod = importlib.import_module("organs.D_Execution.organs.engine.consensus_monitor")
        monitor = mod.ConsensusMonitor(threshold=0.5, max_agents=5)
        monitor.create_group("g1", ["a", "b", "c"])
        # Before any results, consensus_reached should be False
        status = monitor.get_group_status("g1")
        assert status.get("consensus_reached") is False


class TestEventBusEventsEmittedOnTaskComplete:
    """EventBus.publish_sync is called with mapped task events after plan_and_execute."""

    def _make_planner(self):
        planner_mod = _fresh_nks_task_planner_module()
        return planner_mod.NKSTaskPlanner(max_workers=2, consensus_threshold=0.5)

    def test_eventbus_events_emitted_on_task_complete(self):
        planner = self._make_planner()

        mock_bus_instance = MagicMock()
        mock_bus_mod = _make_event_bus_module(mock_bus_instance)

        with patch.dict("sys.modules", {_EVENT_BUS_MODULE: mock_bus_mod}):
            tasks = [{"task_id": "t1", "data": "x"}, {"task_id": "t2", "data": "y"}]
            planner.plan_and_execute(tasks)

        assert mock_bus_instance.publish_sync.called, "EventBus.publish_sync was not called"

        published_events = [call.args[0] for call in mock_bus_instance.publish_sync.call_args_list]
        event_types = [event["event_type"] for event in published_events]
        assert "task.completed" in event_types, (
            f"Expected task.completed in event types, got: {event_types}"
        )

    def test_eventbus_task_started_event_emitted(self):
        planner = self._make_planner()

        mock_bus_instance = MagicMock()
        mock_bus_mod = _make_event_bus_module(mock_bus_instance)

        with patch.dict("sys.modules", {_EVENT_BUS_MODULE: mock_bus_mod}):
            planner.plan_and_execute([{"task_id": "t1"}])

        published_events = [call.args[0] for call in mock_bus_instance.publish_sync.call_args_list]
        event_types = [event["event_type"] for event in published_events]
        assert "task.started" in event_types, (
            f"Expected task.started in event types, got: {event_types}"
        )

    def test_no_eventbus_does_not_raise(self):
        """EventBus unavailability must never propagate to the caller."""
        planner = self._make_planner()
        with patch.dict("sys.modules", {_EVENT_BUS_MODULE: None}):
            # Should not raise even when event_bus module is unavailable
            result = planner.plan_and_execute([{"task_id": "t1"}])
        assert isinstance(result, list)

    def test_emit_event_reports_false_without_eventbus(self):
        planner_mod = _fresh_nks_task_planner_module()

        with patch.dict("sys.modules", {_EVENT_BUS_MODULE: None}):
            assert planner_mod._emit_event("nks.task.started", {}) is False

    def test_emit_event_reports_false_on_eventbus_loader_oserror(self):
        planner_mod = _fresh_nks_task_planner_module()

        mock_bus_instance = MagicMock()

        def _raise_oserror():
            raise OSError("event bus loader failed")

        mock_bus_mod = _make_event_bus_module(
            mock_bus_instance,
            bus_factory=_raise_oserror,
        )

        with patch.dict("sys.modules", {_EVENT_BUS_MODULE: mock_bus_mod}):
            assert planner_mod._emit_event("nks.task.started", {}) is False


class TestNKSPlannerInstantiation:
    """Basic smoke tests for NKSTaskPlanner."""

    def test_nks_planner_instantiation(self):
        planner_mod = _fresh_nks_task_planner_module()
        planner = planner_mod.NKSTaskPlanner()
        assert planner is not None
        assert planner.max_workers >= 1
        assert 0 < planner.consensus_threshold <= 1.0

    def test_plan_and_execute_empty(self):
        planner_mod = _fresh_nks_task_planner_module()
        planner = planner_mod.NKSTaskPlanner()
        result = planner.plan_and_execute([])
        assert result == []

    def test_plan_and_execute_single_task(self):
        planner_mod = _fresh_nks_task_planner_module()
        planner = planner_mod.NKSTaskPlanner(max_workers=2)
        tasks = [{"task_id": "single", "value": 42}]
        results = planner.plan_and_execute(tasks)
        assert len(results) == 1
        assert results[0]["value"] == 42

    def test_plan_and_execute_with_custom_worker_fn(self):
        planner_mod = _fresh_nks_task_planner_module()
        planner = planner_mod.NKSTaskPlanner(max_workers=3)
        tasks = [{"task_id": f"t{i}", "n": i} for i in range(4)]

        def double(t):
            return {"result": t["n"] * 2}

        results = planner.plan_and_execute(tasks, worker_fn=double)
        # ConsensusMonitor may early-stop, so we may get 2-4 results
        assert 2 <= len(results) <= 4, f"Expected 2-4 results, got {len(results)}"
        for r in results:
            assert r["result"] in {0, 2, 4, 6}

    def test_plan_and_execute_assigns_task_ids(self):
        """Tasks without task_id get one auto-assigned."""
        planner_mod = _fresh_nks_task_planner_module()
        planner = planner_mod.NKSTaskPlanner(max_workers=2)
        results = planner.plan_and_execute([{"value": 1}, {"value": 2}])
        assert len(results) == 2

    def test_consensus_monitor_wired_gracefully(self):
        """ConsensusMonitor import failure must not break plan_and_execute."""
        planner_mod = _fresh_nks_task_planner_module()
        planner = planner_mod.NKSTaskPlanner(max_workers=2)

        import sys

        saved = sys.modules.get("organs.D_Execution.organs.engine.consensus_monitor")
        sys.modules["organs.D_Execution.organs.engine.consensus_monitor"] = None  # type: ignore[assignment]
        try:
            results = planner.plan_and_execute([{"task_id": "t1"}, {"task_id": "t2"}])
            assert len(results) == 2
        finally:
            if saved is None:
                sys.modules.pop("organs.D_Execution.organs.engine.consensus_monitor", None)
            else:
                sys.modules["organs.D_Execution.organs.engine.consensus_monitor"] = saved

    def test_build_consensus_monitor_returns_none_on_loader_oserror(self):
        planner_mod = _fresh_nks_task_planner_module()
        planner = planner_mod.NKSTaskPlanner(max_workers=2)

        with patch(
            "organs.D_Memory.organs.nks_task_planner.importlib.import_module",
            side_effect=OSError("consensus monitor loader failed"),
        ):
            assert planner._build_consensus_monitor(2) is None
