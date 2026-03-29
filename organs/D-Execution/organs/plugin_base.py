# ---
# Type: Module
# Status: ACTIVE
# Layer: L3
# Domain: D-Execution
# ---
"""Facade: Re-export from D-Extension plugin_base (Phase 3 migration)."""
from __future__ import annotations

from organs.D_Extension.organs.plugin.plugin_base import BosPlugin, PluginState  # noqa: F401

__all__ = ["BosPlugin", "PluginState"]
