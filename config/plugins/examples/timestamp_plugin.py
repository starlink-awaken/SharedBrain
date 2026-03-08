"""
---
Type: Plugin
Status: ACTIVE
Version: 0.0.1
Owner: '@Forge'
Layer: L3
Domain: D-Execution
Summary: 'Timestamp plugin — current time in multiple formats'
Tags: [plugin, example, utility, time]
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
from __future__ import annotations

import os
import sys
import time
from datetime import datetime, timezone

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))

from organs.D_Execution.organs.plugin_base import BosPlugin


class TimestampPlugin(BosPlugin):
    """Provides current timestamp in various formats."""

    plugin_id = "timestamp"
    plugin_version = "0.0.1"
    plugin_tags = ["utility", "example", "time"]
    plugin_author = "Forge"
    plugin_description = "Returns current timestamp in multiple formats."

    def now_iso(self) -> str:
        return datetime.now(timezone.utc).isoformat()

    def now_unix(self) -> float:
        return time.time()

    def now_human(self) -> str:
        return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

    def now_date(self) -> str:
        return datetime.now(timezone.utc).strftime("%Y-%m-%d")

    def health_check(self) -> dict:
        base = super().health_check()
        base["formats"] = ["iso", "unix", "human", "date"]
        return base
