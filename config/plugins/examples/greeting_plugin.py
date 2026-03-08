"""
---
Type: Plugin
Status: ACTIVE
Version: 0.0.1
Owner: '@Forge'
Layer: L3
Domain: D-Execution
Summary: 'Greeting plugin — welcome messages and salutations'
Tags: [plugin, example, utility, greeting]
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))

from organs.D_Execution.organs.plugin_base import BosPlugin


class GreetingPlugin(BosPlugin):
    """Simple hello/welcome plugin."""

    plugin_id = "greeting"
    plugin_version = "0.0.1"
    plugin_tags = ["utility", "example", "greeting"]
    plugin_author = "Forge"
    plugin_description = "Provides greeting and welcome messages."

    def _on_activate(self) -> None:
        self._greeting = self._config.get("greeting", "Hello")
        self._target = self._config.get("target", "World")

    def greet(self, name: str | None = None) -> str:
        target = name or self._target if hasattr(self, "_target") else "World"
        greeting = self._greeting if hasattr(self, "_greeting") else "Hello"
        return f"{greeting}, {target}!"

    def health_check(self) -> dict:
        base = super().health_check()
        base["features"] = ["greet"]
        return base
