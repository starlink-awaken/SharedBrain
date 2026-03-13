# ---
# domain: D-Execution
# layer: test
# status: active
# ---
"""Tests for ConsensusMonitor fanout via record_task_result()."""
from __future__ import annotations

from dataclasses import dataclass, field
from unittest.mock import MagicMock
import time

import pytest


def _make_slm():
    """Build a SwarmLifecycleManager with a minimal mocked hatcher."""
    with __import__("unittest.mock", fromlist=["patch"]).patch(
        "organs.D_Execution.organs.swarm_lifecycle_manager.SporeRegistry"
    ):
        from organs.D_Execution.organs.swarm_lifecycle_manager import SwarmLifecycleManager

        hatcher = MagicMock()
        hatcher.active_workers = {}
        return SwarmLifecycleManager.__new__(SwarmLifecycleManager), hatcher


def _build_handle(worker_id: str = "w1"):
    from nucleus.interfaces.swarm import WorkerHandle, WorkerState

    return WorkerHandle(
        worker_id=worker_id,
        spore_id="test-spore",
        pid=12345,
        state=WorkerState.ACTIVE,
        eu_budget=1.0,
    )


def _build_result(worker_id: str = "w1", success: bool = True):
    from nucleus.interfaces.swarm import TaskResult

    return TaskResult(
        task_id="t1",
        worker_id=worker_id,
        success=success,
        eu_consumed=0.1,
        output="ok",
        quality_score=0.9,
    )


class TestConsensusFanoutWiring:
    def _slm_with_worker(self, worker_id: str = "w1"):
        """Return an SLM instance with one worker pre-registered."""
        from organs.D_Execution.organs.swarm_lifecycle_manager import SwarmLifecycleManager
        import threading

        slm = object.__new__(SwarmLifecycleManager)
        slm._lock = threading.RLock()
        slm._workers = {}
        slm._consensus_monitor = None
        slm._nectar_engine = None
        slm._hatcher = MagicMock()
        slm._result_collector = None
        slm._event_bus = None
        slm._workers[worker_id] = _build_handle(worker_id)
        return slm

    def test_on_result_called_when_monitor_present(self):
        slm = self._slm_with_worker("w1")
        mock_monitor = MagicMock()
        slm._consensus_monitor = mock_monitor

        result = _build_result("w1")
        slm.record_task_result(result)

        mock_monitor.on_result.assert_called_once_with(result)

    def test_no_error_when_monitor_none(self):
        slm = self._slm_with_worker("w2")
        assert slm._consensus_monitor is None

        result = _build_result("w2")
        slm.record_task_result(result)  # must not raise

    def test_monitor_exception_is_swallowed(self):
        slm = self._slm_with_worker("w3")
        mock_monitor = MagicMock()
        mock_monitor.on_result.side_effect = RuntimeError("monitor crashed")
        slm._consensus_monitor = mock_monitor

        result = _build_result("w3")
        slm.record_task_result(result)  # must not propagate
        mock_monitor.on_result.assert_called_once()

    def test_result_still_stored_when_monitor_raises(self):
        slm = self._slm_with_worker("w4")
        mock_monitor = MagicMock()
        mock_monitor.on_result.side_effect = ValueError("bad")
        slm._consensus_monitor = mock_monitor

        result = _build_result("w4")
        slm.record_task_result(result)

        handle = slm._workers["w4"]
        assert hasattr(handle, "_task_results")
        assert result in handle._task_results
