from __future__ import annotations

"""
---
Type: Domain Namespace
Status: ACTIVE
Version: 1.0.0
Authority: organs/D-Extension/AGENTS.md
Layer: L3
---
D-Extension -- 扩展生态器官 (Extension Ecosystem Organ)

此文件作为域级命名空间包的标记。D_Extension 通过子包和 adapters/ 提供
扩展加载、插件管理和市场API功能。

子包结构:
    organs/core/     -- 扩展接口、加载器、管理器、注册表存储
    organs/plugin/   -- 插件基类、注册表、Worker桥接
    organs/tool/     -- 工具定义
    adapters/        -- Claude Code 适配器

清理决策 (2026-05-28): 保留为命名空间包,不添加顶层导出。所有导入应通过子包进行。
"""
