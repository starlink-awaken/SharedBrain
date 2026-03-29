"""
---
Type: Module
Layer: L3
Domain: Monitoring
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Summary: 'Prometheus metrics exporter for B-OS monitoring.'
---
"""

from __future__ import annotations

import logging
from typing import Any

_log = logging.getLogger(__name__)


class BOSMetricsCollector:
    """Simple metrics collector for B-OS.
    
    This is a lightweight implementation that can be extended
    to use prometheus_client for production deployments.
    """
    
    def __init__(self) -> None:
        self._counters: dict[str, int] = {}
        self._gauges: dict[str, float] = {}
        self._histograms: dict[str, list[float]] = {}
        _log.info("[BOSMetricsCollector] Initialized")
    
    def increment_counter(self, name: str, labels: dict[str, str] | None = None, value: int = 1) -> None:
        """Increment a counter metric."""
        key = f"{name}:{labels}" if labels else name
        self._counters[key] = self._counters.get(key, 0) + value
    
    def set_gauge(self, name: str, value: float, labels: dict[str, str] | None = None) -> None:
        """Set a gauge metric value."""
        key = f"{name}:{labels}" if labels else name
        self._gauges[key] = value
    
    def record_histogram(self, name: str, value: float, labels: dict[str, str] | None = None) -> None:
        """Record a histogram observation."""
        key = f"{name}:{labels}" if labels else name
        if key not in self._histograms:
            self._histograms[key] = []
        self._histograms[key].append(value)
    
    def get_metrics(self) -> dict[str, Any]:
        """Get all collected metrics."""
        histogram_stats = {}
        for key, values in self._histograms.items():
            if values:
                histogram_stats[key] = {
                    "count": len(values),
                    "sum": sum(values),
                    "avg": sum(values) / len(values),
                    "min": min(values),
                    "max": max(values),
                }
        
        return {
            "counters": self._counters.copy(),
            "gauges": self._gauges.copy(),
            "histograms": histogram_stats,
        }
    
    def export_prometheus_format(self) -> str:
        """Export metrics in Prometheus text format."""
        lines = []
        
        # Counters
        for key, value in self._counters.items():
            metric_name = key.replace(":", "_").replace(" ", "_")
            lines.append(f"# TYPE {metric_name} counter")
            lines.append(f"{metric_name} {value}")
        
        # Gauges
        for key, value in self._gauges.items():
            metric_name = key.replace(":", "_").replace(" ", "_")
            lines.append(f"# TYPE {metric_name} gauge")
            lines.append(f"{metric_name} {value}")
        
        # Histograms (simplified - just expose count and sum)
        for key, stats in histogram_stats.items():
            metric_name = key.replace(":", "_").replace(" ", "_")
            lines.append(f"# TYPE {metric_name} summary")
            lines.append(f"{metric_name}_count {stats['count']}")
            lines.append(f"{metric_name}_sum {stats['sum']}")
        
        return "\n".join(lines)


# Global collector instance
_metrics_collector: BOSMetricsCollector | None = None


def get_metrics_collector() -> BOSMetricsCollector:
    """Get global metrics collector instance."""
    global _metrics_collector
    if _metrics_collector is None:
        _metrics_collector = BOSMetricsCollector()
    return _metrics_collector
