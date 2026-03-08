"""
---
Type: Plugin
Status: ACTIVE
Version: 0.0.1
Owner: '@Forge'
Layer: L3
Domain: D-Execution
Summary: 'Health plugin — reports system health status indicators'
Tags: [plugin, example, health, monitoring]
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
from __future__ import annotations

import os
import platform
import sys
import time
from typing import Any

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))

from organs.D_Execution.organs.plugin_base import BosPlugin


class HealthPlugin(BosPlugin):
    """Reports system health status and environment information."""

    plugin_id = "health"
    plugin_version = "0.0.1"
    plugin_tags = ["health", "monitoring", "example", "observability"]
    plugin_author = "Forge"
    plugin_description = "System health status: uptime, platform, memory availability."

    def _on_activate(self) -> None:
        self._started_at = time.time()
        self._checks: dict[str, bool] = {}

    def register_check(self, name: str, healthy: bool) -> None:
        """Register an external health indicator."""
        self._checks[name] = healthy

    def uptime(self) -> float:
        return time.time() - self._started_at

    def platform_info(self) -> dict[str, str]:
        return {
            "system": platform.system(),
            "python": platform.python_version(),
            "machine": platform.machine(),
        }

    def overall_status(self) -> str:
        """``"ok"`` if all checks pass, else ``"degraded"`` or ``"error"``."""
        if not self._checks:
            return "ok"
        if all(self._checks.values()):
            return "ok"
        if any(self._checks.values()):
            return "degraded"
        return "error"

    def report(self) -> dict[str, Any]:
        return {
            "status": self.overall_status(),
            "uptime_seconds": self.uptime(),
            "platform": self.platform_info(),
            "checks": dict(self._checks),
        }

    def health_check(self) -> dict[str, Any]:
        base = super().health_check()
        if self.is_active:
            base["overall"] = self.overall_status()
            base["uptime_seconds"] = self.uptime()
            base["check_count"] = len(self._checks)
        return base
