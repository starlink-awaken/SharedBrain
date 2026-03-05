"""
---
Type: Kernel
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for compatibility.py'
Tags:
- auto-metadata
---
"""

"""向后兼容配置

为旧版 URI Router 接口提供适配层，确保平滑迁移。
"""

import warnings
from collections.abc import Callable
from functools import wraps

from .parser import ParsedURI, URIParser
from .registry import RouteRegistry, Target
import logging

_log = logging.getLogger(__name__)
# 兼容性配置
COMPATIBILITY_CONFIG = {


# 兼容性配置
COMPATIBILITY_CONFIG = {
    "enable_legacy_mode": True,  # 启用旧版接口
    "deprecation_warnings": True,  # 显示弃用警告
    "migration_deadline": "2026-04-04",  # 迁移截止日期
    # 旧版前缀支持
    "legacy_prefixes": {"bos:/": "bos://", "sharedbrain://": "bos://"},
    # 接口别名
    "method_aliases": {
        "resolve_uri": "resolve",
        "register_route": "register",
        "unregister_route": "unregister",
    },
}


def deprecated(func):
    """弃用装饰器"""

    @wraps(func)
    def wrapper(*args, **kwargs):
        if COMPATIBILITY_CONFIG["deprecation_warnings"]:
            warnings.warn(
                f"{func.__name__} is deprecated, will be removed after {COMPATIBILITY_CONFIG['migration_deadline']}",
                DeprecationWarning,
                stacklevel=2,
            )
        return func(*args, **kwargs)

    return wrapper


class LegacyRouterAdapter:
    """
    向后兼容适配器

    将旧版 URIRouter 接口适配到新接口
    """

    def __init__(self):
        self.parser = URIParser()
        self.registry = RouteRegistry()

    @deprecated
    def resolve_uri(self, uri: str) -> str | None:
        """兼容旧版 resolve_uri 接口"""
        target = self.registry.resolve(uri)
        return target.identifier if target else None

    @deprecated
    def register_route(self, pattern: str, target_id: str, handler: Callable = None) -> bool:
        """兼容旧版 register_route 接口"""
        return self.registry.register(pattern, target_id, handler)

    @deprecated
    def unregister_route(self, pattern: str) -> bool:
        """兼容旧版 unregister_route 接口"""
        return self.registry.unregister(pattern)

    # 新接口代理
    def resolve(self, uri: str) -> Target | None:
        """解析 URI 到目标处理器"""
        return self.registry.resolve(uri)

    def register(self, pattern: str, target: str, handler: Callable = None) -> bool:
        """注册路由"""
        return self.registry.register(pattern, target, handler)

    def unregister(self, pattern: str) -> bool:
        """注销路由"""
        return self.registry.unregister(pattern)


class UnifiedURIRouter:
    """
    统一 URI 路由器 - 组合解析器和注册表

    这是推荐使用的统一接口
    """

    def __init__(self, schema_path: str | None = None):
        self.parser = URIParser(schema_path)
        self.registry = RouteRegistry()

    def resolve(self, uri: str) -> Target | None:
        """
        解析 URI 并返回目标处理器

        Args:
            uri: BOS-URI 字符串

        Returns:
            Target: 目标处理器，未找到返回 None
        """
        # 先验证 URI
        result = self.parser.validate(uri)
        if not result.is_valid:
            raise ValueError(f"Invalid URI: {result.errors}")

        # 解析并路由
        return self.registry.resolve(uri)

    def register(self, pattern: str, target: str, handler: Callable | None = None) -> bool:
        """注册路由"""
        return self.registry.register(pattern, target, handler)

    def unregister(self, pattern: str) -> bool:
        """注销路由"""
        return self.registry.unregister(pattern)

    def parse(self, uri: str) -> ParsedURI:
        """解析 URI"""
        return self.parser.parse(uri)

    def validate(self, uri: str) -> tuple[bool, list[str]]:
        """验证 URI"""
        result = self.parser.validate(uri)
        return result.is_valid, result.errors

    def detect_conflicts(self) -> list:
        """检测路由冲突"""
        return self.registry.detect_conflicts()

    def list_routes(self) -> list:
        """列出所有路由"""
        return self.registry.list_routes()


# 默认路由器实例
_default_router: UnifiedURIRouter | None = None


def get_router() -> UnifiedURIRouter:
    """获取默认路由器实例"""
    global _default_router
    if _default_router is None:
        _default_router = UnifiedURIRouter()
    return _default_router


def reset_router():
    """重置路由器实例（用于测试）"""
    global _default_router
    _default_router = None
