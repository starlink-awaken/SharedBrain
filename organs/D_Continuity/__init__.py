from __future__ import annotations

"""
---
Type: Domain Namespace
Status: ACTIVE
Version: 1.0.0
Authority: organs/D-Continuity/AGENTS.md
Layer: L3
---
D-Continuity -- 会话连续性器官 (Session Continuity Organ)

此文件作为域级命名空间包的标记。D_Continuity 通过子包提供领域功能，
本体层级不直接包含可导出的模块。

子包结构:
    organs/continuity/  -- 冲突解决、上下文迁移、交接编排
    organs/state/       -- 原子状态管理
    organs/session/     -- 会话存储、同步、语音队列

清理决策 (2026-05-28): 保留为命名空间包,不添加顶层导出。所有导入应通过子包进行。
"""
