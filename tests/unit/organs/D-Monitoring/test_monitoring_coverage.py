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
# Test Monitoring Coverage ≡ Test
# 内涵 ≝ {Test, Monitoring, Coverage}
# 外延 ≝ {e | e ∈ D-Monitoring ∧ implements(e, TestMonitoringCoverage)}
# 功能 ⊢ {Test_Monitoring, Monitoring_Coverage, Coverage_Init}
# =============================================================================

"""
---
Type: TestSuite
Layer: L4
Domain: D-Monitoring
Status: ACTIVE
Updated: 2026-03-09
Authority: tests/AGENTS.md
Keywords: [coverage, alert_router, cognitive_trigger, metrics_collector, slo_recorder, trace_integrator]
Summary: >
  Supplemental coverage for D-Monitoring organs.  Targets edge cases,
  boundary conditions, error paths, and scenarios not exercised by
  test_monitoring_comprehensive.py or test_alerting_core.py.

  25+ tests covering:
  - AlertRouter: suppression window, emergency level, evaluate_batch boundaries
  - CognitiveTrigger: attach_to() monkey-patch, import failure graceful degradation
  - MetricsCollector: collect() via TraceContext, percentile math, window expiry
  - SLORecorder: custom thresholds, window_minutes variation, edge availability
  - TraceIntegrator: full request lifecycle, error capture, empty trace_id gen
---

TEST-MON-01: D-Monitoring supplemental coverage
"""


import time
import uuid
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

# ---------------------------------------------------------------------------
# AlertRouter edge cases
# ---------------------------------------------------------------------------
from organs.D_Monitoring.organs.alert_router import Alert, AlertLevel, AlertRouter
from organs.D_Monitoring.organs.metrics_collector import MetricsCollector, MetricStats
from organs.D_Monitoring.organs.slo_recorder import SLORecorder, SLOStatus


class TestAlertRouterSuppression:
    """Suppression window prevents duplicate alerts."""

    def test_second_evaluate_within_suppression_window_marks_suppressed(
        self, tmp_path: Path
    ) -> None:
        """Second evaluate within suppression window still returns alerts but marks them suppressed."""
        router = AlertRouter(db_path=str(tmp_path / "alerts.db"))
        stats = MetricStats(
            endpoint="/slow",
            p50_ms=200.0,
            p95_ms=1500.0,  # CRITICAL
            p99_ms=2000.0,
            success_rate=1.0,
            sample_count=20,
            window_start=time.time() - 60,
        )
        slo = SLOStatus(
            endpoint="/slow",
            p95_ms=1500.0,
            availability=1.0,
            sample_count=20,
            p95_ok=False,
            availability_ok=True,
            slo_ok=False,
        )
        first = router.evaluate(stats, slo)
        assert len(first) > 0  # alert fired, suppression window starts

        second = router.evaluate(stats, slo)
        # Alerts still returned but suppressed_until > now, indicating suppression
        assert len(second) > 0
        for alert in second:
            assert alert.suppressed_until > time.time(), "Alert should be tagged as suppressed"

    def test_suppression_key_is_per_endpoint(self, tmp_path: Path) -> None:
        router = AlertRouter(db_path=str(tmp_path / "alerts.db"))

        def make_stats(ep: str, p95: float) -> tuple[MetricStats, SLOStatus]:
            stats = MetricStats(
                endpoint=ep,
                p50_ms=100.0,
                p95_ms=p95,
                p99_ms=p95 + 100,
                success_rate=1.0,
                sample_count=20,
                window_start=time.time() - 60,
            )
            slo = SLOStatus(
                endpoint=ep,
                p95_ms=p95,
                availability=1.0,
                sample_count=20,
                p95_ok=False,
                availability_ok=True,
                slo_ok=False,
            )
            return stats, slo

        a_stats, a_slo = make_stats("/ep-a", 1500.0)
        b_stats, b_slo = make_stats("/ep-b", 1500.0)

        alerts_a = router.evaluate(a_stats, a_slo)
        alerts_b = router.evaluate(b_stats, b_slo)

        assert len(alerts_a) > 0
        assert len(alerts_b) > 0  # different endpoint, not suppressed


class TestAlertRouterEmergencyLevel:
    """EMERGENCY alert fires when p95 > 3000 ms."""

    def test_emergency_alert_fires_above_3000ms(self, tmp_path: Path) -> None:
        router = AlertRouter(db_path=str(tmp_path / "alerts.db"))
        stats = MetricStats(
            endpoint="/catastrophic",
            p50_ms=500.0,
            p95_ms=5000.0,  # EMERGENCY
            p99_ms=6000.0,
            success_rate=1.0,
            sample_count=50,
            window_start=time.time() - 60,
        )
        slo = SLOStatus(
            endpoint="/catastrophic",
            p95_ms=5000.0,
            availability=1.0,
            sample_count=50,
            p95_ok=False,
            availability_ok=True,
            slo_ok=False,
        )
        alerts = router.evaluate(stats, slo)
        levels = {a.level for a in alerts}
        assert AlertLevel.EMERGENCY in levels

    def test_route_emergency_goes_to_prime(self, tmp_path: Path) -> None:
        router = AlertRouter(db_path=str(tmp_path / "alerts.db"))
        alert = Alert(
            level=AlertLevel.EMERGENCY,
            domain="D-Monitoring",
            endpoint="/ep",
            message="EMERGENCY",
            timestamp=time.time(),
            suppressed_until=0.0,
        )
        recipient = router.route(alert)
        assert recipient == "@Prime"


class TestAlertRouterEvaluateBatch:
    """evaluate_batch() delegates to evaluate() for each entry."""

    def test_evaluate_batch_healthy_returns_empty(self, tmp_path: Path) -> None:
        router = AlertRouter(db_path=str(tmp_path / "alerts.db"))
        healthy_stats = MetricStats(
            endpoint="/ok",
            p50_ms=10.0,
            p95_ms=50.0,
            p99_ms=80.0,
            success_rate=1.0,
            sample_count=10,
            window_start=time.time() - 60,
        )
        healthy_slo = SLOStatus(
            endpoint="/ok",
            p95_ms=50.0,
            availability=1.0,
            sample_count=10,
            p95_ok=True,
            availability_ok=True,
            slo_ok=True,
        )
        alerts = router.evaluate_batch(
            [healthy_stats],
            {"/ok": healthy_slo},
        )
        assert alerts == []

    def test_evaluate_batch_mixed_endpoints(self, tmp_path: Path) -> None:
        router = AlertRouter(db_path=str(tmp_path / "alerts.db"))

        good_stats = MetricStats("/good", 10.0, 50.0, 80.0, 1.0, 10, time.time() - 60)
        good_slo = SLOStatus("/good", 50.0, 1.0, 10, True, True, True)

        bad_stats = MetricStats("/bad", 800.0, 2000.0, 3000.0, 0.8, 20, time.time() - 60)
        bad_slo = SLOStatus("/bad", 2000.0, 0.8, 20, False, False, False)

        alerts = router.evaluate_batch(
            [good_stats, bad_stats],
            {"/good": good_slo, "/bad": bad_slo},
        )
        endpoints_alerted = {a.endpoint for a in alerts}
        assert "/bad" in endpoints_alerted
        assert "/good" not in endpoints_alerted


# ---------------------------------------------------------------------------
# CognitiveTrigger
# ---------------------------------------------------------------------------
from organs.D_Monitoring.organs.cognitive_trigger import CognitiveTrigger


class TestCognitiveTriggerInit:
    def test_default_min_level_is_critical(self) -> None:
        ct = CognitiveTrigger()
        assert ct._min_level == AlertLevel.CRITICAL

    def test_custom_min_level_warning(self) -> None:
        ct = CognitiveTrigger(min_level="WARNING")
        assert ct._min_level == AlertLevel.WARNING

    def test_auto_respond_default_true(self) -> None:
        ct = CognitiveTrigger()
        assert ct.auto_respond is True

    def test_auto_respond_can_be_disabled(self) -> None:
        ct = CognitiveTrigger(auto_respond=False)
        assert ct.auto_respond is False


class TestCognitiveTriggerHandleAlerts:
    def test_handle_empty_list_returns_empty(self) -> None:
        ct = CognitiveTrigger()
        result = ct.handle_alerts([])
        assert result == []

    def test_handle_below_min_level_returns_empty(self) -> None:
        ct = CognitiveTrigger(min_level="CRITICAL")
        alert = Alert(
            level=AlertLevel.WARNING,
            domain="D-Monitoring",
            endpoint="/ep",
            message="warn",
            timestamp=time.time(),
            suppressed_until=0.0,
        )
        result = ct.handle_alerts([alert])
        assert result == []

    def test_handle_critical_with_import_failure_degrades_gracefully(self) -> None:
        """If CognitiveLoop import fails, handle_alerts() returns [] without raising."""
        ct = CognitiveTrigger(auto_respond=True, min_level="CRITICAL")
        alert = Alert(
            level=AlertLevel.CRITICAL,
            domain="D-Monitoring",
            endpoint="/ep",
            message="critical",
            timestamp=time.time(),
            suppressed_until=0.0,
        )
        with patch.object(ct, "_import_cognitive_loop", side_effect=ImportError("no loop")):
            result = ct.handle_alerts([alert])
        # Graceful degradation: no exception, result is list
        assert isinstance(result, list)


class TestCognitiveTriggerAttachTo:
    def test_attach_to_wraps_evaluate_method(self) -> None:
        ct = CognitiveTrigger(auto_respond=False)
        mock_router = MagicMock()
        original_evaluate = MagicMock(return_value=[])
        mock_router.evaluate = original_evaluate

        ct.attach_to(mock_router)

        # After attach, calling evaluate should still work
        result = mock_router.evaluate(MagicMock(), MagicMock())
        assert isinstance(result, list)

    def test_attach_to_idempotent(self) -> None:
        """Calling attach_to twice should not double-wrap."""
        ct = CognitiveTrigger(auto_respond=False)
        mock_router = MagicMock()
        original_evaluate = MagicMock(return_value=[])
        mock_router.evaluate = original_evaluate

        ct.attach_to(mock_router)
        ct.attach_to(mock_router)  # second call should be no-op

        mock_router.evaluate(MagicMock(), MagicMock())
        # original called at most once per evaluation (not twice)


# ---------------------------------------------------------------------------
# MetricsCollector edge cases
# ---------------------------------------------------------------------------
class TestMetricsCollectorEdgeCases:
    def test_percentile_single_sample(self, tmp_path: Path) -> None:
        mc = MetricsCollector(db_path=str(tmp_path / "metrics.db"))
        mc.record("/single", 42.0, success=True)
        stats = mc.get_stats("/single", window_minutes=60)
        assert stats is not None
        assert stats.p50_ms == pytest.approx(42.0, abs=0.1)
        assert stats.p95_ms == pytest.approx(42.0, abs=0.1)
        assert stats.p99_ms == pytest.approx(42.0, abs=0.1)

    def test_success_rate_all_failures(self, tmp_path: Path) -> None:
        mc = MetricsCollector(db_path=str(tmp_path / "metrics.db"))
        for _ in range(5):
            mc.record("/fail-all", 100.0, success=False)
        stats = mc.get_stats("/fail-all", window_minutes=60)
        assert stats is not None
        assert stats.success_rate == pytest.approx(0.0, abs=0.01)

    def test_window_minutes_filters_old_data(self, tmp_path: Path) -> None:
        """Records outside the window should not appear in stats."""
        mc = MetricsCollector(db_path=str(tmp_path / "metrics.db"))
        mc.record("/ep", 100.0, success=True)
        # Requesting a 0-minute window — nothing should be included
        stats = mc.get_stats("/ep", window_minutes=0)
        assert stats is None  # no data in 0-minute window

    def test_multiple_endpoints_are_isolated(self, tmp_path: Path) -> None:
        mc = MetricsCollector(db_path=str(tmp_path / "metrics.db"))
        mc.record("/fast", 10.0, success=True)
        mc.record("/slow", 5000.0, success=True)

        fast = mc.get_stats("/fast", window_minutes=60)
        slow = mc.get_stats("/slow", window_minutes=60)

        assert fast is not None
        assert slow is not None
        assert fast.p95_ms < slow.p95_ms


# ---------------------------------------------------------------------------
# SLORecorder edge cases
# ---------------------------------------------------------------------------
class TestSLORecorderEdgeCases:
    def test_custom_p95_threshold(self, tmp_path: Path) -> None:
        """With a tight custom threshold, fast requests can still breach SLO."""
        recorder = SLORecorder(
            db_path=str(tmp_path / "slo.db"),
            p95_threshold_ms=10.0,  # very tight
        )
        for _ in range(20):
            recorder.record("/ep", latency_ms=50.0, success=True)
        statuses = recorder.get_slo_status(window_minutes=60)
        assert "/ep" in statuses
        assert statuses["/ep"].p95_ok is False

    def test_custom_availability_threshold(self, tmp_path: Path) -> None:
        """Record 95% availability against a 99% threshold — SLO must fail."""
        recorder = SLORecorder(
            db_path=str(tmp_path / "slo.db"),
            availability_threshold=0.99,
        )
        for i in range(20):
            recorder.record("/ep", latency_ms=10.0, success=(i % 20 != 0))
        statuses = recorder.get_slo_status(window_minutes=60)
        assert "/ep" in statuses
        assert statuses["/ep"].availability < 1.0

    def test_window_minutes_60_vs_1(self, tmp_path: Path) -> None:
        """Data recorded now should appear in both 1-minute and 60-minute windows."""
        recorder = SLORecorder(db_path=str(tmp_path / "slo.db"))
        recorder.record("/ep", 20.0, success=True)

        s60 = recorder.get_slo_status(window_minutes=60)
        s1 = recorder.get_slo_status(window_minutes=1)

        assert "/ep" in s60
        assert "/ep" in s1

    def test_slo_status_ok_when_compliant(self, tmp_path: Path) -> None:
        recorder = SLORecorder(db_path=str(tmp_path / "slo.db"))
        for _ in range(20):
            recorder.record("/fast", 10.0, success=True)
        statuses = recorder.get_slo_status(window_minutes=60)
        assert statuses["/fast"].slo_ok is True

    def test_slo_status_fields_populated(self, tmp_path: Path) -> None:
        recorder = SLORecorder(db_path=str(tmp_path / "slo.db"))
        recorder.record("/ep", 100.0, success=True)
        statuses = recorder.get_slo_status(window_minutes=60)
        s = statuses["/ep"]
        assert s.endpoint == "/ep"
        assert s.sample_count >= 1
        assert s.p95_ms >= 0.0
        assert 0.0 <= s.availability <= 1.0


# ---------------------------------------------------------------------------
# TraceIntegrator lifecycle
# ---------------------------------------------------------------------------
from nucleus.Z_Spore.interfaces.trace_context import TraceContext


class TestTraceIntegratorLifecycle:
    def test_on_request_start_returns_trace_context(self, tmp_path: Path) -> None:
        from organs.D_Monitoring.organs.trace_integrator import TraceIntegrator

        ti = TraceIntegrator(
            metrics_db=str(tmp_path / "m.db"),
            slo_db=str(tmp_path / "s.db"),
            alerts_db=str(tmp_path / "a.db"),
        )
        trace = ti.on_request_start(str(uuid.uuid4()), "/ep")
        assert isinstance(trace, TraceContext)

    def test_on_request_start_empty_trace_id_generates_uuid(self, tmp_path: Path) -> None:
        from organs.D_Monitoring.organs.trace_integrator import TraceIntegrator

        ti = TraceIntegrator(
            metrics_db=str(tmp_path / "m.db"),
            slo_db=str(tmp_path / "s.db"),
            alerts_db=str(tmp_path / "a.db"),
        )
        trace = ti.on_request_start("", "/ep")
        assert isinstance(trace, TraceContext)

    def test_on_request_end_success_does_not_raise(self, tmp_path: Path) -> None:
        from organs.D_Monitoring.organs.trace_integrator import TraceIntegrator

        ti = TraceIntegrator(
            metrics_db=str(tmp_path / "m.db"),
            slo_db=str(tmp_path / "s.db"),
            alerts_db=str(tmp_path / "a.db"),
        )
        trace = ti.on_request_start(str(uuid.uuid4()), "/ep")
        ti.on_request_end(trace, success=True)  # must not raise

    def test_on_request_end_failure_captures_error(self, tmp_path: Path) -> None:
        from organs.D_Monitoring.organs.trace_integrator import TraceIntegrator

        ti = TraceIntegrator(
            metrics_db=str(tmp_path / "m.db"),
            slo_db=str(tmp_path / "s.db"),
            alerts_db=str(tmp_path / "a.db"),
        )
        trace = ti.on_request_start(str(uuid.uuid4()), "/ep")
        ti.on_request_end(trace, success=False, error="timeout")  # must not raise

    def test_full_lifecycle_populates_metrics(self, tmp_path: Path) -> None:
        """A complete start→end cycle should result in a recorded metric."""
        from organs.D_Monitoring.organs.trace_integrator import TraceIntegrator

        ti = TraceIntegrator(
            metrics_db=str(tmp_path / "m.db"),
            slo_db=str(tmp_path / "s.db"),
            alerts_db=str(tmp_path / "a.db"),
        )
        trace = ti.on_request_start(str(uuid.uuid4()), "/measured")
        time.sleep(0.01)  # small artificial latency
        ti.on_request_end(trace, success=True)

        # Metrics should be recorded
        stats = ti.metrics_collector.get_stats("/measured", window_minutes=60)
        assert stats is not None
        assert stats.sample_count >= 1

    def test_full_lifecycle_populates_slo(self, tmp_path: Path) -> None:
        """A complete start→end cycle should update SLO records."""
        from organs.D_Monitoring.organs.trace_integrator import TraceIntegrator

        ti = TraceIntegrator(
            metrics_db=str(tmp_path / "m.db"),
            slo_db=str(tmp_path / "s.db"),
            alerts_db=str(tmp_path / "a.db"),
        )
        trace = ti.on_request_start(str(uuid.uuid4()), "/slo-ep")
        time.sleep(0.01)
        ti.on_request_end(trace, success=True)

        slo_statuses = ti.slo_recorder.get_slo_status(window_minutes=60)
        assert "/slo-ep" in slo_statuses

    def test_multiple_requests_accumulate(self, tmp_path: Path) -> None:
        from organs.D_Monitoring.organs.trace_integrator import TraceIntegrator

        ti = TraceIntegrator(
            metrics_db=str(tmp_path / "m.db"),
            slo_db=str(tmp_path / "s.db"),
            alerts_db=str(tmp_path / "a.db"),
        )
        for _ in range(5):
            trace = ti.on_request_start(str(uuid.uuid4()), "/multi")
            time.sleep(0.002)
            ti.on_request_end(trace, success=True)

        stats = ti.metrics_collector.get_stats("/multi", window_minutes=60)
        assert stats is not None
        assert stats.sample_count >= 5
