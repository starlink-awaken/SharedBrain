# ---
# Type: Module
# Status: ACTIVE
# Layer: L3
# Domain: D-Execution
# ---
"""Facade: Lazy re-export from D-Extension plugin_registry (Phase 3 migration)."""
from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from organs.D_Extension.organs.plugin.plugin_registry import PluginRegistry


def __getattr__(name: str) -> Any:
    if name != "PluginRegistry":
        raise AttributeError(name)

    from organs.D_Extension.organs.plugin.plugin_registry import PluginRegistry

    return PluginRegistry

__all__ = ["PluginRegistry"]
