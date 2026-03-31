from __future__ import annotations

"""
---
Type: test
Status: active
Layer: D-Execution
Summary: Comprehensive unit tests for SwarmResultCollector — daemon thread lifecycle,
  TASK_RESULT message parsing, callback invocation, malformed JSON handling,
  and message ordering.
Owner: SharedBrain
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test_SwarmResultCollector ≡ Test
# 内涵 ≝ {Test, Swarm, Result, Collector}
# 外延 ≝ {e | e ∈ D-Execution/engine ∧ tests(e, SwarmResultCollector)}
# 功能 ⊢ {Start, Stop, Parse, Dispatch, Resilience}
# =============================================================================

import json
import logging
import time
from unittest.mock import MagicMock

import pytest

# ---------------------------------------------------------------------------
# Imports under test
# ---------------------------------------------------------------------------
from nucleus.Z_Spore.interfaces.swarm import TaskResult
from organs.D_Execution.organs.engine.swarm_result_collector import SwarmResultCollector

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _task_result_payload(
    worker_id: str = "worker_abc",
    task_id: str = "task-001",
    success: bool = True,
    eu_consumed: float = 12.5,
) -> dict:
    """Return a valid TASK_RESULT payload dict."""
    return {
        "type": "TASK_RESULT",
        "task_id": task_id,
        "worker_id": worker_id,
        "success": success,
        "output": "task completed",
        "eu_consumed": eu_consumed,
        "duration_s": 2.3,
        "quality_score": 0.85,
        "error": "",
    }


def _bus_message(payload: dict | str, msg_id: str = "msg-001") -> dict:
    """Wrap a payload in a minimal bus message envelope."""
    if isinstance(payload, dict):
        content = json.dumps(payload)
    else:
        content = payload
    return {"id": msg_id, "content": content, "source": "test-worker", "summary": ""}


# ===========================================================================
# 1. Thread lifecycle — start() and stop()
# ===========================================================================


class TestThreadLifecycle:
    """Tests for start() and stop() daemon thread management."""

    def test_start_launches_daemon_thread(self):
        """start() creates and starts a daemon thread."""
        callback = MagicMock()
        collector = SwarmResultCollector(result_callback=callback)
        assert collector._thread is None or not collector._thread.is_alive()

        collector.start()
        try:
            assert collector._running is True
            assert collector._thread is not None
            assert collector._thread.is_alive()
            assert collector._thread.daemon is True
        finally:
            collector.stop()

    def test_stop_signals_thread_to_exit(self):
        """stop() sets _running to False, signalling the thread to exit."""
        callback = MagicMock()
        collector = SwarmResultCollector(result_callback=callback)
        collector.start()
        collector.stop()
        assert collector._running is False

    def test_start_is_idempotent(self):
        """Calling start() twice does not create a second thread."""
        callback = MagicMock()
        collector = SwarmResultCollector(result_callback=callback)
        collector.start()
        try:
            first_thread = collector._thread
            collector.start()  # second call — should be no-op
            assert collector._thread is first_thread
        finally:
            collector.stop()

    def test_thread_is_named_swarm_result_collector(self):
        """The daemon thread has the expected name for debugging."""
        callback = MagicMock()
        collector = SwarmResultCollector(result_callback=callback)
        collector.start()
        try:
            assert collector._thread.name == "SwarmResultCollector"
        finally:
            collector.stop()


# ===========================================================================
# 2. Message parsing — _handle_message()
# ===========================================================================


class TestMessageParsing:
    """Tests for _handle_message() — JSON parsing and TaskResult construction."""

    def _make_collector(self) -> tuple[SwarmResultCollector, MagicMock]:
        callback = MagicMock()
        return SwarmResultCollector(result_callback=callback), callback

    def test_valid_task_result_json_invokes_callback(self):
        """Valid TASK_RESULT JSON message causes the result callback to be called."""
        collector, callback = self._make_collector()
        payload = _task_result_payload()
        msg = _bus_message(payload)

        collector._handle_message(msg)

        callback.assert_called_once()
        result: TaskResult = callback.call_args[0][0]
        assert result.worker_id == "worker_abc"
        assert result.task_id == "task-001"
        assert result.success is True

    def test_valid_task_result_constructs_correct_task_result(self):
        """_handle_message() builds a TaskResult with all fields populated."""
        collector, callback = self._make_collector()
        payload = _task_result_payload(eu_consumed=42.0, success=False)
        msg = _bus_message(payload)

        collector._handle_message(msg)

        result: TaskResult = callback.call_args[0][0]
        assert result.eu_consumed == 42.0
        assert result.success is False
        assert result.duration_s == pytest.approx(2.3)
        assert result.quality_score == pytest.approx(0.85)

    def test_valid_task_result_preserves_orchestration_metadata(self):
        """TASK_RESULT payload carries orchestration metadata into TaskResult."""
        collector, callback = self._make_collector()
        payload = _task_result_payload()
        payload.update(
            {
                "orchestration_id": "orch-999",
                "orchestration_target": "agent_cli:audit",
                "orchestration_goal": "Audit execution",
                "control_plane": "cockpit",
                "controller_session_id": "sess-999",
                "controller_node_id": "node-999",
            }
        )

        collector._handle_message(_bus_message(payload))

        result: TaskResult = callback.call_args[0][0]
        assert result.orchestration_id == "orch-999"
        assert result.orchestration_target == "agent_cli:audit"
        assert result.orchestration_goal == "Audit execution"
        assert result.control_plane == "cockpit"
        assert result.controller_session_id == "sess-999"
        assert result.controller_node_id == "node-999"

    def test_malformed_json_does_not_crash(self):
        """Malformed JSON content is silently skipped — no exception raised."""
        collector, callback = self._make_collector()
        msg = _bus_message("{this is not valid json}")

        # Should not raise
        collector._handle_message(msg)
        callback.assert_not_called()

    def test_non_task_result_type_is_ignored(self):
        """Messages with type != 'TASK_RESULT' are silently ignored."""
        collector, callback = self._make_collector()
        payload = {
            "type": "HEARTBEAT",
            "worker_id": "worker_abc",
            "eu_consumed": 5.0,
        }
        msg = _bus_message(payload)

        collector._handle_message(msg)
        callback.assert_not_called()

    def test_dict_content_accepted_directly(self):
        """_handle_message() accepts pre-parsed dict in msg['content']."""
        collector, callback = self._make_collector()
        payload = _task_result_payload()
        msg = {"id": "msg-x", "content": payload, "source": "worker_abc", "summary": ""}

        collector._handle_message(msg)
        callback.assert_called_once()

    def test_empty_content_does_not_crash(self):
        """Empty content string is silently skipped."""
        collector, callback = self._make_collector()
        msg = {"id": "msg-z", "content": "", "source": "worker", "summary": ""}

        # Should not raise
        collector._handle_message(msg)
        callback.assert_not_called()


# ===========================================================================
# 3. Multiple results delivered in order
# ===========================================================================


class TestMultipleResults:
    """Tests for ordered multi-result delivery."""

    def test_multiple_results_delivered_to_callback_in_order(self):
        """Multiple TASK_RESULT messages are dispatched to callback in sequence."""
        received: list[TaskResult] = []
        collector = SwarmResultCollector(result_callback=received.append)

        payloads = [
            _task_result_payload(task_id=f"task-{i:03d}", eu_consumed=float(i)) for i in range(5)
        ]
        for i, payload in enumerate(payloads):
            msg = _bus_message(payload, msg_id=f"msg-{i:03d}")
            collector._handle_message(msg)

        assert len(received) == 5
        for i, result in enumerate(received):
            assert result.task_id == f"task-{i:03d}"
            assert result.eu_consumed == pytest.approx(float(i))


# ===========================================================================
# 4. Integration: poll loop invokes callback via mocked bridge
# ===========================================================================


class TestPollLoopIntegration:
    """Integration tests for the full poll loop with a mocked message bus bridge."""

    def test_poll_loop_invokes_callback_for_task_result(self):
        """The poll loop correctly processes a TASK_RESULT message via the bridge."""
        received: list[TaskResult] = []
        collector = SwarmResultCollector(result_callback=received.append)

        payload = _task_result_payload(worker_id="worker_poll_test")
        msg = _bus_message(payload, msg_id="poll-msg-001")

        # After first poll, make receive return nothing (stop spam)
        call_count = {"n": 0}

        def mock_receive(target):
            call_count["n"] += 1
            if call_count["n"] == 1:
                return [msg]
            return []

        mock_bridge = MagicMock()
        mock_bridge.agent_receive = mock_receive
        mock_bridge.agent_ack = MagicMock()

        collector._bridge = (mock_receive, mock_bridge.agent_ack)
        collector.start()
        # Allow poll loop to run at least one iteration
        time.sleep(0.2)
        collector.stop()

        # The result should have been dispatched to our callback
        assert len(received) >= 1
        assert received[0].worker_id == "worker_poll_test"


class TestBridgeDegradationLogging:
    """Tests for bridge-unavailable logging behavior."""

    def test_bridge_unavailable_logs_only_once_until_recovered(
        self,
        caplog: pytest.LogCaptureFixture,
        monkeypatch: pytest.MonkeyPatch,
    ):
        collector = SwarmResultCollector(result_callback=lambda result: None)

        def _missing_bridge(path: str):
            raise ImportError(path)

        monkeypatch.setattr("importlib.import_module", _missing_bridge)

        with caplog.at_level(logging.INFO):
            assert collector._get_bridge() is None
            assert collector._get_bridge() is None

        records = [
            record
            for record in caplog.records
            if "Message-bus bridge unavailable" in record.getMessage()
        ]
        assert len(records) == 1

    def test_bridge_recovery_resets_degradation_flag(self, monkeypatch: pytest.MonkeyPatch):
        collector = SwarmResultCollector(result_callback=lambda result: None)
        collector._bridge_unavailable_logged = True

        bridge_module = MagicMock()
        bridge_module.agent_receive = MagicMock(return_value=[])
        bridge_module.agent_ack = MagicMock()

        def _import_module(path: str):
            if path == "nucleus.Z_Microkernel.mesh.protocols.bos_agent_router_bridge":
                return bridge_module
            raise ImportError(path)

        monkeypatch.setattr("importlib.import_module", _import_module)

        bridge = collector._get_bridge()

        assert bridge == (bridge_module.agent_receive, bridge_module.agent_ack)
        assert collector._bridge_unavailable_logged is False
