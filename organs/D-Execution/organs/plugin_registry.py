# ---
# Type: Module
# Status: ACTIVE
# Layer: L3
# Domain: D-Execution
# ---
"""Facade: Re-export from D-Extension plugin_registry (Phase 3 migration)."""
from __future__ import annotations

from organs.D_Extension.organs.plugin.plugin_registry import PluginRegistry  # noqa: F401

__all__ = ["PluginRegistry"]
