"""Facade: Re-export from D-Extension plugin_registry (Phase 3 migration)."""
from __future__ import annotations

from organs.D_Extension.organs.plugin.plugin_registry import (  # noqa: F401
    PluginRegistry,
)

__all__ = ["PluginRegistry"]
