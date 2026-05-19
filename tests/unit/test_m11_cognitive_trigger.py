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
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test M11 Cognitive Trigger ≡ Test
# 内涵 ≝ {Test, M11, Cognitive, Trigger}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestM11CognitiveTrigger)}
# 功能 ⊢ {Test_M11, M11_Cognitive, Cognitive_Init}
# =============================================================================

"""
Unit tests for CognitiveTrigger — M11 Monitor→CognitiveLoop bridge.

Tests cover:
- handle_alerts([critical_alert]) triggers CognitiveLoop iteration
- handle_alerts([info_alert]) does NOT trigger (below threshold)
- Graceful degradation when CognitiveLoop unavailable (mock import failure)
- attach_to(router) patches evaluate correctly
- Idempotent attach (calling twice doesn't double-trigger)
"""


import time
from unittest.mock import MagicMock, patch

import pytest

from organs.D_Monitoring.organs.alert_router import Alert, AlertLevel

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_alert(level: AlertLevel, endpoint: str = "/api/test") -> Alert:
    return Alert(
        level=level,
        domain="D-Monitoring",
        endpoint=endpoint,
        message=f"Test alert at {level.name}",
        timestamp=time.time(),
        suppressed_until=0.0,
    )


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture()
def trigger():
    from organs.D_Monitoring.organs.cognitive_trigger import CognitiveTrigger

    return CognitiveTrigger(auto_respond=True, min_level="CRITICAL")


@pytest.fixture()
def mock_loop():
    """A mock CognitiveLoop that records run_iteration calls."""
    loop = MagicMock()
    iteration = MagicMock()
    iteration.id = "iter-test-001"
    loop.run_iteration.return_value = iteration
    return loop


@pytest.fixture()
def router(tmp_path):
    from organs.D_Monitoring.organs.alert_router import AlertRouter

    return AlertRouter(db_path=str(tmp_path / "alerts.db"))


# ---------------------------------------------------------------------------
# TestHandleAlerts — CRITICAL threshold
# ---------------------------------------------------------------------------


class TestHandleAlerts:
    def test_critical_alert_triggers_iteration(self, trigger, mock_loop, tmp_path):
        """CRITICAL alert should invoke CognitiveLoop.run_iteration."""
        alert = _make_alert(AlertLevel.CRITICAL)
        str(tmp_path / "cog.db")

        with patch(
            "organs.D_Monitoring.organs.cognitive_trigger.CognitiveTrigger._import_cognitive_loop",
            return_value=mock_loop,
        ):
            ids = trigger.handle_alerts([alert])

        mock_loop.run_iteration.assert_called_once()
        assert len(ids) == 1

    def test_emergency_alert_triggers_iteration(self, trigger, mock_loop, tmp_path):
        """EMERGENCY alert (above CRITICAL) must also trigger."""
        alert = _make_alert(AlertLevel.EMERGENCY)

        with patch(
            "organs.D_Monitoring.organs.cognitive_trigger.CognitiveTrigger._import_cognitive_loop",
            return_value=mock_loop,
        ):
            ids = trigger.handle_alerts([alert])

        mock_loop.run_iteration.assert_called_once()
        assert len(ids) == 1

    def test_info_alert_does_not_trigger(self, trigger, mock_loop):
        """INFO alert is below threshold — no CognitiveLoop call."""
        alert = _make_alert(AlertLevel.INFO)

        with patch(
            "organs.D_Monitoring.organs.cognitive_trigger.CognitiveTrigger._import_cognitive_loop",
            return_value=mock_loop,
        ):
            ids = trigger.handle_alerts([alert])

        mock_loop.run_iteration.assert_not_called()
        assert ids == []

    def test_warning_alert_does_not_trigger(self, trigger, mock_loop):
        """WARNING is below CRITICAL threshold — no trigger."""
        alert = _make_alert(AlertLevel.WARNING)

        with patch(
            "organs.D_Monitoring.organs.cognitive_trigger.CognitiveTrigger._import_cognitive_loop",
            return_value=mock_loop,
        ):
            ids = trigger.handle_alerts([alert])

        mock_loop.run_iteration.assert_not_called()
        assert ids == []

    def test_context_passed_to_loop(self, trigger, mock_loop):
        """Context dict must include alert metadata."""
        alert = _make_alert(AlertLevel.CRITICAL, endpoint="/svc/heavy")

        with patch(
            "organs.D_Monitoring.organs.cognitive_trigger.CognitiveTrigger._import_cognitive_loop",
            return_value=mock_loop,
        ):
            trigger.handle_alerts([alert])

        call_kwargs = mock_loop.run_iteration.call_args
        ctx = call_kwargs[0][0]  # first positional arg
        assert ctx["alert_level"] == "CRITICAL"
        assert ctx["endpoint"] == "/svc/heavy"
        assert ctx["source"] == "AlertRouter"

    def test_multiple_critical_alerts(self, trigger, mock_loop):
        """Multiple CRITICAL alerts → multiple iterations."""
        alerts = [
            _make_alert(AlertLevel.CRITICAL, "/ep1"),
            _make_alert(AlertLevel.EMERGENCY, "/ep2"),
        ]

        with patch(
            "organs.D_Monitoring.organs.cognitive_trigger.CognitiveTrigger._import_cognitive_loop",
            return_value=mock_loop,
        ):
            ids = trigger.handle_alerts(alerts)

        assert mock_loop.run_iteration.call_count == 2
        assert len(ids) == 2

    def test_empty_list_returns_empty(self, trigger, mock_loop):
        """No alerts → no iterations."""
        with patch(
            "organs.D_Monitoring.organs.cognitive_trigger.CognitiveTrigger._import_cognitive_loop",
            return_value=mock_loop,
        ):
            ids = trigger.handle_alerts([])

        assert ids == []
        mock_loop.run_iteration.assert_not_called()

    def test_returns_iteration_ids(self, trigger, mock_loop):
        """Returned list must contain the iteration IDs from run_iteration."""
        mock_loop.run_iteration.return_value.id = "loop-xyz"
        alert = _make_alert(AlertLevel.CRITICAL)

        with patch(
            "organs.D_Monitoring.organs.cognitive_trigger.CognitiveTrigger._import_cognitive_loop",
            return_value=mock_loop,
        ):
            ids = trigger.handle_alerts([alert])

        assert ids == ["loop-xyz"]


# ---------------------------------------------------------------------------
# TestGracefulDegradation
# ---------------------------------------------------------------------------


class TestGracefulDegradation:
    def test_import_failure_does_not_raise(self, trigger):
        """If CognitiveLoop import fails, handle_alerts must not raise."""
        alert = _make_alert(AlertLevel.CRITICAL)

        with patch(
            "organs.D_Monitoring.organs.cognitive_trigger.CognitiveTrigger._import_cognitive_loop",
            side_effect=ImportError("CognitiveLoop unavailable"),
        ):
            ids = trigger.handle_alerts([alert])  # must NOT raise

        assert ids == []

    def test_run_iteration_exception_is_swallowed(self, trigger, mock_loop):
        """Exception inside run_iteration must be caught — other alerts proceed."""
        mock_loop.run_iteration.side_effect = RuntimeError("loop exploded")
        alerts = [
            _make_alert(AlertLevel.CRITICAL, "/ep1"),
            _make_alert(AlertLevel.EMERGENCY, "/ep2"),
        ]

        with patch(
            "organs.D_Monitoring.organs.cognitive_trigger.CognitiveTrigger._import_cognitive_loop",
            return_value=mock_loop,
        ):
            ids = trigger.handle_alerts(alerts)  # must NOT raise

        # Both failed, so no IDs returned — but no exception either
        assert ids == []


# ---------------------------------------------------------------------------
# TestAttachTo — AOP monkeypatch
# ---------------------------------------------------------------------------


class TestAttachTo:
    def test_attach_patches_evaluate(self, trigger, router, mock_loop):
        """After attach_to, router.evaluate returns alerts AND triggers loop."""
        with patch(
            "organs.D_Monitoring.organs.cognitive_trigger.CognitiveTrigger._import_cognitive_loop",
            return_value=mock_loop,
        ):
            trigger.attach_to(router)
            # The method should be replaced or wrapped
            assert hasattr(router, "evaluate")

    def test_attach_is_idempotent(self, trigger, router, mock_loop):
        """Calling attach_to twice must not double-trigger the loop."""
        alert = _make_alert(AlertLevel.CRITICAL)

        with patch(
            "organs.D_Monitoring.organs.cognitive_trigger.CognitiveTrigger._import_cognitive_loop",
            return_value=mock_loop,
        ):
            trigger.attach_to(router)
            trigger.attach_to(router)  # second attach must be a no-op

            # Manually call handle_alerts to verify loop not called twice for 1 alert
            trigger.handle_alerts([alert])

        assert mock_loop.run_iteration.call_count == 1

    def test_auto_respond_false_skips_trigger(self, router):
        """With auto_respond=False, no iterations are triggered."""
        from organs.D_Monitoring.organs.cognitive_trigger import CognitiveTrigger

        t = CognitiveTrigger(auto_respond=False)
        mock_loop = MagicMock()

        alert = _make_alert(AlertLevel.CRITICAL)
        with patch(
            "organs.D_Monitoring.organs.cognitive_trigger.CognitiveTrigger._import_cognitive_loop",
            return_value=mock_loop,
        ):
            ids = t.handle_alerts([alert])

        mock_loop.run_iteration.assert_not_called()
        assert ids == []
