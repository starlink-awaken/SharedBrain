from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: organs/D-Continuity/AGENTS.md
Layer: L3
---
D_Continuity 连续性模块 -- 冲突解决、上下文迁移、交接编排。

模块列表:
    conflict_resolution.py  -- ConflictResolution
    conflict_resolver.py    -- DeterministicConflictResolver
    context_migration.py    -- ContextMigration
    handover_log.py         -- HandoverLog
    transfer_orchestrator.py -- TransferOrchestrator, TransferTask, TransferResult

清理决策 (2026-05-28): 原为空 __init__.py。现导出各模块主要公共类。
"""

from .conflict_resolution import ConflictResolution
from .conflict_resolver import DeterministicConflictResolver
from .context_migration import ContextMigration
from .handover_log import HandoverLog
from .transfer_orchestrator import TransferOrchestrator, TransferResult, TransferTask

__all__ = [
    "ConflictResolution",
    "DeterministicConflictResolver",
    "ContextMigration",
    "HandoverLog",
    "TransferOrchestrator",
    "TransferTask",
    "TransferResult",
]
