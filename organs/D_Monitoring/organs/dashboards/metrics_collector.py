from __future__ import annotations

"""
---
Type: Organ
Layer: L3
Domain: D-Monitoring
Status: ACTIVE
Version: 2.0.0
Summary: Metrics collection from all organs with real-time streaming
Authority: D-Monitoring/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Metrics Collector ≡ Module
# 内涵 ≝ {Metrics, Collector}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, MetricsCollector)}
# 功能 ⊢ {Metrics_Collector, Init_Metrics, Validate_Collector}
# =============================================================================



import asyncio
import inspect
import logging
import time
from collections.abc import Callable
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


@dataclass
class MetricPoint:
    """Single metric data point."""
    timestamp: float
    value: float
    labels: dict[str, str] = field(default_factory=dict)


class MetricsCollector:
    """Collect and aggregate metrics from all organs."""

    MAX_HISTORY = 1000

    def __init__(self) -> None:
        self._metrics: dict[str, list[MetricPoint]] = {}
        self._collectors: dict[str, Callable] = {}
        self._running = False

    def register_collector(self, organ_name: str, collector: Callable) -> None:
        """Register a metric collector for an organ."""
        self._collectors[organ_name] = collector
        logger.info("[Metrics] Registered collector for %s", organ_name)

    async def start_collection(self, interval_seconds: float = 5.0) -> None:
        """Start continuous metric collection."""
        self._running = True
        logger.info("[Metrics] Collection started (interval=%.1fs)", interval_seconds)

        while self._running:
            for organ_name, collector in self._collectors.items():
                try:
                    if inspect.iscoroutinefunction(collector):
                        metrics = await collector()
                    else:
                        metrics = collector()

                    for metric_name, value in metrics.items():
                        key = f"{organ_name}/{metric_name}"
                        if key not in self._metrics:
                            self._metrics[key] = []

                        self._metrics[key].append(MetricPoint(
                            timestamp=time.time(),
                            value=float(value),
                            labels={"organ": organ_name}
                        ))

                        # Keep only last N points
                        if len(self._metrics[key]) > self.MAX_HISTORY:
                            self._metrics[key] = self._metrics[key][-self.MAX_HISTORY:]

                except (AttributeError, KeyError, ValueError, TypeError) as e:
                    logger.error("[Metrics] Collection failed for %s: %s", organ_name, str(e))

            await asyncio.sleep(interval_seconds)

    def stop_collection(self) -> None:
        """Stop metric collection."""
        self._running = False
        logger.info("[Metrics] Collection stopped")

    def get_metric(self, path: str, limit: int = 100) -> list[MetricPoint]:
        """Get metric history by path."""
        return self._metrics.get(path, [])[-limit:]

    def get_all_metrics(self) -> dict[str, list[MetricPoint]]:
        """Get all collected metrics."""
        return self._metrics.copy()

    def get_latest(self, path: str) -> MetricPoint | None:
        """Get latest metric value for a path."""
        points = self._metrics.get(path, [])
        return points[-1] if points else None
