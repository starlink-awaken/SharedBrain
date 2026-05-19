from __future__ import annotations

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
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Compatibility ≡ Module
# 内涵 ≝ {Compatibility}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Compatibility)}
# 功能 ⊢ {Init_Compatibility, Execute_Compatibility, Validate_Compatibility}
# =============================================================================


"""统一 URI 路由器

提供标准的 URI 路由功能。
"""

import logging
from collections.abc import Callable

from .parser import ParsedURI, URIParser
from .registry import RouteRegistry, Target

_log = logging.getLogger(__name__)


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
