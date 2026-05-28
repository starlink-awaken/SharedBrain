from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: organs/D-Continuity/AGENTS.md
Layer: L3
---
D_Continuity 子器官命名空间。

包含 uri_registrar.py (路由注册器) 以及三个子包:
    continuity/ -- 冲突解决、上下文迁移、交接编排
    state/      -- 原子状态管理器
    session/    -- 会话存储、同步、语音队列

清理决策 (2026-05-28): 原为空 __init__.py。现导出 URI 注册相关符号,
其余功能通过子包导入。
"""

from .uri_registrar import ContinuityOwnershipBoundary, register_continuity_routes

__all__ = [
    "ContinuityOwnershipBoundary",
    "register_continuity_routes",
]
