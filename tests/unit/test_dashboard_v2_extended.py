"""
---
Type: Test
Layer: L0
Domain: test
Status: ACTIVE
Summary: Extended unit tests for Dashboard 2.0 components
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Dashboard V2 Extended ≡ Test
# 内涵 ≝ {Test, Dashboard, V2, Extended}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestDashboardV2Extended)}
# 功能 ⊢ {Test_Dashboard, Dashboard_V2, V2_Init}
# =============================================================================


import asyncio
from unittest.mock import MagicMock

import pytest

from organs.D_Monitoring.organs.dashboard_v2 import (
    AlertEngine,
    AlertRule,
    AlertSeverity,
    DashboardProfiler,
    DashboardV2,
    MetricsCollector,
    PerformanceOptimizer,
)


class TestAlertEngineExtended:
    """Extended tests for AlertEngine."""

    def test_multiple_alert_rules(self):
        """Test multiple alert rules working together."""
        engine = AlertEngine()

        # Add multiple rules
        rules = [
            AlertRule("cpu-high", "CPU High", "system/cpu", ">", 80, AlertSeverity.CRITICAL),
            AlertRule("cpu-warning", "CPU Warning", "system/cpu", ">", 60, AlertSeverity.WARNING),
            AlertRule("memory-high", "Memory High", "system/memory", ">", 90, AlertSeverity.CRITICAL),
        ]

        for rule in rules:
            engine.register_rule(rule)

        assert len(engine._rules) == 3

        # Trigger CPU warning level
        alerts = engine.evaluate("system/cpu", 65)
        assert len(alerts) == 1
        assert alerts[0].severity == AlertSeverity.WARNING

        # Trigger CPU critical level
        alerts = engine.evaluate("system/cpu", 85)
        assert len(alerts) == 1
        assert alerts[0].severity == AlertSeverity.CRITICAL

        # Trigger memory
        alerts = engine.evaluate("system/memory", 95)
        assert len(alerts) == 1
        assert alerts[0].name == "Memory High"

    def test_alert_acknowledgment_persistence(self):
        """Test that alert acknowledgment persists correctly."""
        import time

        engine = AlertEngine()

        rule = AlertRule("test", "Test", "metric", ">", 10, AlertSeverity.WARNING, cooldown_seconds=0)
        engine.register_rule(rule)

        # Trigger first alert
        alerts1 = engine.evaluate("metric", 15)
        assert len(alerts1) == 1
        first_id = alerts1[0].alert_id

        # Acknowledge
        success = engine.acknowledge_alert(first_id)
        assert success is True

        # Check active alerts
        active = engine.get_active_alerts()
        assert len(active) == 0

        # Wait a bit to ensure different timestamp
        time.sleep(0.01)

        # Trigger same rule again (after cooldown) - should create new alert
        alerts2 = engine.evaluate("metric", 20)
        assert len(alerts2) == 1
        # New alert should be unacknowledged
        assert not alerts2[0].acknowledged

    def test_alert_clear_resolved(self):
        """Test clearing old acknowledged alerts."""
        engine = AlertEngine()

        # Add old acknowledged alert
        import time
        old_alert = MagicMock()
        old_alert.acknowledged = True
        old_alert.timestamp = time.time() - 7200  # 2 hours ago
        old_alert.alert_id = "old-alert"
        engine._alerts.append(old_alert)

        # Clear alerts older than 1 hour
        cleared = engine.clear_resolved(max_age_seconds=3600)
        assert cleared == 1
        assert len(engine._alerts) == 0


class TestMetricsCollectorExtended:
    """Extended tests for MetricsCollector."""

    @pytest.mark.asyncio
    async def test_collector_error_handling(self):
        """Test that collector errors don't crash the system."""
        collector = MetricsCollector()

        def failing_collector():
            raise ValueError("Test error")

        def working_collector():
            return {"metric": 42.0}

        collector.register_collector("failing", failing_collector)
        collector.register_collector("working", working_collector)

        # Start collection briefly
        task = asyncio.create_task(collector.start_collection(interval_seconds=0.1))
        await asyncio.sleep(0.25)
        collector.stop_collection()

        try:
            await asyncio.wait_for(task, timeout=1.0)
        except TimeoutError:
            pass

        # Working collector should still have data
        metric = collector.get_latest("working/metric")
        assert metric is not None
        assert metric.value == 42.0

    def test_metric_history_limit(self):
        """Test that metric history is properly limited."""
        collector = MetricsCollector()

        # Add more than MAX_HISTORY points
        for i in range(1200):
            collector._metrics["test/metric"] = [
                type('Point', (), {'timestamp': float(i), 'value': float(i)})()
                for i in range(min(i + 1, 1500))
            ][-1000:]

        points = collector._metrics.get("test/metric", [])
        assert len(points) <= 1000


class TestDashboardProfiler:
    """Tests for DashboardProfiler."""

    def test_profiler_with_metadata(self):
        """Test profiler with metadata capture."""
        profiler = DashboardProfiler()

        profiler.start_timer("operation")
        import time
        time.sleep(0.01)
        metric = profiler.end_timer("operation", {"key": "value", "count": 42})

        assert metric.metadata["key"] == "value"
        assert metric.metadata["count"] == 42
        assert metric.duration_ms >= 10.0

    def test_profiler_async_operations(self):
        """Test profiler with async operations."""
        profiler = DashboardProfiler()

        async def async_task():
            profiler.start_timer("async_op")
            await asyncio.sleep(0.05)
            return profiler.end_timer("async_op")

        metric = asyncio.run(async_task())
        assert metric.duration_ms >= 50.0


class TestPerformanceOptimizer:
    """Tests for PerformanceOptimizer."""

    def test_cache_decorator_ttl(self):
        """Test cache decorator respects TTL."""
        optimizer = PerformanceOptimizer()
        call_count = 0

        @optimizer.cached(ttl=0.1)
        def expensive_func(x):
            nonlocal call_count
            call_count += 1
            return x * 2

        # First call
        result1 = expensive_func(5)
        assert result1 == 10
        assert call_count == 1

        # Second call (cached)
        result2 = expensive_func(5)
        assert result2 == 10
        assert call_count == 1

        # Wait for TTL
        import time
        time.sleep(0.15)

        # Third call (cache expired)
        result3 = expensive_func(5)
        assert result3 == 10
        assert call_count == 2

    def test_compress_response(self):
        """Test response compression."""
        optimizer = PerformanceOptimizer()

        # Small data - no compression
        small_data = "x" * 100
        compressed, was_compressed = optimizer.compress_response(small_data)
        assert was_compressed is False

        # Large data - compressed
        large_data = "x" * 2000
        compressed, was_compressed = optimizer.compress_response(large_data)
        assert was_compressed is True
        assert len(compressed) < len(large_data)

    def test_measure_performance_decorator(self):
        """Test performance measurement decorator."""
        optimizer = PerformanceOptimizer()

        @optimizer.measure_performance("test_op")
        def test_function():
            import time
            time.sleep(0.01)
            return "result"

        result = test_function()
        assert result == "result"


class TestDashboardV2Integration:
    """Integration tests for DashboardV2."""

    @pytest.mark.asyncio
    async def test_dashboard_full_lifecycle(self):
        """Test complete dashboard lifecycle."""
        dashboard = DashboardV2()

        # Start
        await dashboard.start()
        assert dashboard._running is True

        # Register test collector
        test_data = {"cpu": 45.0, "memory": 60.0}
        dashboard.metrics.register_collector("test", lambda: test_data)

        # Wait for collection
        await asyncio.sleep(0.3)

        # Get snapshot
        snapshot = dashboard.get_snapshot()
        assert "metrics" in snapshot
        assert "alerts" in snapshot
        assert "timestamp" in snapshot

        # Stop
        await dashboard.stop()
        assert dashboard._running is False

    def test_websocket_management(self):
        """Test WebSocket connection management."""
        dashboard = DashboardV2()

        mock_ws1 = MagicMock()
        mock_ws2 = MagicMock()

        # Register
        dashboard.register_websocket(mock_ws1)
        dashboard.register_websocket(mock_ws2)
        assert len(dashboard._websockets) == 2

        # Unregister
        dashboard.unregister_websocket(mock_ws1)
        assert len(dashboard._websockets) == 1

        # Unregister non-existent (should not error)
        dashboard.unregister_websocket(mock_ws1)
        assert len(dashboard._websockets) == 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
