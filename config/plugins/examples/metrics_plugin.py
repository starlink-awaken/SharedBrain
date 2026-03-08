"""
---
Type: Plugin
Status: ACTIVE
Version: 0.0.1
Owner: '@Forge'
Layer: L3
Domain: D-Execution
Summary: 'Metrics plugin — collects and reports simple counters/gauges'
Tags: [plugin, example, monitoring, metrics]
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
from __future__ import annotations

import os
import sys
import time
from collections import defaultdict

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))

from organs.D_Execution.organs.plugin_base import BosPlugin


class MetricsPlugin(BosPlugin):
    """Collects and reports simple runtime metrics."""

    plugin_id = "metrics"
    plugin_version = "0.0.1"
    plugin_tags = ["monitoring", "example", "metrics"]
    plugin_author = "Forge"
    plugin_description = "Lightweight counter/gauge metrics collection."

    def _on_activate(self) -> None:
        self._counters: dict[str, float] = defaultdict(float)
        self._gauges: dict[str, float] = {}
        self._started_at = time.time()

    def increment(self, name: str, value: float = 1.0) -> float:
        self._counters[name] += value
        return self._counters[name]

    def set_gauge(self, name: str, value: float) -> None:
        self._gauges[name] = value

    def report(self) -> dict:
        return {
            "counters": dict(self._counters),
            "gauges": dict(self._gauges),
            "uptime_seconds": time.time() - self._started_at,
        }

    def reset(self) -> None:
        self._counters.clear()
        self._gauges.clear()

    def health_check(self) -> dict:
        base = super().health_check()
        if self.is_active:
            base["counter_count"] = len(self._counters)
            base["gauge_count"] = len(self._gauges)
        return base
