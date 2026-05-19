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
# Test Monitoring Comprehensive ≡ Test
# 内涵 ≝ {Test, Monitoring, Comprehensive}
# 外延 ≝ {e | e ∈ D-Monitoring ∧ implements(e, TestMonitoringComprehensive)}
# 功能 ⊢ {Test_Monitoring, Monitoring_Comprehensive, Comprehensive_Init}
# =============================================================================

"""
---
Type: TestSuite
Layer: L4
Domain: D-Monitoring
Status: ACTIVE
Updated: 2026-03-09
Authority: 5
Keywords: [tests, monitoring, slo, alerts, metrics, rl, tracing, comprehensive]
---

Comprehensive unit tests for D-Monitoring organs.

Coverage:
- SLORecorder:        record(), get_slo_status(), per-endpoint compliance
- MetricsCollector:   record(), get_stats(), aggregation (P50/P95/P99)
- AlertRouter:        evaluate(), route(), suppression, alert levels
- CognitiveTrigger:   handle_alerts(), attach_to() monkeypatch hook
- TraceIntegrator:    on_request_start(), on_request_end() lifecycle
- RLTrainingHistory:  record_step(), get_history(), get_stats(), clear()
- SLACalculator:      already covered in test_sla_calculator.py (not duplicated)

All tests use isolated in-memory or tmp_path SQLite databases.
"""


import time
from pathlib import Path
from unittest.mock import MagicMock, patch

# ---------------------------------------------------------------------------
# SLORecorder
# ---------------------------------------------------------------------------
from organs.D_Monitoring.organs.slo_recorder import SLORecorder, SLOStatus


class TestSLORecorderRecord:
    """SLORecorder.record() persists data and calls dashboard."""

    def test_record_single_success(self, tmp_path: Path) -> None:
        """record() with success=True stores the observation."""
        db = str(tmp_path / "slo.db")
        mock_dashboard = MagicMock()
        rec = SLORecorder(db_path=db, dashboard=mock_dashboard)

        rec.record("/api/health", 120.0, success=True)

        mock_dashboard.record.assert_called_once_with("/api/health", 120.0)

    def test_record_calls_dashboard_on_failure(self, tmp_path: Path) -> None:
        """record() still calls the dashboard even on failure."""
        db = str(tmp_path / "slo.db")
        mock_dashboard = MagicMock()
        rec = SLORecorder(db_path=db, dashboard=mock_dashboard)

        rec.record("/api/slow", 2500.0, success=False)

        mock_dashboard.record.assert_called_once_with("/api/slow", 2500.0)

    def test_record_multiple_endpoints(self, tmp_path: Path) -> None:
        """Multiple endpoints tracked independently."""
        db = str(tmp_path / "slo.db")
        mock_dashboard = MagicMock()
        rec = SLORecorder(db_path=db, dashboard=mock_dashboard)

        for i in range(5):
            rec.record("/api/a", float(i * 50), success=True)
        for i in range(3):
            rec.record("/api/b", float(i * 100), success=False)

        assert mock_dashboard.record.call_count == 8


class TestSLORecorderGetStatus:
    """SLORecorder.get_slo_status() computes SLO compliance."""

    def test_all_fast_and_successful(self, tmp_path: Path) -> None:
        """100 fast successful requests → SLO is OK."""
        db = str(tmp_path / "slo.db")
        mock_dashboard = MagicMock()
        rec = SLORecorder(
            db_path=db,
            p95_threshold_ms=500.0,
            availability_threshold=0.99,
            dashboard=mock_dashboard,
        )
        for _ in range(100):
            rec.record("/api/x", 100.0, success=True)

        statuses = rec.get_slo_status(window_minutes=60)
        assert "/api/x" in statuses
        s = statuses["/api/x"]
        assert s.slo_ok is True
        assert s.p95_ok is True
        assert s.availability_ok is True
        assert s.sample_count == 100

    def test_high_latency_breaches_p95(self, tmp_path: Path) -> None:
        """Latency exceeding threshold → p95_ok=False."""
        db = str(tmp_path / "slo.db")
        mock_dashboard = MagicMock()
        rec = SLORecorder(
            db_path=db,
            p95_threshold_ms=500.0,
            dashboard=mock_dashboard,
        )
        for _ in range(100):
            rec.record("/api/slow", 1000.0, success=True)

        statuses = rec.get_slo_status(window_minutes=60)
        s = statuses["/api/slow"]
        assert s.p95_ok is False
        assert s.slo_ok is False

    def test_low_availability_breaches_slo(self, tmp_path: Path) -> None:
        """High failure rate → availability_ok=False."""
        db = str(tmp_path / "slo.db")
        mock_dashboard = MagicMock()
        rec = SLORecorder(
            db_path=db,
            availability_threshold=0.99,
            dashboard=mock_dashboard,
        )
        # 5 successes, 95 failures → 5% availability
        for _ in range(5):
            rec.record("/api/flaky", 100.0, success=True)
        for _ in range(95):
            rec.record("/api/flaky", 100.0, success=False)

        statuses = rec.get_slo_status(window_minutes=60)
        s = statuses["/api/flaky"]
        assert s.availability_ok is False
        assert s.slo_ok is False

    def test_empty_window_returns_empty(self, tmp_path: Path) -> None:
        """No data → empty status dict."""
        db = str(tmp_path / "slo.db")
        mock_dashboard = MagicMock()
        rec = SLORecorder(db_path=db, dashboard=mock_dashboard)

        statuses = rec.get_slo_status(window_minutes=60)
        assert statuses == {}

    def test_per_endpoint_isolation(self, tmp_path: Path) -> None:
        """Two endpoints have independent SLO status."""
        db = str(tmp_path / "slo.db")
        mock_dashboard = MagicMock()
        rec = SLORecorder(
            db_path=db,
            p95_threshold_ms=500.0,
            availability_threshold=0.99,
            dashboard=mock_dashboard,
        )
        for _ in range(50):
            rec.record("/api/good", 50.0, success=True)
        for _ in range(50):
            rec.record("/api/bad", 2000.0, success=False)

        statuses = rec.get_slo_status(window_minutes=60)
        assert statuses["/api/good"].slo_ok is True
        assert statuses["/api/bad"].slo_ok is False


# ---------------------------------------------------------------------------
# MetricsCollector
# ---------------------------------------------------------------------------

from organs.D_Monitoring.organs.metrics_collector import MetricsCollector, MetricStats


class TestMetricsCollectorRecord:
    """MetricsCollector.record() convenience API."""

    def test_record_stores_single_observation(self, tmp_path: Path) -> None:
        """record() populates the metrics DB."""
        db = str(tmp_path / "metrics.db")
        mc = MetricsCollector(db_path=db)

        mc.record("/api/ping", 50.0, success=True)
        stats = mc.get_stats("/api/ping", window_minutes=60)

        assert stats is not None
        assert stats.sample_count == 1

    def test_record_multiple_and_aggregate(self, tmp_path: Path) -> None:
        """P50/P95/P99 computed correctly from multiple records."""
        db = str(tmp_path / "metrics.db")
        mc = MetricsCollector(db_path=db)

        latencies = list(range(10, 110, 10))  # [10, 20, ..., 100]
        for lat in latencies:
            mc.record("/api/data", float(lat), success=True)

        stats = mc.get_stats("/api/data", window_minutes=60)
        assert stats is not None
        assert stats.sample_count == 10
        assert stats.p50_ms <= stats.p95_ms <= stats.p99_ms

    def test_record_success_rate_calculation(self, tmp_path: Path) -> None:
        """success_rate reflects actual success/failure ratio."""
        db = str(tmp_path / "metrics.db")
        mc = MetricsCollector(db_path=db)

        for _ in range(8):
            mc.record("/api/mixed", 100.0, success=True)
        for _ in range(2):
            mc.record("/api/mixed", 100.0, success=False)

        stats = mc.get_stats("/api/mixed", window_minutes=60)
        assert stats is not None
        assert abs(stats.success_rate - 0.8) < 0.01

    def test_no_data_returns_none(self, tmp_path: Path) -> None:
        """get_stats() returns None for unknown endpoint."""
        db = str(tmp_path / "metrics.db")
        mc = MetricsCollector(db_path=db)

        result = mc.get_stats("/api/unknown", window_minutes=5)
        assert result is None

    def test_record_failure_success_rate_zero(self, tmp_path: Path) -> None:
        """All failures → success_rate == 0.0."""
        db = str(tmp_path / "metrics.db")
        mc = MetricsCollector(db_path=db)

        for _ in range(5):
            mc.record("/api/always_fail", 200.0, success=False)

        stats = mc.get_stats("/api/always_fail", window_minutes=60)
        assert stats is not None
        assert stats.success_rate == 0.0


# ---------------------------------------------------------------------------
# AlertRouter
# ---------------------------------------------------------------------------

from organs.D_Monitoring.organs.alert_router import Alert, AlertLevel, AlertRouter


def _make_stats(
    endpoint: str,
    p95_ms: float,
    success_rate: float = 1.0,
    sample_count: int = 20,
) -> MetricStats:
    return MetricStats(
        endpoint=endpoint,
        p50_ms=p95_ms * 0.5,
        p95_ms=p95_ms,
        p99_ms=p95_ms * 1.2,
        success_rate=success_rate,
        sample_count=sample_count,
        window_start=time.time() - 300,
    )


def _make_slo(endpoint: str, slo_ok: bool = True) -> SLOStatus:
    return SLOStatus(
        endpoint=endpoint,
        p95_ms=100.0,
        availability=1.0 if slo_ok else 0.80,
        sample_count=20,
        p95_ok=slo_ok,
        availability_ok=slo_ok,
        slo_ok=slo_ok,
    )


class TestAlertRouterEvaluate:
    """AlertRouter.evaluate() fires correctly-levelled alerts."""

    def test_no_alert_when_healthy(self, tmp_path: Path) -> None:
        """Healthy endpoint → no alerts fired."""
        router = AlertRouter(db_path=str(tmp_path / "alerts.db"))
        stats = _make_stats("/api/ok", p95_ms=100.0, success_rate=1.0)
        slo = _make_slo("/api/ok")

        alerts = router.evaluate(stats, slo)
        assert alerts == []

    def test_warning_on_moderate_latency(self, tmp_path: Path) -> None:
        """p95 > 500ms → WARNING latency alert."""
        router = AlertRouter(db_path=str(tmp_path / "alerts.db"))
        stats = _make_stats("/api/slow", p95_ms=600.0, success_rate=1.0)
        slo = _make_slo("/api/slow")

        alerts = router.evaluate(stats, slo)
        assert len(alerts) >= 1
        assert any(a.level == AlertLevel.WARNING for a in alerts)

    def test_critical_on_high_latency(self, tmp_path: Path) -> None:
        """p95 > 1000ms → CRITICAL latency alert."""
        router = AlertRouter(db_path=str(tmp_path / "alerts.db"))
        stats = _make_stats("/api/very_slow", p95_ms=1500.0, success_rate=1.0)
        slo = _make_slo("/api/very_slow")

        alerts = router.evaluate(stats, slo)
        latency_alerts = [a for a in alerts if "Latency" in a.message]
        assert any(a.level == AlertLevel.CRITICAL for a in latency_alerts)

    def test_warning_on_elevated_error_rate(self, tmp_path: Path) -> None:
        """Error rate > 5% → WARNING error rate alert."""
        router = AlertRouter(db_path=str(tmp_path / "alerts.db"))
        stats = _make_stats("/api/errs", p95_ms=100.0, success_rate=0.90)
        slo = _make_slo("/api/errs")

        alerts = router.evaluate(stats, slo)
        assert any("Error rate" in a.message for a in alerts)
        assert any(a.level == AlertLevel.WARNING for a in alerts)

    def test_alert_has_correct_domain_and_endpoint(self, tmp_path: Path) -> None:
        """Alert carries correct metadata fields."""
        router = AlertRouter(db_path=str(tmp_path / "alerts.db"))
        stats = _make_stats("/api/check", p95_ms=600.0)
        slo = _make_slo("/api/check")

        alerts = router.evaluate(stats, slo)
        assert len(alerts) >= 1
        for a in alerts:
            assert a.domain == "D-Monitoring"
            assert a.endpoint == "/api/check"
            assert a.timestamp > 0

    def test_route_critical_to_prime(self, tmp_path: Path) -> None:
        """CRITICAL+ alerts route to @Prime."""
        router = AlertRouter(db_path=str(tmp_path / "alerts.db"))
        stats = _make_stats("/api/critical", p95_ms=2000.0)
        slo = _make_slo("/api/critical")

        alerts = router.evaluate(stats, slo)
        critical = [a for a in alerts if a.level >= AlertLevel.CRITICAL]
        assert len(critical) > 0
        for a in critical:
            assert router.route(a) == "@Prime"

    def test_route_warning_to_operator(self, tmp_path: Path) -> None:
        """WARNING alerts route to @Operator."""
        router = AlertRouter(db_path=str(tmp_path / "alerts.db"))
        stats = _make_stats("/api/warn", p95_ms=600.0, success_rate=1.0)
        slo = _make_slo("/api/warn")

        alerts = router.evaluate(stats, slo)
        warnings = [a for a in alerts if a.level == AlertLevel.WARNING]
        assert len(warnings) > 0
        for a in warnings:
            assert router.route(a) == "@Operator"

    def test_evaluate_batch_multiple_endpoints(self, tmp_path: Path) -> None:
        """evaluate_batch() processes multiple endpoints."""
        router = AlertRouter(db_path=str(tmp_path / "alerts.db"))
        stats_list = [
            _make_stats("/api/a", p95_ms=600.0),
            _make_stats("/api/b", p95_ms=100.0),
        ]
        slo_map = {
            "/api/a": _make_slo("/api/a"),
            "/api/b": _make_slo("/api/b"),
        }

        alerts = router.evaluate_batch(stats_list, slo_map)
        # /api/a should trigger alerts, /api/b should be clean
        ep_a_alerts = [a for a in alerts if a.endpoint == "/api/a"]
        ep_b_alerts = [a for a in alerts if a.endpoint == "/api/b"]
        assert len(ep_a_alerts) >= 1
        assert len(ep_b_alerts) == 0


# ---------------------------------------------------------------------------
# CognitiveTrigger
# ---------------------------------------------------------------------------

from organs.D_Monitoring.organs.cognitive_trigger import CognitiveTrigger


class TestCognitiveTrigger:
    """CognitiveTrigger processes alerts and bridges to CognitiveLoop."""

    def _make_alert(self, level: AlertLevel) -> Alert:
        return Alert(
            level=level,
            domain="D-Monitoring",
            endpoint="/api/test",
            message="test alert",
            timestamp=time.time(),
            suppressed_until=0.0,
        )

    def test_handle_alerts_empty_list(self) -> None:
        """handle_alerts([]) returns empty list without crashing."""
        ct = CognitiveTrigger(auto_respond=True)
        result = ct.handle_alerts([])
        assert result == []

    def test_handle_alerts_skips_when_disabled(self) -> None:
        """auto_respond=False → no iterations triggered."""
        ct = CognitiveTrigger(auto_respond=False)
        alerts = [self._make_alert(AlertLevel.EMERGENCY)]
        result = ct.handle_alerts(alerts)
        assert result == []

    def test_handle_alerts_skips_below_min_level(self) -> None:
        """INFO/WARNING alerts below min_level → no trigger."""
        ct = CognitiveTrigger(auto_respond=True, min_level="CRITICAL")
        alerts = [
            self._make_alert(AlertLevel.INFO),
            self._make_alert(AlertLevel.WARNING),
        ]
        # CognitiveLoop import will fail in unit test env → graceful degradation
        result = ct.handle_alerts(alerts)
        assert result == []

    def test_handle_alerts_graceful_on_import_failure(self) -> None:
        """Missing CognitiveLoop → warns and returns empty, no crash."""
        ct = CognitiveTrigger(auto_respond=True, min_level="CRITICAL")
        alerts = [self._make_alert(AlertLevel.CRITICAL)]

        with patch.object(ct, "_import_cognitive_loop", side_effect=ImportError("not found")):
            result = ct.handle_alerts(alerts)

        assert result == []

    def test_attach_to_monkeypatches_evaluate(self, tmp_path: Path) -> None:
        """attach_to() wraps router.evaluate idempotently."""
        router = AlertRouter(db_path=str(tmp_path / "alerts.db"))
        ct = CognitiveTrigger(auto_respond=False)  # no-op handle_alerts

        ct.attach_to(router)
        assert hasattr(router, "_cognitive_trigger_attached")
        assert router._cognitive_trigger_attached is True

        # Calling attach_to again is idempotent
        ct.attach_to(router)
        assert router._cognitive_trigger_attached is True


# ---------------------------------------------------------------------------
# TraceIntegrator
# ---------------------------------------------------------------------------

from organs.D_Monitoring.organs.trace_integrator import TraceIntegrator


class TestTraceIntegrator:
    """TraceIntegrator lifecycle hooks produce recorded metrics."""

    def test_on_request_start_creates_trace(self, tmp_path: Path) -> None:
        """on_request_start returns a TraceContext with one span."""
        ti = TraceIntegrator(
            metrics_db=str(tmp_path / "m.db"),
            slo_db=str(tmp_path / "s.db"),
            alerts_db=str(tmp_path / "a.db"),
        )
        ctx = ti.on_request_start("trace-001", "/api/test")

        assert ctx.trace_id == "trace-001"
        assert ctx.root_span == "/api/test"
        assert len(ctx.spans) == 1
        assert ctx.spans[0].ended_at is None  # not yet finished

    def test_on_request_end_records_metrics(self, tmp_path: Path) -> None:
        """on_request_end persists data to MetricsCollector."""
        ti = TraceIntegrator(
            metrics_db=str(tmp_path / "m.db"),
            slo_db=str(tmp_path / "s.db"),
            alerts_db=str(tmp_path / "a.db"),
        )
        ctx = ti.on_request_start("trace-002", "/api/data")
        time.sleep(0.01)  # small real delay
        ti.on_request_end(ctx, success=True)

        stats = ti.metrics_collector.get_stats("/api/data", window_minutes=5)
        assert stats is not None
        assert stats.sample_count == 1

    def test_on_request_end_marks_spans_finished(self, tmp_path: Path) -> None:
        """on_request_end closes all open spans."""
        ti = TraceIntegrator(
            metrics_db=str(tmp_path / "m.db"),
            slo_db=str(tmp_path / "s.db"),
            alerts_db=str(tmp_path / "a.db"),
        )
        ctx = ti.on_request_start("trace-003", "/api/close_test")
        ti.on_request_end(ctx, success=True)

        for span in ctx.spans:
            assert span.ended_at is not None

    def test_on_request_end_records_failure(self, tmp_path: Path) -> None:
        """Failed requests reduce success_rate in MetricsCollector."""
        ti = TraceIntegrator(
            metrics_db=str(tmp_path / "m.db"),
            slo_db=str(tmp_path / "s.db"),
            alerts_db=str(tmp_path / "a.db"),
        )
        for _ in range(4):
            ctx = ti.on_request_start("", "/api/fails")
            ti.on_request_end(ctx, success=False)
        for _ in range(6):
            ctx = ti.on_request_start("", "/api/fails")
            ti.on_request_end(ctx, success=True)

        stats = ti.metrics_collector.get_stats("/api/fails", window_minutes=5)
        assert stats is not None
        assert abs(stats.success_rate - 0.6) < 0.05

    def test_on_request_start_generates_trace_id_if_empty(self, tmp_path: Path) -> None:
        """Empty trace_id → auto-generated UUID."""
        ti = TraceIntegrator(
            metrics_db=str(tmp_path / "m.db"),
            slo_db=str(tmp_path / "s.db"),
            alerts_db=str(tmp_path / "a.db"),
        )
        ctx = ti.on_request_start("", "/api/auto_id")
        assert ctx.trace_id != ""
        assert len(ctx.trace_id) > 10  # looks like a UUID


# ---------------------------------------------------------------------------
# RLTrainingHistory
# ---------------------------------------------------------------------------

from organs.D_Monitoring.rl_dashboard import RLTrainingHistory, TrainingStep


class TestRLTrainingHistory:
    """RLTrainingHistory records and retrieves RL training steps."""

    def test_record_step_returns_training_step(self, tmp_path: Path) -> None:
        """record_step() returns the populated TrainingStep dataclass."""
        hist = RLTrainingHistory(db_path=str(tmp_path / "rl.db"))
        ts = hist.record_step(
            step=1,
            state="s0",
            action="a0",
            reward=1.5,
            q_value=0.7,
            epsilon=0.1,
        )
        assert isinstance(ts, TrainingStep)
        assert ts.step == 1
        assert ts.state == "s0"
        assert ts.action == "a0"
        assert ts.reward == 1.5

    def test_get_history_returns_ordered_steps(self, tmp_path: Path) -> None:
        """get_history() returns steps oldest-first."""
        hist = RLTrainingHistory(db_path=str(tmp_path / "rl.db"))
        for i in range(5):
            hist.record_step(
                step=i,
                state=f"s{i}",
                action="explore",
                reward=float(i),
                q_value=0.5,
                epsilon=0.1,
            )
        history = hist.get_history()
        assert len(history) == 5
        steps = [h.step for h in history]
        assert steps == sorted(steps)

    def test_get_history_limit(self, tmp_path: Path) -> None:
        """get_history(limit=3) returns at most 3 entries."""
        hist = RLTrainingHistory(db_path=str(tmp_path / "rl.db"))
        for i in range(10):
            hist.record_step(
                step=i,
                state="s",
                action="a",
                reward=1.0,
                q_value=0.5,
                epsilon=0.1,
            )
        history = hist.get_history(limit=3)
        assert len(history) == 3

    def test_get_stats_after_recording(self, tmp_path: Path) -> None:
        """get_stats() returns non-empty dict after recording steps."""
        hist = RLTrainingHistory(db_path=str(tmp_path / "rl.db"))
        for i in range(5):
            hist.record_step(
                step=i,
                state="state",
                action="act",
                reward=float(i) * 0.5,
                q_value=0.3,
                epsilon=0.05,
            )
        stats = hist.get_stats()
        assert isinstance(stats, dict)
        assert stats.get("total_steps", 0) > 0

    def test_clear_removes_all_steps(self, tmp_path: Path) -> None:
        """clear() empties the history."""
        hist = RLTrainingHistory(db_path=str(tmp_path / "rl.db"))
        for i in range(5):
            hist.record_step(
                step=i,
                state="s",
                action="a",
                reward=1.0,
                q_value=0.5,
                epsilon=0.1,
            )
        hist.clear()
        history = hist.get_history()
        assert history == []

    def test_empty_history_returns_empty_list(self, tmp_path: Path) -> None:
        """get_history() on fresh DB returns []."""
        hist = RLTrainingHistory(db_path=str(tmp_path / "rl.db"))
        assert hist.get_history() == []

    def test_persistence_across_instances(self, tmp_path: Path) -> None:
        """Data persists when a new RLTrainingHistory opens same DB."""
        db = str(tmp_path / "rl.db")
        hist1 = RLTrainingHistory(db_path=db)
        hist1.record_step(
            step=99, state="persist", action="store", reward=9.9, q_value=0.9, epsilon=0.01
        )

        hist2 = RLTrainingHistory(db_path=db)
        history = hist2.get_history()
        assert len(history) == 1
        assert history[0].step == 99
