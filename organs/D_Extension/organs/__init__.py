from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: organs/D-Extension/AGENTS.md
Layer: L3
---
D_Extension 子器官命名空间。

包含市场API和插件评分引擎,以及三个子包:
    core/   -- 扩展接口、加载器、管理器
    plugin/ -- 插件基类、注册表、Worker桥接
    tool/   -- 工具定义

清理决策 (2026-05-28): 原为空 __init__.py。现导出顶层模块的公共类,
子包功能通过各自 __init__.py 暴露。
"""

from .market_api import InstallResult, MarketAPI, MarketExtension, SearchFilters, get_market_api
from .plugin_rating_engine import PluginRating, PluginRatingEngine, QualityScore, SecurityScore, get_rating_engine

__all__ = [
    # Market API
    "MarketAPI",
    "MarketExtension",
    "SearchFilters",
    "InstallResult",
    "get_market_api",
    # Plugin Rating
    "PluginRatingEngine",
    "PluginRating",
    "QualityScore",
    "SecurityScore",
    "get_rating_engine",
]
