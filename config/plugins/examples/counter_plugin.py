"""
---
Type: Plugin
Status: ACTIVE
Version: 0.0.1
Owner: '@Forge'
Layer: L3
Domain: D-Execution
Summary: 'Counter plugin — atomic named counters with increment/decrement/reset'
Tags: [plugin, example, counter, utility]
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
from __future__ import annotations

import os
import sys
from collections import defaultdict
from typing import Any

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))

from organs.D_Execution.organs.plugin_base import BosPlugin


class CounterPlugin(BosPlugin):
    """Atomic named counters with increment, decrement, and reset."""

    plugin_id = "counter"
    plugin_version = "0.0.1"
    plugin_tags = ["utility", "example", "counter"]
    plugin_author = "Forge"
    plugin_description = "Named counters: increment, decrement, reset, snapshot."

    def _on_activate(self) -> None:
        self._counters: dict[str, int] = defaultdict(int)

    def increment(self, name: str, amount: int = 1) -> int:
        self._counters[name] += amount
        return self._counters[name]

    def decrement(self, name: str, amount: int = 1) -> int:
        self._counters[name] -= amount
        return self._counters[name]

    def reset(self, name: str) -> None:
        self._counters[name] = 0

    def reset_all(self) -> None:
        self._counters.clear()

    def get(self, name: str) -> int:
        return self._counters[name]

    def snapshot(self) -> dict[str, int]:
        return dict(self._counters)

    def names(self) -> list[str]:
        return list(self._counters.keys())

    def health_check(self) -> dict[str, Any]:
        base = super().health_check()
        if self.is_active:
            base["counter_count"] = len(self._counters)
            base["total_value"] = sum(self._counters.values())
        return base
