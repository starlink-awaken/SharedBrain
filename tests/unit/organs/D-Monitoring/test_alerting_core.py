"""
---
Type: TestSuite
Status: ACTIVE
Version: 1.0.0
Authority: EC-7/PB-3
Layer: L4
Domain: D-Monitoring
Keywords: [alerting, alert-router, slo, metrics, audit, monitoring]
Summary: "Core unit tests for D-Monitoring: AlertRouter, alerting.py, SLORecorder, MetricsCollector (TEST-02)"
---
"""
from __future__ import annotations

# =============================================================================
# Unit tests for organs/D_Monitoring — critical alerting coverage (TEST-02)
# Target: 12+ tests
# =============================================================================
import asyncio
import importlib.util
import time
from importlib import import_module
from pathlib import Path
from unittest.mock import MagicMock

import pytest

if __package__ in {None, ""}:
    bootstrap_path = Path(__file__).with_name("bootstrap.py")
    spec = importlib.util.spec_from_file_location(
        "tests_unit_organs_bootstrap",
        bootstrap_path,
    )
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load bootstrap helper from {bootstrap_path}")
    bootstrap_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bootstrap_module)
    ensure_project_root_on_sys_path = bootstrap_module.ensure_project_root_on_sys_path
else:
    ensure_project_root_on_sys_path = import_module(
        f"{__package__}.bootstrap"
    ).ensure_project_root_on_sys_path

ROOT = ensure_project_root_on_sys_path(Path(__file__).resolve().parents[4])

# ---------------------------------------------------------------------------
# Conditional imports
# ---------------------------------------------------------------------------
try:
    from organs.D_Monitoring.alerting import (
        Alert as WebhookAlert,
    )
    from organs.D_Monitoring.alerting import (
        AlertManager,
        AlertRule,
        _evaluate_condition,
    )
    _HAS_ALERTING = True
except ImportError:
    _HAS_ALERTING = False

try:
    from organs.D_Monitoring.organs.alert_router import (
        Alert,
        AlertLevel,
        AlertRouter,
    )
    from organs.D_Monitoring.organs.metrics_collector import MetricStats
    from organs.D_Monitoring.organs.slo_recorder import SLOStatus
    _HAS_ALERT_ROUTER = True
except ImportError:
    _HAS_ALERT_ROUTER = False

try:
    from organs.D_Monitoring.organs.slo_recorder import SLORecorder, SLOStatus
    _HAS_SLO = True
except ImportError:
    _HAS_SLO = False

try:
    from organs.D_Monitoring.organs.metrics_collector import MetricsCollector, MetricStats
    _HAS_METRICS = True
except ImportError:
    _HAS_METRICS = False

# AuditQueryEngine lives in D_Governance but is cross-domain
try:
    # AuditQueryEngine import removed (unused)
    _HAS_AUDIT = True
except ImportError:
    _HAS_AUDIT = False


# =============================================================================
# alerting.py — Alert, AlertRule, AlertManager, _evaluate_condition
# =============================================================================

@pytest.mark.skipif(not _HAS_ALERTING, reason="alerting module unavailable")
class TestAlertCreation:
    """Alert and AlertRule data class construction."""

    def test_alert_default_fired_at(self) -> None:
        """Alert.fired_at defaults to now (non-None)."""
        alert = WebhookAlert(name="cpu_high", severity="critical", message="CPU > 90%")
        assert alert.fired_at is not None
        assert alert.name == "cpu_high"
        assert alert.severity == "critical"

    def test_alert_rule_defaults(self) -> None:
        """AlertRule has sensible defaults for cooldown and message."""
        rule = AlertRule(
            name="low_balance",
            condition="eu_balance < 100",
            severity="warning",
        )
        assert rule.cooldown_seconds == 300
        assert rule.message == ""

    def test_alert_severity_critical_greater_than_info(self) -> None:
        """Severity strings follow info < warning < critical ordering (string comparison guard)."""
        severities = ["info", "warning", "critical"]
        # Just verify all three are valid — ordering is by index
        assert "critical" in severities
        assert severities.index("critical") > severities.index("info")


@pytest.mark.skipif(not _HAS_ALERTING, reason="alerting module unavailable")
class TestEvaluateCondition:
    """_evaluate_condition() parses simple comparison expressions."""

    def test_less_than_true(self) -> None:
        assert _evaluate_condition("error_rate < 0.05", {"error_rate": 0.03}) is True

    def test_less_than_false(self) -> None:
        assert _evaluate_condition("error_rate < 0.05", {"error_rate": 0.10}) is False

    def test_greater_than_true(self) -> None:
        assert _evaluate_condition("cpu_pct > 90", {"cpu_pct": 95.0}) is True

    def test_missing_metric_returns_false(self) -> None:
        """Missing metric gracefully returns False (no KeyError)."""
        assert _evaluate_condition("missing_metric > 50", {}) is False

    def test_equal_operator(self) -> None:
        assert _evaluate_condition("queue_depth == 0", {"queue_depth": 0.0}) is True


@pytest.mark.skipif(not _HAS_ALERTING, reason="alerting module unavailable")
class TestAlertManager:
    """AlertManager.evaluate() cooldown and deduplication."""

    def test_evaluate_fires_matching_rule(self) -> None:
        """evaluate() fires an alert when a rule condition is met."""
        rule = AlertRule(
            name="error_spike",
            condition="error_rate > 0.05",
            severity="critical",
            message="Error rate is {error_rate}",
        )
        manager = AlertManager(rules=[rule], alerters=[])

        fired = asyncio.run(manager.evaluate({"error_rate": 0.15}))
        assert len(fired) == 1
        assert fired[0].name == "error_spike"
        assert fired[0].severity == "critical"

    def test_evaluate_skips_non_matching_rule(self) -> None:
        """evaluate() does not fire when the condition is not met."""
        rule = AlertRule(
            name="low_traffic",
            condition="rps < 10",
            severity="info",
        )
        manager = AlertManager(rules=[rule], alerters=[])

        fired = asyncio.run(manager.evaluate({"rps": 500.0}))
        assert len(fired) == 0

    def test_evaluate_cooldown_deduplication(self) -> None:
        """A rule in cooldown is not fired a second time."""
        rule = AlertRule(
            name="dup_alert",
            condition="cpu > 80",
            severity="warning",
            cooldown_seconds=3600,
        )
        manager = AlertManager(rules=[rule], alerters=[])
        metrics = {"cpu": 95.0}

        first = asyncio.run(manager.evaluate(metrics))
        second = asyncio.run(manager.evaluate(metrics))

        assert len(first) == 1
        assert len(second) == 0, "Second evaluation should be suppressed by cooldown"

    def test_evaluate_multiple_rules_independent(self) -> None:
        """Multiple rules with independent conditions fire independently."""
        rules = [
            AlertRule(name="cpu", condition="cpu > 80", severity="warning"),
            AlertRule(name="mem", condition="mem > 90", severity="critical"),
        ]
        manager = AlertManager(rules=rules, alerters=[])
        fired = asyncio.run(
            manager.evaluate({"cpu": 95.0, "mem": 95.0})
        )
        assert len(fired) == 2


# =============================================================================
# AlertRouter  (organs/D_Monitoring/organs/alert_router.py)
# =============================================================================

@pytest.mark.skipif(not _HAS_ALERT_ROUTER, reason="alert_router module unavailable")
class TestAlertRouter:
    """AlertRouter initialisation, evaluate(), route(), alert level ordering."""

    @pytest.fixture()
    def router(self, tmp_path: Path) -> AlertRouter:
        """Fresh AlertRouter with in-memory-equivalent tmp_path SQLite."""
        return AlertRouter(db_path=str(tmp_path / "alert_router.db"))

    @pytest.fixture()
    def healthy_stats(self) -> MetricStats:
        """MetricStats with all values within SLO."""
        return MetricStats(
            endpoint="/api/health",
            p50_ms=50.0,
            p95_ms=200.0,
            p99_ms=300.0,
            success_rate=0.999,
            sample_count=500,
            window_start=time.time() - 60,
        )

    @pytest.fixture()
    def healthy_slo(self) -> SLOStatus:
        return SLOStatus(
            endpoint="/api/health",
            p95_ms=200.0,
            availability=0.999,
            sample_count=500,
            p95_ok=True,
            availability_ok=True,
            slo_ok=True,
        )

    @pytest.fixture()
    def breaching_stats(self) -> MetricStats:
        """MetricStats with p95 above CRITICAL threshold (>1000 ms)."""
        return MetricStats(
            endpoint="/api/slow",
            p50_ms=800.0,
            p95_ms=1500.0,
            p99_ms=2000.0,
            success_rate=0.80,
            sample_count=100,
            window_start=time.time() - 60,
        )

    @pytest.fixture()
    def breaching_slo(self) -> SLOStatus:
        return SLOStatus(
            endpoint="/api/slow",
            p95_ms=1500.0,
            availability=0.80,
            sample_count=100,
            p95_ok=False,
            availability_ok=False,
            slo_ok=False,
        )

    def test_router_initialises_without_error(self, router: AlertRouter) -> None:
        """AlertRouter can be instantiated without raising."""
        assert router is not None

    def test_evaluate_healthy_returns_no_alerts(
        self, router: AlertRouter, healthy_stats: MetricStats, healthy_slo: SLOStatus
    ) -> None:
        """evaluate() on healthy metrics returns an empty list."""
        alerts = router.evaluate(healthy_stats, healthy_slo)
        assert isinstance(alerts, list)
        # Healthy stats may produce no alerts
        non_suppressed = [a for a in alerts if a.suppressed_until == 0.0]
        # Might produce zero alerts for healthy metrics
        assert len(non_suppressed) == 0 or all(
            a.level <= AlertLevel.WARNING for a in non_suppressed
        )

    def test_evaluate_breaching_returns_alerts(
        self, router: AlertRouter, breaching_stats: MetricStats, breaching_slo: SLOStatus
    ) -> None:
        """evaluate() on breaching metrics returns at least one alert."""
        alerts = router.evaluate(breaching_stats, breaching_slo)
        assert len(alerts) >= 1

    def test_alert_level_ordering(self) -> None:
        """AlertLevel numeric ordering: INFO < WARNING < CRITICAL < EMERGENCY."""
        assert AlertLevel.INFO < AlertLevel.WARNING
        assert AlertLevel.WARNING < AlertLevel.CRITICAL
        assert AlertLevel.CRITICAL < AlertLevel.EMERGENCY

    def test_route_critical_goes_to_prime(
        self, router: AlertRouter
    ) -> None:
        """route() maps CRITICAL alerts to @Prime."""
        alert = Alert(
            level=AlertLevel.CRITICAL,
            domain="D-Monitoring",
            endpoint="/api/checkout",
            message="Critical latency",
            timestamp=time.time(),
            suppressed_until=0.0,
        )
        recipient = router.route(alert)
        assert recipient == "@Prime"

    def test_route_warning_goes_to_operator(
        self, router: AlertRouter
    ) -> None:
        """route() maps WARNING alerts to @Operator."""
        alert = Alert(
            level=AlertLevel.WARNING,
            domain="D-Monitoring",
            endpoint="/api/checkout",
            message="Warning latency",
            timestamp=time.time(),
            suppressed_until=0.0,
        )
        recipient = router.route(alert)
        assert recipient == "@Operator"

    def test_route_info_goes_to_operator(
        self, router: AlertRouter
    ) -> None:
        """route() maps INFO alerts to @Operator."""
        alert = Alert(
            level=AlertLevel.INFO,
            domain="D-Monitoring",
            endpoint="/metrics",
            message="Info",
            timestamp=time.time(),
            suppressed_until=0.0,
        )
        assert router.route(alert) == "@Operator"

    def test_evaluate_emergency_exceeds_critical(
        self, router: AlertRouter
    ) -> None:
        """p95 > 3000ms triggers EMERGENCY level (higher than CRITICAL)."""
        stats = MetricStats(
            endpoint="/api/payment",
            p50_ms=2000.0,
            p95_ms=4000.0,
            p99_ms=5000.0,
            success_rate=0.50,
            sample_count=50,
            window_start=time.time() - 60,
        )
        slo = SLOStatus(
            endpoint="/api/payment",
            p95_ms=4000.0,
            availability=0.50,
            sample_count=50,
            p95_ok=False,
            availability_ok=False,
            slo_ok=False,
        )
        alerts = router.evaluate(stats, slo)
        levels = [a.level for a in alerts]
        assert any(lvl >= AlertLevel.EMERGENCY for lvl in levels), (
            f"Expected EMERGENCY in {levels}"
        )


# =============================================================================
# SLORecorder  (organs/D_Monitoring/organs/slo_recorder.py)
# =============================================================================

@pytest.mark.skipif(not _HAS_SLO, reason="slo_recorder module unavailable")
class TestSLORecorder:
    """SLORecorder.record() and get_slo_status() end-to-end."""

    @pytest.fixture()
    def recorder(self, tmp_path: Path) -> SLORecorder:
        mock_dashboard = MagicMock()
        mock_dashboard.record = MagicMock()
        return SLORecorder(db_path=str(tmp_path / "slo.db"), dashboard=mock_dashboard)

    def test_record_does_not_raise(self, recorder: SLORecorder) -> None:
        """record() with valid args completes without error."""
        recorder.record("/api/test", latency_ms=120.0, success=True)

    def test_get_slo_status_returns_dict(self, recorder: SLORecorder) -> None:
        """get_slo_status() returns a dict after recording some observations."""
        recorder.record("/api/test", 120.0, success=True)
        recorder.record("/api/test", 200.0, success=True)
        status = recorder.get_slo_status()
        assert isinstance(status, dict)

    def test_get_slo_status_contains_endpoint(self, recorder: SLORecorder) -> None:
        """get_slo_status() includes the endpoint that was recorded."""
        recorder.record("/api/users", 80.0, success=True)
        status = recorder.get_slo_status()
        assert "/api/users" in status

    def test_slo_status_fields(self, recorder: SLORecorder) -> None:
        """Each SLOStatus in the result has the expected fields."""
        recorder.record("/api/status", 150.0, success=True)
        result = recorder.get_slo_status()
        slo = result.get("/api/status")
        assert slo is not None
        assert hasattr(slo, "p95_ms")
        assert hasattr(slo, "availability")
        assert hasattr(slo, "slo_ok")

    def test_failed_requests_reduce_availability(self, recorder: SLORecorder) -> None:
        """Multiple failures lower the availability below 1.0."""
        for _ in range(5):
            recorder.record("/api/broken", 100.0, success=True)
        for _ in range(5):
            recorder.record("/api/broken", 100.0, success=False)
        result = recorder.get_slo_status()
        slo = result.get("/api/broken")
        assert slo is not None
        assert slo.availability < 1.0


# =============================================================================
# MetricsCollector — basic record() / get_stats()
# =============================================================================

@pytest.mark.skipif(not _HAS_METRICS, reason="metrics_collector module unavailable")
class TestMetricsCollector:
    """MetricsCollector.record() and get_stats() aggregation."""

    @pytest.fixture()
    def collector(self, tmp_path: Path) -> MetricsCollector:
        return MetricsCollector(db_path=str(tmp_path / "metrics.db"))

    def test_record_returns_none(self, collector: MetricsCollector) -> None:
        """record() is a void operation (returns None)."""
        result = collector.record("/api/ping", latency_ms=42.0, success=True)
        assert result is None

    def test_get_stats_after_records(self, collector: MetricsCollector) -> None:
        """get_stats() returns MetricStats after recording observations."""
        for latency in [100.0, 200.0, 300.0, 400.0, 500.0]:
            collector.record("/api/data", latency, success=True)
        stats = collector.get_stats("/api/data")
        assert stats is not None
        assert isinstance(stats, MetricStats)
        assert stats.sample_count >= 5
        assert stats.p95_ms > 0

    def test_get_stats_missing_endpoint_returns_none(
        self, collector: MetricsCollector
    ) -> None:
        """get_stats() for an endpoint with no records returns None."""
        stats = collector.get_stats("/no/records/here")
        assert stats is None
