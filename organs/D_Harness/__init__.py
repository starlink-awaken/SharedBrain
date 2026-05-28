from __future__ import annotations

"""
---
Type: Domain Namespace
Status: ACTIVE
Version: 1.0.0
Authority: organs/D-Harness/AGENTS.md
Layer: L3
---
D-Harness -- 工具与验证器官 (Harness & Validation Organ)

此文件作为域级命名空间包的标记。D_Harness 通过子包提供工具管理、
竞技场测试、快照和验证功能。

子包结构:
    organs/core/        -- 工具控制器、配置、日志、指标
    organs/arena/       -- 竞技场测试框架
    organs/snapshot/    -- 快照管理器
    organs/validation/  -- 模型校验、结晶引擎、输出重塑

清理决策 (2026-05-28): 保留为命名空间包,不添加顶层导出。所有导入应通过子包进行。
"""
