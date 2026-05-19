"""
---
Type: Test
Layer: L0
Domain: test
Status: ACTIVE
Summary: Integration tests for Dashboard V2
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Dashboard V2 Integration ≡ Test
# 内涵 ≝ {Test, Dashboard, V2, Integration}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestDashboardV2Integration)}
# 功能 ⊢ {Test_Dashboard, Dashboard_V2, V2_Init}
# =============================================================================


import asyncio

import pytest

from organs.D_Monitoring.organs.dashboard_v2 import (
    AlertRule,
    AlertSeverity,
    ContinuitySnapshotIntegration,
    DashboardFrontend,
    DashboardV2,
    PerformanceOptimizer,
    WebDashboardIntegration,
)


@pytest.fixture
async def dashboard():
    """Create and start a DashboardV2 instance."""
    d = DashboardV2()
    await d.start()
    yield d
    await d.stop()


@pytest.fixture
def integration():
    """Create a WebDashboardIntegration instance."""
    return WebDashboardIntegration()


class TestDashboardV2Integration:
    """Integration tests for Dashboard V2."""

    @pytest.mark.asyncio
    async def test_full_lifecycle(self):
        """Test dashboard full lifecycle."""
        dashboard = DashboardV2()

        # Start
        await dashboard.start()
        assert dashboard._running is True

        # Get snapshot
        snapshot = dashboard.get_snapshot()
        assert "timestamp" in snapshot
        assert "metrics" in snapshot
        assert "alerts" in snapshot

        # Stop
        await dashboard.stop()
        assert dashboard._running is False

    @pytest.mark.asyncio
    async def test_alert_triggering(self):
        """Test alert triggering and evaluation."""
        dashboard = DashboardV2()

        # Register a test alert rule
        rule = AlertRule(
            rule_id="test-cpu",
            name="CPU High",
            metric_path="test/cpu",
            operator=">",
            threshold=80.0,
            severity=AlertSeverity.WARNING,
            cooldown_seconds=0  # No cooldown for test
        )
        dashboard.alerts.register_rule(rule)

        # Simulate metric collection
        dashboard.alerts.evaluate("test/cpu", 85.0)

        # Check alert was triggered
        active_alerts = dashboard.alerts.get_active_alerts()
        assert len(active_alerts) == 1
        assert active_alerts[0].name == "CPU High"

        # Acknowledge alert
        dashboard.alerts.acknowledge_alert(active_alerts[0].alert_id)

        # Check no more active alerts
        active_alerts = dashboard.alerts.get_active_alerts()
        assert len(active_alerts) == 0

    @pytest.mark.asyncio
    async def test_metrics_collection(self):
        """Test metrics collection flow."""
        dashboard = DashboardV2()

        # Register test collector
        collected = []
        def test_collector():
            collected.append(1)
            return {"metric1": 42.0}

        dashboard.metrics.register_collector("test-organ", test_collector)

        # Start collection for a short time
        collection_task = asyncio.create_task(
            dashboard.metrics.start_collection(interval_seconds=0.1)
        )

        await asyncio.sleep(0.25)  # Wait for ~2 collections
        dashboard.metrics.stop_collection()

        try:
            await asyncio.wait_for(collection_task, timeout=1.0)
        except TimeoutError:
            pass

        # Verify collector was called
        assert len(collected) >= 1

        # Verify metrics were stored
        metric = dashboard.metrics.get_latest("test-organ/metric1")
        assert metric is not None
        assert metric.value == 42.0


class TestContinuityIntegration:
    """Tests for ContinuitySnapshotIntegration."""

    def test_snapshot_capture_and_retrieve(self):
        """Test snapshot capture and retrieval."""
        integration = ContinuitySnapshotIntegration()

        # Capture snapshot
        snapshot_id = integration.capture_snapshot(
            session_id="test-session",
            tags=["test", "integration"],
            description="Test snapshot"
        )

        assert snapshot_id is not None
        assert snapshot_id.startswith("snap-")

        # Retrieve snapshot
        snapshot = integration.get_snapshot(snapshot_id)
        assert snapshot is not None
        assert snapshot["_metadata"]["session_id"] == "test-session"
        assert "test" in snapshot["_metadata"]["tags"]

    def test_snapshot_comparison(self):
        """Test snapshot comparison."""
        integration = ContinuitySnapshotIntegration()

        # Capture two snapshots
        snap1 = integration.capture_snapshot(description="First")
        snap2 = integration.capture_snapshot(description="Second")

        # Compare
        diff = integration.compare_snapshots(snap1, snap2)

        assert "snapshot_1" in diff
        assert "snapshot_2" in diff
        assert "metric_differences" in diff

    def test_snapshot_listing(self):
        """Test snapshot listing with filters."""
        import time
        integration = ContinuitySnapshotIntegration()

        # Create snapshots with different tags (add delay to ensure unique IDs)
        integration.capture_snapshot(tags=["tag-a"])
        time.sleep(0.01)
        integration.capture_snapshot(tags=["tag-b"])
        time.sleep(0.01)
        integration.capture_snapshot(tags=["tag-a", "tag-b"])

        # List all
        all_snaps = integration.list_snapshots()
        assert len(all_snaps) == 3

        # Filter by tag
        tag_a_snaps = integration.list_snapshots(tags=["tag-a"])
        assert len(tag_a_snaps) == 2


class TestPerformanceOptimizer:
    """Tests for PerformanceOptimizer."""

    def test_cache_decorator(self):
        """Test caching decorator."""
        optimizer = PerformanceOptimizer()
        call_count = 0

        @optimizer.cached(ttl=1.0)
        def expensive_function(x):
            nonlocal call_count
            call_count += 1
            return x * 2

        # First call
        result1 = expensive_function(5)
        assert result1 == 10
        assert call_count == 1

        # Second call with same args - should use cache
        result2 = expensive_function(5)
        assert result2 == 10
        assert call_count == 1  # Not called again

        # Different args - new call
        result3 = expensive_function(10)
        assert result3 == 20
        assert call_count == 2

    def test_metric_downsampling(self):
        """Test metric data downsampling."""
        optimizer = PerformanceOptimizer()

        # Create large metric dataset
        metrics = {
            "test/metric": [{"t": i, "v": float(i)} for i in range(1000)]
        }

        # Downsample to 100 points (allow small margin for algorithm)
        optimized = optimizer.optimize_metrics_data(metrics, max_points=100)

        # Adaptive sampling may produce slightly more than max_points due to recent points
        assert len(optimized["test/metric"]) <= 110

    def test_compression(self):
        """Test response compression."""
        optimizer = PerformanceOptimizer()

        # Small response - no compression
        small_data = "x" * 100
        compressed, was_compressed = optimizer.compress_response(small_data)
        assert was_compressed is False

        # Large response - compressed
        large_data = "x" * 2000
        compressed, was_compressed = optimizer.compress_response(large_data)
        assert was_compressed is True
        assert len(compressed) < len(large_data)


class TestDashboardFrontend:
    """Tests for DashboardFrontend."""

    def test_html_generation(self):
        """Test HTML page generation."""
        frontend = DashboardFrontend()

        html = frontend.get_dashboard_html()

        assert "<!DOCTYPE html>" in html
        assert "Dashboard 2.0" in html
        assert "WebSocket" in html
        assert "metrics-grid" in html

    def test_css_included(self):
        """Test CSS is embedded in HTML."""
        frontend = DashboardFrontend()
        html = frontend.get_dashboard_html()

        assert "<style>" in html
        assert "dashboard" in html
        assert "metrics-grid" in html

    def test_js_included(self):
        """Test JavaScript is embedded in HTML."""
        frontend = DashboardFrontend()
        html = frontend.get_dashboard_html()

        assert "<script>" in html
        assert "DashboardClient" in html
        assert "WebSocket" in html


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
