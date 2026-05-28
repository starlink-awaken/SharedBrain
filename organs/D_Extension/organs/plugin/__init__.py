from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: organs/D-Extension/AGENTS.md
Layer: L3
---
D_Extension 插件模块 -- 插件基类与注册。

模块列表:
    plugin_base.py          -- BosPlugin, PluginState
    plugin_registry.py      -- PluginRegistry, RegistryEntry
    plugin_worker_bridge.py -- PluginRegistryBridge, PluginWorkerAdapter

清理决策 (2026-05-28): 原为空 __init__.py。现导出 plugin_base 和 plugin_registry。
plugin_worker_bridge 依赖 core.extension_interface,不在此层导出以避免循环导入,
需要时请直接从 plugin_worker_bridge 导入。
"""

from .plugin_base import BosPlugin, PluginState
from .plugin_registry import PluginRegistry, RegistryEntry

__all__ = [
    # Plugin Base
    "BosPlugin",
    "PluginState",
    # Plugin Registry
    "PluginRegistry",
    "RegistryEntry",
    # Note: PluginRegistryBridge, PluginWorkerAdapter NOT exported here
    # due to circular import with organs.D_Extension.organs.core.
    # Import directly: from organs.D_Extension.organs.plugin.plugin_worker_bridge import ...
]
