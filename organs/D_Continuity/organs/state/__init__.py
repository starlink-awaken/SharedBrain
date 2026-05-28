from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: organs/D-Continuity/AGENTS.md
Layer: L3
---
D_Continuity 原子状态管理模块。

模块列表:
    atomic_state_manager.py -- AtomicStateManager, TransactionStatus, Transaction

清理决策 (2026-05-28): 原为空 __init__.py。现导出原子状态管理公共类。
内部实现类 (_SQLiteRoleStateStorage, _SQLiteAtomicStateManager) 不纳入公共导出。
"""

from .atomic_state_manager import AtomicStateManager, Transaction, TransactionStatus, create_atomic_manager

__all__ = [
    "AtomicStateManager",
    "Transaction",
    "TransactionStatus",
    "create_atomic_manager",
]
