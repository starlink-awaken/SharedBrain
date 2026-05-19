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
# Test M10 Alert Router ≡ Test
# 内涵 ≝ {Test, M10, Alert, Router}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestM10AlertRouter)}
# 功能 ⊢ {Test_M10, M10_Alert, Alert_Init}
# =============================================================================

"""
Unit tests for AlertRouter — WS-MON Phase 10A P0.

Tests cover:
- Alert dataclass fields
- evaluate() produces alerts for threshold breaches
- Alert levels (INFO/WARNING/CRITICAL/EMERGENCY)
- 5-minute suppression logic
- route() maps levels to recipients
- SQLite persistence for suppression state
"""


import sqlite3
import time
from pathlib import Path

import pytest


@pytest.fixture()
def tmp_db(tmp_path: Path):
    return tmp_path / "alerts.db"


@pytest.fixture()
def router(tmp_db: Path):
    from organs.D_Monitoring.organs.alert_router import AlertRouter

    return AlertRouter(db_path=str(tmp_db))


def _make_metric_stats(
    endpoint: str = "/api", p95_ms: float = 100.0, success_rate: float = 1.0, sample_count: int = 50
):
    from organs.D_Monitoring.organs.metrics_collector import MetricStats

    return MetricStats(
        endpoint=endpoint,
        p50_ms=p95_ms * 0.5,
        p95_ms=p95_ms,
        p99_ms=p95_ms * 1.1,
        success_rate=success_rate,
        sample_count=sample_count,
        window_start=time.time() - 300,
    )


def _make_slo_status(
    endpoint: str = "/api", slo_ok: bool = True, p95_ok: bool = True, availability_ok: bool = True
):
    from organs.D_Monitoring.organs.slo_recorder import SLOStatus

    return SLOStatus(
        endpoint=endpoint,
        p95_ms=100.0,
        availability=0.999,
        sample_count=100,
        p95_ok=p95_ok,
        availability_ok=availability_ok,
        slo_ok=slo_ok,
    )


# ---------------------------------------------------------------------------
# Alert dataclass
# ---------------------------------------------------------------------------


class TestAlertDataclass:
    def test_fields_exist(self):
        from organs.D_Monitoring.organs.alert_router import Alert, AlertLevel

        a = Alert(
            level=AlertLevel.WARNING,
            domain="D-Test",
            endpoint="/api",
            message="p95 exceeded",
            timestamp=time.time(),
            suppressed_until=0.0,
        )
        assert a.level == AlertLevel.WARNING
        assert a.domain == "D-Test"
        assert a.endpoint == "/api"

    def test_alert_levels_ordered(self):
        from organs.D_Monitoring.organs.alert_router import AlertLevel

        assert AlertLevel.INFO < AlertLevel.WARNING
        assert AlertLevel.WARNING < AlertLevel.CRITICAL
        assert AlertLevel.CRITICAL < AlertLevel.EMERGENCY


# ---------------------------------------------------------------------------
# evaluate()
# ---------------------------------------------------------------------------


class TestEvaluate:
    def test_no_alerts_when_healthy(self, router):
        stats = _make_metric_stats(p95_ms=100.0, success_rate=1.0)
        status = _make_slo_status(slo_ok=True)
        alerts = router.evaluate(stats, status)
        assert alerts == []

    def test_warning_on_p95_breach(self, router):
        stats = _make_metric_stats(p95_ms=600.0, success_rate=1.0)
        status = _make_slo_status(slo_ok=False, p95_ok=False)
        alerts = router.evaluate(stats, status)
        assert len(alerts) >= 1
        levels = [a.level for a in alerts]
        from organs.D_Monitoring.organs.alert_router import AlertLevel

        assert any(lv >= AlertLevel.WARNING for lv in levels)

    def test_critical_on_high_error_rate(self, router):
        stats = _make_metric_stats(p95_ms=100.0, success_rate=0.80)  # 20% error
        status = _make_slo_status(slo_ok=False, availability_ok=False)
        alerts = router.evaluate(stats, status)
        from organs.D_Monitoring.organs.alert_router import AlertLevel

        assert any(a.level >= AlertLevel.CRITICAL for a in alerts)

    def test_emergency_on_catastrophic_failure(self, router):
        stats = _make_metric_stats(p95_ms=5000.0, success_rate=0.30)  # catastrophic
        status = _make_slo_status(slo_ok=False, p95_ok=False, availability_ok=False)
        alerts = router.evaluate(stats, status)
        from organs.D_Monitoring.organs.alert_router import AlertLevel

        assert any(a.level == AlertLevel.EMERGENCY for a in alerts)

    def test_alert_has_correct_endpoint(self, router):
        stats = _make_metric_stats(endpoint="/special", p95_ms=600.0)
        status = _make_slo_status(endpoint="/special", slo_ok=False, p95_ok=False)
        alerts = router.evaluate(stats, status)
        assert all(a.endpoint == "/special" for a in alerts)

    def test_alert_timestamp_is_recent(self, router):
        stats = _make_metric_stats(p95_ms=600.0)
        status = _make_slo_status(slo_ok=False, p95_ok=False)
        before = time.time()
        alerts = router.evaluate(stats, status)
        after = time.time()
        for a in alerts:
            assert before <= a.timestamp <= after


# ---------------------------------------------------------------------------
# Suppression
# ---------------------------------------------------------------------------


class TestSuppression:
    def test_same_alert_suppressed_within_5_minutes(self, router):
        stats = _make_metric_stats(p95_ms=600.0)
        status = _make_slo_status(slo_ok=False, p95_ok=False)
        # First evaluation — fires alerts
        alerts1 = router.evaluate(stats, status)
        assert len(alerts1) > 0

        # Second evaluation immediately — should be suppressed
        alerts2 = router.evaluate(stats, status)
        unsuppressed = [a for a in alerts2 if not a.suppressed_until > time.time()]
        assert len(unsuppressed) == 0 or all(a.suppressed_until > time.time() for a in alerts2)

    def test_suppression_persisted_to_db(self, router, tmp_db):
        stats = _make_metric_stats(p95_ms=600.0)
        status = _make_slo_status(slo_ok=False, p95_ok=False)
        router.evaluate(stats, status)
        # Check DB has suppression records
        conn = sqlite3.connect(str(tmp_db))
        count = conn.execute("SELECT COUNT(*) FROM alert_suppression").fetchone()[0]
        conn.close()
        assert count > 0

    def test_db_created_automatically(self, tmp_path):
        from organs.D_Monitoring.organs.alert_router import AlertRouter

        nested = tmp_path / "deep" / "nested" / "alerts.db"
        AlertRouter(db_path=str(nested))
        assert nested.exists()


# ---------------------------------------------------------------------------
# route()
# ---------------------------------------------------------------------------


class TestRoute:
    def test_warning_routes_to_operator(self, router):
        from organs.D_Monitoring.organs.alert_router import Alert, AlertLevel

        alert = Alert(
            level=AlertLevel.WARNING,
            domain="D-Test",
            endpoint="/api",
            message="test",
            timestamp=time.time(),
            suppressed_until=0.0,
        )
        recipient = router.route(alert)
        assert recipient == "@Operator"

    def test_info_routes_to_operator(self, router):
        from organs.D_Monitoring.organs.alert_router import Alert, AlertLevel

        alert = Alert(
            level=AlertLevel.INFO,
            domain="D-Test",
            endpoint="/api",
            message="info",
            timestamp=time.time(),
            suppressed_until=0.0,
        )
        recipient = router.route(alert)
        assert recipient == "@Operator"

    def test_critical_routes_to_prime(self, router):
        from organs.D_Monitoring.organs.alert_router import Alert, AlertLevel

        alert = Alert(
            level=AlertLevel.CRITICAL,
            domain="D-Test",
            endpoint="/api",
            message="critical",
            timestamp=time.time(),
            suppressed_until=0.0,
        )
        recipient = router.route(alert)
        assert recipient == "@Prime"

    def test_emergency_routes_to_prime(self, router):
        from organs.D_Monitoring.organs.alert_router import Alert, AlertLevel

        alert = Alert(
            level=AlertLevel.EMERGENCY,
            domain="D-Test",
            endpoint="/api",
            message="emergency",
            timestamp=time.time(),
            suppressed_until=0.0,
        )
        recipient = router.route(alert)
        assert recipient == "@Prime"


# ---------------------------------------------------------------------------
# evaluate_batch()
# ---------------------------------------------------------------------------


class TestEvaluateBatch:
    def test_alert_router_evaluate_batch_multiple_endpoints(self, router):
        """evaluate_batch() returns alerts for the breaching endpoint only."""
        from organs.D_Monitoring.organs.alert_router import AlertLevel

        healthy = _make_metric_stats(endpoint="/api/ok", p95_ms=100.0, success_rate=1.0)
        breaching = _make_metric_stats(endpoint="/api/slow", p95_ms=1500.0, success_rate=0.99)

        slo_map = {
            "/api/ok": _make_slo_status(endpoint="/api/ok", slo_ok=True),
            "/api/slow": _make_slo_status(endpoint="/api/slow", slo_ok=False, p95_ok=False),
        }

        alerts = router.evaluate_batch([healthy, breaching], slo_map)
        endpoints_with_alerts = {a.endpoint for a in alerts}
        assert "/api/slow" in endpoints_with_alerts
        assert "/api/ok" not in endpoints_with_alerts
        assert any(a.level >= AlertLevel.CRITICAL for a in alerts if a.endpoint == "/api/slow")

    def test_alert_router_evaluate_batch_missing_slo(self, router):
        """Endpoint not in slo_map still fires latency alert if p95 is high."""
        from organs.D_Monitoring.organs.alert_router import AlertLevel

        stats = _make_metric_stats(endpoint="/api/unknown", p95_ms=2000.0, success_rate=1.0)
        # slo_map does NOT contain "/api/unknown"
        alerts = router.evaluate_batch([stats], slo_status_map={})
        assert len(alerts) >= 1
        assert all(a.endpoint == "/api/unknown" for a in alerts)
        assert any(a.level >= AlertLevel.CRITICAL for a in alerts)

    def test_evaluate_batch_empty_list(self, router):
        """evaluate_batch() on empty list returns empty list."""
        alerts = router.evaluate_batch([], slo_status_map={})
        assert alerts == []

    def test_evaluate_batch_returns_flat_list(self, router):
        """evaluate_batch() flattens alerts from multiple endpoints."""
        stats_list = [
            _make_metric_stats(endpoint=f"/api/ep{i}", p95_ms=1500.0, success_rate=1.0)
            for i in range(3)
        ]
        slo_map = {
            f"/api/ep{i}": _make_slo_status(endpoint=f"/api/ep{i}", slo_ok=False, p95_ok=False)
            for i in range(3)
        }
        alerts = router.evaluate_batch(stats_list, slo_map)
        # Each of 3 breaching endpoints should produce at least 1 alert
        assert len(alerts) >= 3
        triggered_endpoints = {a.endpoint for a in alerts}
        assert triggered_endpoints == {f"/api/ep{i}" for i in range(3)}
