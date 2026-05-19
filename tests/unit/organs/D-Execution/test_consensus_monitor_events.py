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
# domain: D-Execution
# layer: organ
# status: active
# ---
"""Tests for ConsensusMonitor EventBus telemetry events.

Verifies that all four ``_emit()`` call-sites in ConsensusMonitor fire the
correct event types with the expected payloads, and that ``_emit()`` silently
swallows failures so telemetry never disrupts consensus logic.
"""

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test_ConsensusMonitorEvents ≡ Test
# 内涵 ≝ {Test, EventBus, Telemetry, Emission}
# 外延 ≝ {t | t ∈ TestSuite ∧ validates(t, ConsensusMonitor._emit)}
# 功能 ⊢ {Test_WorkerComplete, Test_WorkerFailed, Test_EarlyStop, Test_GroupComplete, Test_Degradation}
# =============================================================================

import sys
import types
import unittest
from dataclasses import dataclass
from unittest.mock import MagicMock, patch

# ---------------------------------------------------------------------------
# Minimal TaskResult stub — mirrors nucleus.Z_Spore.interfaces.swarm.TaskResult
# ---------------------------------------------------------------------------


@dataclass
class _TR:
    """Lightweight TaskResult stub for isolation from nucleus imports."""

    task_id: str
    worker_id: str
    success: bool
    output: str = ""
    error: str = ""
    eu_consumed: float = 0.0
    duration_s: float = 0.0
    quality_score: float = 0.0


def _ok(worker_id: str, output: str = "done") -> _TR:
    return _TR(task_id=f"T-{worker_id[:6]}", worker_id=worker_id, success=True, output=output)


def _fail(worker_id: str, error: str = "timeout") -> _TR:
    return _TR(task_id=f"T-{worker_id[:6]}", worker_id=worker_id, success=False, error=error)


# ---------------------------------------------------------------------------
# Module-level patch targets
# ---------------------------------------------------------------------------

_BUS_PATCH = "organs.D_Execution.organs.engine.consensus_monitor.ResultBus"
_EMIT_PATCH = "organs.D_Execution.organs.engine.consensus_monitor._emit"
_EB_MODULE = "organs.D_Execution.organs.engine.event_bus"


# ---------------------------------------------------------------------------
# Import helper (mirrors pattern in test_consensus_monitor.py)
# ---------------------------------------------------------------------------


def _import_cm():
    from organs.D_Execution.organs.engine.consensus_monitor import ConsensusMonitor

    return ConsensusMonitor


def _make_result_bus_mock() -> MagicMock:
    mb = MagicMock()
    mb.subscribe = MagicMock()
    mb.post_result = MagicMock()
    return mb


# ---------------------------------------------------------------------------
# Base test case — patches ResultBus so create_group() doesn't touch a real bus
# ---------------------------------------------------------------------------


class _CMEventBase(unittest.TestCase):
    """Common setup: ConsensusMonitor with mocked ResultBus and Hatcher."""

    def setUp(self) -> None:
        self._rb_mock = _make_result_bus_mock()
        self._rb_mock.get_instance.return_value = self._rb_mock
        self._rb_patcher = patch(_BUS_PATCH, self._rb_mock)
        self._rb_patcher.start()

        self.mock_hatcher = MagicMock()
        self.mock_hatcher.terminate = MagicMock()

        try:
            CM = _import_cm()
        except ImportError as exc:
            self.skipTest(f"ConsensusMonitor unavailable: {exc}")

        self.monitor = CM(hatcher=self.mock_hatcher)

    def tearDown(self) -> None:
        self._rb_patcher.stop()

    # ── helpers ──────────────────────────────────────────────────────────────

    def _make_group(
        self,
        group_id: str = "g1",
        workers: list[str] | None = None,
        threshold: float = 0.5,
    ):
        wids = workers or ["w1", "w2", "w3"]
        self.monitor.create_group(group_id, wids, threshold=threshold)
        return wids


# =============================================================================
# 1. consensus.worker_complete
# =============================================================================


class TestWorkerCompleteEvent(_CMEventBase):
    """``consensus.worker_complete`` fires when a worker submits a successful result."""

    def test_event_fires_on_successful_result(self) -> None:
        """Patching _emit: asserts it is called with worker_complete event type."""
        self._make_group("g1", ["w1", "w2", "w3"])

        with patch(_EMIT_PATCH) as mock_emit:
            self.monitor.on_result(_ok("w1", output="answer"))

        # Filter for worker_complete calls
        wc_calls = [c for c in mock_emit.call_args_list if c.args[0] == "consensus.worker_complete"]
        self.assertEqual(len(wc_calls), 1, "Expected exactly one worker_complete emission")
        payload = wc_calls[0].args[1]
        self.assertEqual(payload["group_id"], "g1")
        self.assertEqual(payload["worker_id"], "w1")
        self.assertIn("result_summary", payload)

    def test_event_payload_truncates_long_output(self) -> None:
        """result_summary is capped at 256 chars."""
        self._make_group("g1", ["w1", "w2", "w3"])
        long_output = "x" * 1000

        with patch(_EMIT_PATCH) as mock_emit:
            self.monitor.on_result(_ok("w1", output=long_output))

        wc_calls = [c for c in mock_emit.call_args_list if c.args[0] == "consensus.worker_complete"]
        self.assertEqual(len(wc_calls), 1)
        self.assertLessEqual(len(wc_calls[0].args[1]["result_summary"]), 256)

    def test_no_worker_complete_for_failed_result(self) -> None:
        """Failed results do NOT emit worker_complete."""
        self._make_group("g1", ["w1", "w2", "w3"])

        with patch(_EMIT_PATCH) as mock_emit:
            self.monitor.on_result(_fail("w1"))

        wc_calls = [c for c in mock_emit.call_args_list if c.args[0] == "consensus.worker_complete"]
        self.assertEqual(len(wc_calls), 0, "worker_complete must not fire for failure")


# =============================================================================
# 2. consensus.worker_failed
# =============================================================================


class TestWorkerFailedEvent(_CMEventBase):
    """``consensus.worker_failed`` fires when a worker submits a failed result."""

    def test_event_fires_on_failed_result(self) -> None:
        self._make_group("g1", ["w1", "w2", "w3"])

        with patch(_EMIT_PATCH) as mock_emit:
            self.monitor.on_result(_fail("w1", error="OOM"))

        wf_calls = [c for c in mock_emit.call_args_list if c.args[0] == "consensus.worker_failed"]
        self.assertEqual(len(wf_calls), 1)
        payload = wf_calls[0].args[1]
        self.assertEqual(payload["group_id"], "g1")
        self.assertEqual(payload["worker_id"], "w1")
        self.assertIn("error", payload)
        self.assertIn("OOM", payload["error"])

    def test_no_worker_failed_for_success(self) -> None:
        """Successful results do NOT emit worker_failed."""
        self._make_group("g1", ["w1", "w2", "w3"])

        with patch(_EMIT_PATCH) as mock_emit:
            self.monitor.on_result(_ok("w1"))

        wf_calls = [c for c in mock_emit.call_args_list if c.args[0] == "consensus.worker_failed"]
        self.assertEqual(len(wf_calls), 0, "worker_failed must not fire on success")

    def test_event_payload_has_required_keys(self) -> None:
        self._make_group("g1", ["w1", "w2", "w3"])

        with patch(_EMIT_PATCH) as mock_emit:
            self.monitor.on_result(_fail("w1", error="timeout"))

        wf_calls = [c for c in mock_emit.call_args_list if c.args[0] == "consensus.worker_failed"]
        payload = wf_calls[0].args[1]
        for key in ("group_id", "worker_id", "error"):
            self.assertIn(key, payload, f"Missing key '{key}' in worker_failed payload")


# =============================================================================
# 3. consensus.early_stop
# =============================================================================


class TestEarlyStopEvent(_CMEventBase):
    """``consensus.early_stop`` fires when consensus threshold is crossed early."""

    def test_event_fires_when_threshold_reached(self) -> None:
        """3 workers, threshold=0.5 → consensus on 2nd success."""
        self._make_group("g1", ["w1", "w2", "w3"], threshold=0.5)

        with patch(_EMIT_PATCH) as mock_emit:
            self.monitor.on_result(_ok("w1"))
            # Second success crosses the 50% threshold → early-stop fires
            result = self.monitor.on_result(_ok("w2"))

        self.assertTrue(result, "on_result should return True when consensus reached")
        es_calls = [c for c in mock_emit.call_args_list if c.args[0] == "consensus.early_stop"]
        self.assertEqual(len(es_calls), 1, "Expected exactly one early_stop emission")
        payload = es_calls[0].args[1]
        self.assertEqual(payload["group_id"], "g1")
        self.assertIn("threshold", payload)
        self.assertIn("winner_count", payload)
        self.assertIn("cancelled_workers", payload)

    def test_event_not_emitted_before_threshold(self) -> None:
        """With 3 workers and threshold=0.5, first result alone must not trigger early_stop."""
        self._make_group("g1", ["w1", "w2", "w3"], threshold=0.5)

        with patch(_EMIT_PATCH) as mock_emit:
            self.monitor.on_result(_ok("w1"))

        es_calls = [c for c in mock_emit.call_args_list if c.args[0] == "consensus.early_stop"]
        self.assertEqual(len(es_calls), 0, "early_stop must not fire before threshold")

    def test_early_stop_not_emitted_twice_for_same_group(self) -> None:
        """Once consensus is reached, additional results must not re-fire early_stop."""
        self._make_group("g1", ["w1", "w2", "w3"], threshold=0.5)

        with patch(_EMIT_PATCH) as mock_emit:
            self.monitor.on_result(_ok("w1"))
            self.monitor.on_result(_ok("w2"))  # consensus reached here
            self.monitor.on_result(_ok("w3"))  # already done — no double-fire

        es_calls = [c for c in mock_emit.call_args_list if c.args[0] == "consensus.early_stop"]
        self.assertEqual(len(es_calls), 1, "early_stop must fire exactly once per group")


# =============================================================================
# 4. consensus.group_complete
# =============================================================================


class TestGroupCompleteEvent(_CMEventBase):
    """``consensus.group_complete`` fires when every worker has reported."""

    def test_event_fires_when_all_workers_done(self) -> None:
        self._make_group("g1", ["w1", "w2", "w3"])

        with patch(_EMIT_PATCH) as mock_emit:
            self.monitor.on_result(_ok("w1"))
            self.monitor.on_result(_ok("w2"))
            self.monitor.on_result(_ok("w3"))

        gc_calls = [c for c in mock_emit.call_args_list if c.args[0] == "consensus.group_complete"]
        self.assertEqual(len(gc_calls), 1, "Expected exactly one group_complete emission")
        payload = gc_calls[0].args[1]
        self.assertEqual(payload["group_id"], "g1")
        self.assertEqual(payload["total_workers"], 3)
        self.assertIn("success_count", payload)
        self.assertIn("failure_count", payload)

    def test_event_not_emitted_for_partial_completion(self) -> None:
        """group_complete must not fire until ALL workers report."""
        self._make_group("g1", ["w1", "w2", "w3"])

        with patch(_EMIT_PATCH) as mock_emit:
            self.monitor.on_result(_ok("w1"))
            self.monitor.on_result(_ok("w2"))  # 2 of 3 — not complete yet

        gc_calls = [c for c in mock_emit.call_args_list if c.args[0] == "consensus.group_complete"]
        self.assertEqual(len(gc_calls), 0, "group_complete must not fire before all workers done")

    def test_event_counts_success_and_failure_correctly(self) -> None:
        """success_count and failure_count reflect actual results."""
        self._make_group("g1", ["w1", "w2", "w3", "w4"])

        with patch(_EMIT_PATCH) as mock_emit:
            self.monitor.on_result(_ok("w1"))
            self.monitor.on_result(_ok("w2"))
            self.monitor.on_result(_fail("w3"))
            self.monitor.on_result(_fail("w4"))

        gc_calls = [c for c in mock_emit.call_args_list if c.args[0] == "consensus.group_complete"]
        self.assertEqual(len(gc_calls), 1)
        payload = gc_calls[0].args[1]
        self.assertEqual(payload["success_count"], 2)
        self.assertEqual(payload["failure_count"], 2)
        self.assertEqual(payload["total_workers"], 4)


# =============================================================================
# 5. EventBus.get_instance() wiring (end-to-end through _emit)
# =============================================================================


class TestEmitEventBusWiring(unittest.TestCase):
    """Verify _emit() calls EventBus.get_instance().publish() with a make_event result."""

    def _build_fake_event_bus_module(self):
        """Return a fake module with EventBus and make_event."""
        fake_event = MagicMock(name="BOSEvent")
        mock_make_event = MagicMock(return_value=fake_event)
        mock_bus_instance = MagicMock()
        mock_bus_cls = MagicMock()
        mock_bus_cls.get_instance.return_value = mock_bus_instance

        fake_mod = types.ModuleType(_EB_MODULE)
        fake_mod.EventBus = mock_bus_cls
        fake_mod.make_event = mock_make_event
        return fake_mod, mock_bus_cls, mock_bus_instance, mock_make_event, fake_event

    def test_emit_calls_get_instance_and_publish(self) -> None:
        """_emit injects event via EventBus.get_instance().publish(make_event(...))."""
        try:
            from organs.D_Execution.organs.engine.consensus_monitor import _emit
        except ImportError as exc:
            self.skipTest(f"consensus_monitor unavailable: {exc}")

        fake_mod, mock_bus_cls, mock_bus_inst, mock_make_event, fake_event = (
            self._build_fake_event_bus_module()
        )

        with patch.dict(sys.modules, {_EB_MODULE: fake_mod}):
            # Force Python to re-execute the import inside _emit by removing
            # any cached reference — the function does a fresh `from … import` each call.
            sys.modules.pop(_EB_MODULE, None)
            sys.modules[_EB_MODULE] = fake_mod
            _emit(
                "consensus.worker_complete",
                {"group_id": "g1", "worker_id": "w1", "result_summary": "ok"},
            )

        mock_bus_cls.get_instance.assert_called_once()
        mock_make_event.assert_called_once_with(
            "consensus.worker_complete",
            "consensus_monitor",
            {"group_id": "g1", "worker_id": "w1", "result_summary": "ok"},
        )
        mock_bus_inst.publish.assert_called_once_with(fake_event)

    def test_emit_passes_correct_source_tag(self) -> None:
        """make_event receives 'consensus_monitor' as the source argument."""
        try:
            from organs.D_Execution.organs.engine.consensus_monitor import _emit
        except ImportError as exc:
            self.skipTest(f"consensus_monitor unavailable: {exc}")

        fake_mod, _, _, mock_make_event, _ = self._build_fake_event_bus_module()

        with patch.dict(sys.modules, {_EB_MODULE: fake_mod}):
            sys.modules[_EB_MODULE] = fake_mod
            _emit(
                "consensus.early_stop",
                {"group_id": "g2", "threshold": 0.5, "winner_count": 2, "cancelled_workers": 1},
            )

        _, source, _ = mock_make_event.call_args.args
        self.assertEqual(source, "consensus_monitor")


# =============================================================================
# 6. Graceful degradation — _emit swallows errors silently
# =============================================================================


class TestEmitGracefulDegradation(unittest.TestCase):
    """_emit() must never raise — failures are silently swallowed."""

    def test_swallows_import_error(self) -> None:
        """If EventBus module is unavailable, _emit does not raise ImportError."""
        try:
            from organs.D_Execution.organs.engine.consensus_monitor import _emit
        except ImportError as exc:
            self.skipTest(f"consensus_monitor unavailable: {exc}")

        # Remove the event_bus module so the lazy import inside _emit fails
        saved = sys.modules.pop(_EB_MODULE, None)
        try:
            # Make the module genuinely un-importable
            sys.modules[_EB_MODULE] = None  # type: ignore[assignment]
            # This must not raise anything
            _emit(
                "consensus.worker_complete",
                {"group_id": "g1", "worker_id": "w1", "result_summary": ""},
            )
        finally:
            if saved is None:
                sys.modules.pop(_EB_MODULE, None)
            else:
                sys.modules[_EB_MODULE] = saved

    def test_swallows_publish_exception(self) -> None:
        """If bus.publish() raises, _emit silently absorbs it."""
        try:
            from organs.D_Execution.organs.engine.consensus_monitor import _emit
        except ImportError as exc:
            self.skipTest(f"consensus_monitor unavailable: {exc}")

        mock_bus_inst = MagicMock()
        mock_bus_inst.publish.side_effect = RuntimeError("bus dead")
        mock_bus_cls = MagicMock()
        mock_bus_cls.get_instance.return_value = mock_bus_inst

        fake_mod = types.ModuleType(_EB_MODULE)
        fake_mod.EventBus = mock_bus_cls
        fake_mod.make_event = MagicMock(return_value=MagicMock())

        with patch.dict(sys.modules, {_EB_MODULE: fake_mod}):
            sys.modules[_EB_MODULE] = fake_mod
            # Must not raise RuntimeError
            _emit(
                "consensus.group_complete",
                {
                    "group_id": "g1",
                    "total_workers": 2,
                    "success_count": 2,
                    "failure_count": 0,
                    "consensus_reached": True,
                    "threshold": 0.5,
                },
            )

    def test_swallows_get_instance_exception(self) -> None:
        """If EventBus.get_instance() itself raises, _emit absorbs it."""
        try:
            from organs.D_Execution.organs.engine.consensus_monitor import _emit
        except ImportError as exc:
            self.skipTest(f"consensus_monitor unavailable: {exc}")

        mock_bus_cls = MagicMock()
        mock_bus_cls.get_instance.side_effect = OSError("singleton failed")

        fake_mod = types.ModuleType(_EB_MODULE)
        fake_mod.EventBus = mock_bus_cls
        fake_mod.make_event = MagicMock()

        with patch.dict(sys.modules, {_EB_MODULE: fake_mod}):
            sys.modules[_EB_MODULE] = fake_mod
            _emit(
                "consensus.early_stop",
                {"group_id": "g1", "threshold": 0.5, "winner_count": 1, "cancelled_workers": 0},
            )


# =============================================================================
# 7. All four event types in a single end-to-end scenario
# =============================================================================


class TestAllFourEventsIntegration(_CMEventBase):
    """Smoke test: a 4-worker run with threshold=0.5 emits all four event types."""

    def test_all_event_types_emitted(self) -> None:
        """Drive a complete group through consensus and verify all four events fire."""
        # 4 workers, threshold 0.5 → consensus after 2nd matching result
        self._make_group("smoke", ["w1", "w2", "w3", "w4"], threshold=0.5)

        emitted: list[str] = []

        def _capture(event_type: str, payload: dict) -> None:
            emitted.append(event_type)

        with patch(_EMIT_PATCH, side_effect=_capture):
            self.monitor.on_result(_ok("w1"))  # → worker_complete
            self.monitor.on_result(_fail("w2"))  # → worker_failed
            # w1 + w2 = 2 results but no consensus (0.5 threshold = 2 successes needed)
            self.monitor.on_result(_ok("w3"))  # → worker_complete + early_stop (2 successes of 4)
            # w4 reports after consensus — group_complete fires when all 4 done
            # but w4 may have been "cancelled" by hatcher; on_result still processes it
            self.monitor.on_result(_ok("w4"))  # → worker_complete + group_complete

        self.assertIn("consensus.worker_complete", emitted)
        self.assertIn("consensus.worker_failed", emitted)
        self.assertIn("consensus.early_stop", emitted)
        self.assertIn("consensus.group_complete", emitted)


if __name__ == "__main__":
    unittest.main()
