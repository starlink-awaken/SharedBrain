from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: organs/D-Extension/AGENTS.md
Layer: L3
---
D_Extension 核心模块 -- 扩展加载与管理。

模块列表:
    extension_interface.py          -- UnifiedExtension, InstallContext
    extension_loader.py             -- ExtensionLoader, get_extension_loader
    extension_manager.py            -- ExtensionManager, get_extension_manager
    extension_registry_store.py     -- ExtensionRegistryStore
    extension_state_reader.py       -- ExtensionStateReader

清理决策 (2026-05-28): 原为空 __init__.py。现导出各模块主要公共类。
注意: ExtensionSource 在 extension_loader 和 extension_manager 中均有定义
      (不同实现),不在此层导出以避免歧义,需要时请直接从对应模块导入。
"""

from .extension_interface import InstallContext, UnifiedExtension
from .extension_loader import ExtensionLoader, LoadResult, get_extension_loader
from .extension_manager import (
    ExtensionManager,
    ExtensionState,
    InstalledExtension,
    InstallResult,
    UpdateResult,
    get_extension_manager,
)
from .extension_registry_store import ExtensionRegistryStore
from .extension_state_reader import ExtensionStateReader

__all__ = [
    # Extension Interface
    "UnifiedExtension",
    "InstallContext",
    # Extension Loader
    "ExtensionLoader",
    "LoadResult",
    "get_extension_loader",
    # Extension Manager
    "ExtensionManager",
    "ExtensionState",
    "InstalledExtension",
    "InstallResult",
    "UpdateResult",
    "get_extension_manager",
    # Registry
    "ExtensionRegistryStore",
    # State Reader
    "ExtensionStateReader",
]
