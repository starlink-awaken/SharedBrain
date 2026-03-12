"""
---
Type: Plugin
Status: ACTIVE
Version: 0.0.1
Owner: '@Forge'
Layer: L3
Domain: D-Execution
Summary: 'Scheduler plugin — register tasks to run at a defined interval'
Tags: [plugin, example, scheduler, async]
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
from __future__ import annotations

import os
import sys
import time
from collections.abc import Callable
from typing import Any

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))

from organs.D_Execution.organs.plugin_base import BosPlugin


class ScheduledTask:
    """A task registered with the scheduler."""

    def __init__(self, name: str, fn: Callable, interval: float) -> None:
        self.name = name
        self.fn = fn
        self.interval = interval
        self.last_run: float = 0.0
        self.run_count: int = 0
        self.last_error: str | None = None

    def is_due(self) -> bool:
        return time.time() - self.last_run >= self.interval

    def run(self) -> Any:
        result = self.fn()
        self.last_run = time.time()
        self.run_count += 1
        return result


class SchedulerPlugin(BosPlugin):
    """Simple task scheduler — register callables to run at a defined interval."""

    plugin_id = "scheduler"
    plugin_version = "0.0.1"
    plugin_tags = ["scheduler", "example", "async", "utility"]
    plugin_author = "Forge"
    plugin_description = "Register functions to be called at defined intervals."

    def _on_activate(self) -> None:
        self._tasks: dict[str, ScheduledTask] = {}

    def _on_deactivate(self) -> None:
        self._tasks.clear()

    def register_task(self, name: str, fn: Callable, interval: float) -> bool:
        """Register *fn* to run every *interval* seconds.

        Returns ``True`` if registered, ``False`` if name already taken.
        """
        if name in self._tasks:
            return False
        self._tasks[name] = ScheduledTask(name, fn, interval)
        return True

    def unregister_task(self, name: str) -> bool:
        return bool(self._tasks.pop(name, None))

    def tick(self) -> list[str]:
        """Run all due tasks. Returns names of tasks that ran."""
        ran = []
        for task in list(self._tasks.values()):
            if task.is_due():
                try:
                    task.run()
                    ran.append(task.name)
                except (subprocess.SubprocessError, OSError) as exc:
                    task.last_error = str(exc)
        return ran

    def task_names(self) -> list[str]:
        return list(self._tasks.keys())

    def task_status(self, name: str) -> dict | None:
        task = self._tasks.get(name)
        if task is None:
            return None
        return {
            "name": task.name,
            "interval": task.interval,
            "last_run": task.last_run,
            "run_count": task.run_count,
            "last_error": task.last_error,
        }

    def health_check(self) -> dict[str, Any]:
        base = super().health_check()
        if self.is_active:
            base["task_count"] = len(self._tasks)
            base["tasks"] = self.task_names()
        return base
