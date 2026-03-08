"""
---
Type: Plugin
Status: ACTIVE
Version: 0.0.1
Owner: '@Forge'
Layer: L3
Domain: D-Execution
Summary: 'Logger plugin — structured JSON-like log emission'
Tags: [plugin, example, logging, observability]
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
from __future__ import annotations

import logging
import os
import sys
import time
from typing import Any

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))

from organs.D_Execution.organs.plugin_base import BosPlugin

_LEVELS = {
    "debug": logging.DEBUG,
    "info": logging.INFO,
    "warning": logging.WARNING,
    "error": logging.ERROR,
    "critical": logging.CRITICAL,
}


class LoggerPlugin(BosPlugin):
    """Structured logging plugin with log history."""

    plugin_id = "logger"
    plugin_version = "0.0.1"
    plugin_tags = ["logging", "example", "observability"]
    plugin_author = "Forge"
    plugin_description = "Structured log emission with in-memory history."

    def _on_activate(self) -> None:
        self._history: list[dict[str, Any]] = []
        self._max_history: int = self._config.get("max_history", 500)
        self._default_level: str = self._config.get("default_level", "info")
        self._logger = logging.getLogger(f"bos.plugin.logger.{id(self)}")

    def log(self, message: str, level: str = "info", **context: Any) -> dict[str, Any]:
        """Emit a structured log entry."""
        level = level.lower()
        entry = {
            "timestamp": time.time(),
            "level": level,
            "message": message,
            "context": context,
        }
        self._history.append(entry)
        if len(self._history) > self._max_history:
            self._history.pop(0)

        log_level = _LEVELS.get(level, logging.INFO)
        self._logger.log(log_level, message, extra=context)
        return entry

    def info(self, message: str, **ctx: Any) -> dict:
        return self.log(message, "info", **ctx)

    def warning(self, message: str, **ctx: Any) -> dict:
        return self.log(message, "warning", **ctx)

    def error(self, message: str, **ctx: Any) -> dict:
        return self.log(message, "error", **ctx)

    def get_history(self, level: str | None = None) -> list[dict]:
        if level is None:
            return list(self._history)
        return [e for e in self._history if e["level"] == level.lower()]

    def clear_history(self) -> int:
        count = len(self._history)
        self._history.clear()
        return count

    def health_check(self) -> dict:
        base = super().health_check()
        if self.is_active:
            base["history_size"] = len(self._history)
            base["max_history"] = self._max_history
        return base
