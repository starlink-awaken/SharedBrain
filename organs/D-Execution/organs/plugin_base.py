"""Facade: Re-export from D-Extension plugin_base (Phase 3 migration)."""
from __future__ import annotations

from organs.D_Extension.organs.plugin.plugin_base import (  # noqa: F401
    BosPlugin,
    PluginState,
)

__all__ = ["BosPlugin", "PluginState"]
