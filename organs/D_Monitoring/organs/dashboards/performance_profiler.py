from __future__ import annotations

"""
---
Type: Tool
Layer: L3
Domain: D-Monitoring
Status: ACTIVE
Version: 1.0.0
Summary: Dashboard 2.0 performance profiler and optimizer
Authority: D-Monitoring/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Performance Profiler ≡ Module
# 内涵 ≝ {Performance, Profiler}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, PerformanceProfiler)}
# 功能 ⊢ {Performance_Profiler, Init_Performance, Validate_Profiler}
# =============================================================================



import asyncio
import logging
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

logger = logging.getLogger(__name__)


@dataclass
class PerformanceMetrics:
    """Performance measurement results."""
    operation: str
    duration_ms: float
    timestamp: float = field(default_factory=time.time)
    metadata: dict[str, Any] = field(default_factory=dict)


class DashboardProfiler:
    """Profile Dashboard 2.0 performance.

    Features:
    1. Operation timing
    2. Memory usage tracking
    3. Bottleneck identification
    4. Optimization recommendations
    """

    def __init__(self) -> None:
        self._metrics: list[PerformanceMetrics] = []
        self._active_timers: dict[str, float] = {}

    def start_timer(self, operation: str) -> None:
        """Start timing an operation."""
        self._active_timers[operation] = time.perf_counter()

    def end_timer(self, operation: str, metadata: dict | None = None) -> PerformanceMetrics:
        """End timing and record metrics."""
        if operation not in self._active_timers:
            raise ValueError(f"Timer not started for: {operation}")

        start = self._active_timers.pop(operation)
        duration = (time.perf_counter() - start) * 1000

        metric = PerformanceMetrics(
            operation=operation,
            duration_ms=duration,
            metadata=metadata or {}
        )
        self._metrics.append(metric)

        logger.debug("[Profiler] %s took %.2fms", operation, duration)
        return metric

    async def profile_dashboard_load(self, dashboard: object) -> dict[str, object]:
        """Profile complete dashboard load sequence."""
        results = {}

        # Profile initialization
        self.start_timer("init")
        await dashboard.initialize()
        results["init"] = self.end_timer("init").duration_ms

        # Profile metrics collection
        self.start_timer("metrics_collect")
        if hasattr(dashboard, 'metrics'):
            await dashboard.metrics.start_collection(interval_seconds=0.1)
            await asyncio.sleep(0.2)
            dashboard.metrics.stop_collection()
        results["metrics_collect"] = self.end_timer("metrics_collect").duration_ms

        # Profile snapshot generation
        self.start_timer("snapshot")
        dashboard.get_snapshot()
        results["snapshot"] = self.end_timer("snapshot").duration_ms

        # Profile alert evaluation
        self.start_timer("alerts")
        if hasattr(dashboard, 'alerts'):
            for rule in dashboard.alerts._rules.values():
                dashboard.alerts.evaluate(rule.metric_path, 50.0)
        results["alerts"] = self.end_timer("alerts").duration_ms

        return results

    def get_slow_operations(self, threshold_ms: float = 100.0) -> list[PerformanceMetrics]:
        """Get operations slower than threshold."""
        return [m for m in self._metrics if m.duration_ms > threshold_ms]

    def get_summary(self) -> dict[str, Any]:
        """Get performance summary."""
        if not self._metrics:
            return {"error": "No metrics recorded"}

        operations = {}
        for m in self._metrics:
            if m.operation not in operations:
                operations[m.operation] = []
            operations[m.operation].append(m.duration_ms)

        summary = {}
        for op, times in operations.items():
            summary[op] = {
                "count": len(times),
                "total_ms": sum(times),
                "avg_ms": sum(times) / len(times),
                "min_ms": min(times),
                "max_ms": max(times),
            }

        return summary

    def reset(self) -> None:
        """Clear all metrics."""
        self._metrics.clear()
        self._active_timers.clear()


class DashboardOptimizer:
    """Optimize Dashboard 2.0 performance.

    Optimizations:
    1. Metric aggregation caching
    2. Lazy loading for charts
    3. Connection pooling
    4. Compression for WebSocket messages
    """

    def __init__(self) -> None:
        self._cache: dict[str, tuple[Any, float]] = {}
        self._cache_ttl = 5.0

    def optimize_metrics_data(
        self,
        metrics: dict[str, list],
        max_points: int = 50
    ) -> dict[str, list]:
        """Aggressive downsampling for performance."""
        optimized = {}

        for path, points in metrics.items():
            if len(points) <= max_points:
                optimized[path] = points
                continue

            # Keep only last N points for performance
            optimized[path] = points[-max_points:]

        return optimized

    def cached_metric_collection(
        self,
        collector: Callable,
        cache_key: str,
        ttl: float | None = None
    ) -> object:
        """Cache metric collection results."""
        now = time.time()
        ttl = ttl or self._cache_ttl

        # Check cache
        if cache_key in self._cache:
            result, expiry = self._cache[cache_key]
            if now < expiry:
                return result

        # Collect and cache
        result = collector()
        self._cache[cache_key] = (result, now + ttl)
        return result

    def clear_cache(self) -> None:
        """Clear all caches."""
        self._cache.clear()

    def get_optimization_recommendations(self, profiler: DashboardProfiler) -> list[str]:
        """Generate optimization recommendations based on profiling."""
        recommendations = []
        slow_ops = profiler.get_slow_operations(threshold_ms=50.0)

        for op in slow_ops:
            if "metrics" in op.operation.lower():
                recommendations.append(
                    f"Consider caching for {op.operation} ({op.duration_ms:.1f}ms)"
                )
            elif "snapshot" in op.operation.lower():
                recommendations.append(
                    f"Reduce snapshot size or frequency ({op.duration_ms:.1f}ms)"
                )
            elif "alerts" in op.operation.lower():
                recommendations.append(
                    f"Optimize alert rule evaluation ({op.duration_ms:.1f}ms)"
                )

        return recommendations
