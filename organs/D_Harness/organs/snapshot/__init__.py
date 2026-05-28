from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: organs/D-Harness/AGENTS.md
Layer: L3
---
D_Harness 快照管理模块。

模块列表:
    snapshot_manager.py -- OptimizedSnapshotManager, SnapshotInfo, StorageBackend

清理决策 (2026-05-28): 原为空 __init__.py。现导出快照管理公共类。
"""

from .snapshot_manager import OptimizedSnapshotManager, SnapshotInfo, StorageBackend

__all__ = [
    "OptimizedSnapshotManager",
    "SnapshotInfo",
    "StorageBackend",
]
