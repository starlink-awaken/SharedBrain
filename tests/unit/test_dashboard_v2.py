"""
---
Type: Test
Layer: L0
Domain: test
Status: ACTIVE
Summary: Unit tests for Dashboard 2.0 components
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Dashboard V2 ≡ Test
# 内涵 ≝ {Test, Dashboard, V2}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestDashboardV2)}
# 功能 ⊢ {Test_Dashboard, Dashboard_V2, V2_Init}
# =============================================================================


from unittest.mock import MagicMock

import pytest

# Import dashboard v2 components
from organs.D_Monitoring.organs.dashboard_v2 import (
    AlertEngine,
    AlertRule,
    AlertSeverity,
    DashboardV2,
    MetricsCollector,
)


class TestMetricsCollector:
    """Tests for MetricsCollector."""

    def test_register_collector(self):
        collector = MetricsCollector()
        mock_collector = MagicMock(return_value={"test_metric": 42.0})

        collector.register_collector("D-Test", mock_collector)

        assert "D-Test" in collector._collectors

    def test_get_metric_empty(self):
        collector = MetricsCollector()
        result = collector.get_metric("nonexistent/path")
        assert result == []

    def test_get_latest_none(self):
        collector = MetricsCollector()
        result = collector.get_latest("nonexistent/path")
        assert result is None


class TestAlertEngine:
    """Tests for AlertEngine."""

    def test_register_rule(self):
        engine = AlertEngine()
        rule = AlertRule(
            rule_id="test-1",
            name="CPU High",
            metric_path="D-Execution/cpu",
            operator=">",
            threshold=80.0,
            severity=AlertSeverity.WARNING
        )

        engine.register_rule(rule)

        assert "test-1" in engine._rules

    def test_evaluate_triggered(self):
        engine = AlertEngine()
        rule = AlertRule(
            rule_id="test-1",
            name="CPU High",
            metric_path="D-Execution/cpu",
            operator=">",
            threshold=80.0,
            severity=AlertSeverity.WARNING
        )
        engine.register_rule(rule)

        alerts = engine.evaluate("D-Execution/cpu", 85.0)

        assert len(alerts) == 1
        assert alerts[0].severity == AlertSeverity.WARNING

    def test_evaluate_not_triggered(self):
        engine = AlertEngine()
        rule = AlertRule(
            rule_id="test-1",
            name="CPU High",
            metric_path="D-Execution/cpu",
            operator=">",
            threshold=80.0,
            severity=AlertSeverity.WARNING
        )
        engine.register_rule(rule)

        alerts = engine.evaluate("D-Execution/cpu", 75.0)

        assert len(alerts) == 0

    def test_evaluate_cooldown(self):
        engine = AlertEngine()
        rule = AlertRule(
            rule_id="test-1",
            name="CPU High",
            metric_path="D-Execution/cpu",
            operator=">",
            threshold=80.0,
            severity=AlertSeverity.WARNING,
            cooldown_seconds=300
        )
        engine.register_rule(rule)

        # First trigger
        alerts1 = engine.evaluate("D-Execution/cpu", 85.0)
        assert len(alerts1) == 1

        # Second trigger within cooldown - should be suppressed
        alerts2 = engine.evaluate("D-Execution/cpu", 90.0)
        assert len(alerts2) == 0

    def test_acknowledge_alert(self):
        engine = AlertEngine()
        rule = AlertRule(
            rule_id="test-1",
            name="CPU High",
            metric_path="D-Execution/cpu",
            operator=">",
            threshold=80.0,
            severity=AlertSeverity.WARNING
        )
        engine.register_rule(rule)

        alerts = engine.evaluate("D-Execution/cpu", 85.0)
        alert_id = alerts[0].alert_id

        result = engine.acknowledge_alert(alert_id)

        assert result is True
        assert len(engine.get_active_alerts()) == 0


class TestDashboardV2:
    """Tests for DashboardV2."""

    @pytest.mark.asyncio
    async def test_start_stop(self):
        dashboard = DashboardV2()

        # Start dashboard
        await dashboard.start()
        assert dashboard._running is True

        # Stop dashboard
        await dashboard.stop()
        assert dashboard._running is False

    def test_get_snapshot(self):
        dashboard = DashboardV2()

        snapshot = dashboard.get_snapshot()

        assert "timestamp" in snapshot
        assert "metrics" in snapshot
        assert "alerts" in snapshot
        assert "active_connections" in snapshot

    def test_websocket_registration(self):
        dashboard = DashboardV2()
        mock_ws = MagicMock()

        dashboard.register_websocket(mock_ws)
        assert len(dashboard._websockets) == 1

        dashboard.unregister_websocket(mock_ws)
        assert len(dashboard._websockets) == 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
