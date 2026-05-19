"""
---
Type: Test
Layer: L0
Domain: test
Status: ACTIVE
Summary: Performance benchmarks for Dashboard 2.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Dashboard Performance ≡ Test
# 内涵 ≝ {Test, Dashboard, Performance}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestDashboardPerformance)}
# 功能 ⊢ {Test_Dashboard, Dashboard_Performance, Performance_Init}
# =============================================================================


import asyncio
import time

import pytest

from organs.D_Monitoring.organs.dashboard_v2 import (
    DashboardProfiler,
    DashboardV2,
    PerformanceOptimizer,
)


class TestDashboardPerformance:
    """Performance tests for Dashboard 2.0."""

    @pytest.mark.asyncio
    async def test_dashboard_initialization_performance(self):
        """Dashboard should initialize in <100ms."""
        dashboard = DashboardV2()
        profiler = DashboardProfiler()

        profiler.start_timer("init")
        await dashboard.start()
        metric = profiler.end_timer("init")

        await dashboard.stop()

        # Should initialize in less than 100ms
        assert metric.duration_ms < 100.0, f"Init took {metric.duration_ms:.1f}ms"

    @pytest.mark.asyncio
    async def test_metrics_collection_performance(self):
        """Metrics collection should be efficient."""
        dashboard = DashboardV2()
        await dashboard.start()

        profiler = DashboardProfiler()

        # Profile metric collection
        profiler.start_timer("collection")
        await dashboard.metrics.start_collection(interval_seconds=0.1)
        await asyncio.sleep(0.3)  # Collect for 300ms
        dashboard.metrics.stop_collection()
        metric = profiler.end_timer("collection")

        await dashboard.stop()

        # Collection overhead should be minimal
        assert metric.duration_ms < 500.0, f"Collection took {metric.duration_ms:.1f}ms"

    @pytest.mark.asyncio
    async def test_snapshot_generation_performance(self):
        """Snapshot generation should be fast."""
        dashboard = DashboardV2()
        await dashboard.start()

        # Add some test data
        for i in range(100):
            dashboard.metrics._metrics[f"test/metric_{i}"] = [
                type('Point', (), {'timestamp': time.time(), 'value': float(i)})()
                for _ in range(10)
            ]

        profiler = DashboardProfiler()

        profiler.start_timer("snapshot")
        snapshot = dashboard.get_snapshot()
        metric = profiler.end_timer("snapshot")

        await dashboard.stop()

        # Snapshot should generate in <50ms
        assert metric.duration_ms < 50.0, f"Snapshot took {metric.duration_ms:.1f}ms"
        assert "metrics" in snapshot

    def test_metric_downsampling_performance(self):
        """Metric downsampling should be efficient."""
        optimizer = PerformanceOptimizer()

        # Create large dataset
        metrics = {
            f"metric_{i}": [{"t": j, "v": float(j)} for j in range(1000)]
            for i in range(10)
        }

        start = time.perf_counter()
        optimized = optimizer.optimize_metrics_data(metrics, max_points=50)
        duration = (time.perf_counter() - start) * 1000

        # Downsampling should be fast
        assert duration < 100.0, f"Downsampling took {duration:.1f}ms"

        # Result should be smaller
        for points in optimized.values():
            assert len(points) <= 60  # Allow some margin

    @pytest.mark.asyncio
    async def test_end_to_end_dashboard_load(self):
        """Complete dashboard load should be <1.5s."""
        dashboard = DashboardV2()
        DashboardProfiler()

        # Profile complete load sequence
        start = time.perf_counter()

        await dashboard.start()
        await asyncio.sleep(0.5)  # Let it collect some data
        snapshot = dashboard.get_snapshot()
        await dashboard.stop()

        total_duration = (time.perf_counter() - start) * 1000

        # Total load should be <1.5s
        assert total_duration < 1500.0, f"Total load took {total_duration:.1f}ms"
        assert "metrics" in snapshot
        assert "alerts" in snapshot


class TestDashboardProfiler:
    """Tests for DashboardProfiler."""

    def test_profiler_timing(self):
        """Profiler should accurately measure time."""
        profiler = DashboardProfiler()

        profiler.start_timer("test_op")
        time.sleep(0.01)  # 10ms
        metric = profiler.end_timer("test_op")

        assert metric.operation == "test_op"
        assert metric.duration_ms >= 10.0  # At least 10ms
        assert metric.duration_ms < 50.0   # But not too much

    def test_profiler_summary(self):
        """Profiler should generate accurate summary."""
        profiler = DashboardProfiler()

        # Record multiple operations
        for _i in range(5):
            profiler.start_timer("op1")
            time.sleep(0.001)
            profiler.end_timer("op1")

        summary = profiler.get_summary()

        assert "op1" in summary
        assert summary["op1"]["count"] == 5
        assert summary["op1"]["avg_ms"] > 0

    def test_slow_operations_detection(self):
        """Profiler should detect slow operations."""
        profiler = DashboardProfiler()

        # Fast operation
        profiler.start_timer("fast")
        time.sleep(0.001)
        profiler.end_timer("fast")

        # Slow operation
        profiler.start_timer("slow")
        time.sleep(0.1)  # 100ms
        profiler.end_timer("slow")

        slow_ops = profiler.get_slow_operations(threshold_ms=50.0)

        assert len(slow_ops) == 1
        assert slow_ops[0].operation == "slow"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
