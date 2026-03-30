# ---
# Type: Module
# Status: ACTIVE
# Layer: L3
# Domain: D-Execution
# ---
"""Facade: Lazy re-export from D-Extension plugin_base (Phase 3 migration)."""
from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from organs.D_Extension.organs.plugin.plugin_base import BosPlugin, PluginState


def __getattr__(name: str) -> Any:
    if name not in __all__:
        raise AttributeError(name)

    from organs.D_Extension.organs.plugin.plugin_base import BosPlugin, PluginState

    return {
        "BosPlugin": BosPlugin,
        "PluginState": PluginState,
    }[name]

__all__ = ["BosPlugin", "PluginState"]
