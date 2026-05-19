from __future__ import annotations

"""
---
Type: Kernel
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for registry.py'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Registry ≡ Module
# 内涵 ≝ {Registry}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Registry)}
# 功能 ⊢ {Init_Registry, Execute_Registry, Validate_Registry}
# =============================================================================


"""RouteRegistry - 统一路由注册表"""

import logging
import re
from abc import ABC, abstractmethod
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime
from threading import RLock

from .exceptions import RouteConflictError

_log = logging.getLogger(__name__)


@dataclass
class RouteEntry:
    """路由条目"""

    pattern: str
    target: str
    handler: Callable | None
    metadata: dict = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    hit_count: int = 0

    def to_dict(self) -> dict:
        return {
            "pattern": self.pattern,
            "target": self.target,
            "metadata": self.metadata,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "hit_count": self.hit_count,
        }


@dataclass
class Conflict:
    """路由冲突信息"""

    pattern1: str
    pattern2: str
    conflict_type: str  # 'exact_duplicate', 'overlap', 'shadow'
    severity: str  # 'error', 'warning'
    description: str


class Target:
    """目标处理器信息"""

    def __init__(self, identifier: str, handler: Callable | None, metadata: dict | None = None):
        self.identifier = identifier
        self.handler = handler
        self.metadata = metadata or {}

    def __repr__(self):
        return f"Target({self.identifier})"


class IRouteRegistry(ABC):
    """路由注册表接口"""

    @abstractmethod
    def register(self, pattern: str, target: str, handler: Callable = None) -> bool:
        """
        注册路由

        Args:
            pattern: URI 模式 (支持通配符)
            target: 目标处理器标识
            handler: 可选的处理器函数

        Returns:
            bool: 是否注册成功
        """
        pass

    @abstractmethod
    def unregister(self, pattern: str) -> bool:
        """
        注销路由

        Args:
            pattern: 要注销的模式

        Returns:
            bool: 是否注销成功
        """
        pass

    @abstractmethod
    def resolve(self, uri: str) -> Target | None:
        """
        解析 URI 到目标处理器

        Args:
            uri: BOS-URI

        Returns:
            Target: 目标处理器信息，未找到返回 None
        """
        pass

    @abstractmethod
    def detect_conflicts(self) -> list[Conflict]:
        """
        检测路由冲突

        Returns:
            list[Conflict]: 冲突列表
        """
        pass

    @abstractmethod
    def list_routes(self) -> list[RouteEntry]:
        """
        列出所有路由

        Returns:
            list[RouteEntry]: 路由条目列表
        """
        pass


class RouteRegistry(IRouteRegistry):
    """
    路由注册表实现

    特性:
    - 支持精确匹配和通配符匹配
    - 自动冲突检测
    - 线程安全
    - 路由统计
    """

    def __init__(self) -> None:
        self._routes: dict[str, RouteEntry] = {}
        self._lock = RLock()
        self._pattern_cache: dict[str, re.Pattern] = {}

    def register(
        self, pattern: str, target: str, handler: Callable = None, metadata: dict = None
    ) -> bool:
        """注册路由"""
        with self._lock:
            # 验证模式
            if not self._validate_pattern(pattern):
                return False

            # 检查冲突 - 只阻止精确重复
            conflicts = self._check_single_conflict(pattern)
            for conflict in conflicts:
                if conflict.conflict_type == "exact_duplicate":
                    raise RouteConflictError(f"路由冲突：{conflict.description}")
                # overlap 和 shadow 只是警告，不阻止注册

            # 创建条目
            entry = RouteEntry(
                pattern=pattern, target=target, handler=handler, metadata=metadata or {}
            )

            # 注册
            self._routes[pattern] = entry

            # 编译并缓存模式
            self._compile_pattern(pattern)

            return True

    def unregister(self, pattern: str) -> bool:
        """注销路由"""
        with self._lock:
            if pattern in self._routes:
                del self._routes[pattern]
                self._pattern_cache.pop(pattern, None)
                return True
            return False

    def resolve(self, uri: str) -> Target | None:
        """解析 URI"""
        with self._lock:
            # 1. 精确匹配
            if uri in self._routes:
                entry = self._routes[uri]
                entry.hit_count += 1
                return Target(entry.target, entry.handler, entry.metadata)

            # 2. 模式匹配
            for pattern, entry in self._routes.items():
                if self._match_pattern(pattern, uri):
                    entry.hit_count += 1
                    return Target(entry.target, entry.handler, entry.metadata)

            return None

    def detect_conflicts(self) -> list[Conflict]:
        """检测冲突"""
        conflicts = []
        patterns = list(self._routes.keys())

        for i, p1 in enumerate(patterns):
            for p2 in patterns[i + 1 :]:
                conflict = self._check_pattern_pair(p1, p2)
                if conflict:
                    conflicts.append(conflict)

        return conflicts

    def list_routes(self) -> list[RouteEntry]:
        """列出所有路由"""
        with self._lock:
            return list(self._routes.values())

    def _validate_pattern(self, pattern: str) -> bool:
        """验证模式合法性"""
        if not pattern:
            return False

        # 必须以 bos:// 开头
        if not pattern.startswith("bos://"):
            return False

        # 检查非法字符 (允许通配符和基本字符)
        if not re.match(r"^bos://[a-z0-9_/*:.-]+$", pattern, re.IGNORECASE):
            return False

        return True

    def _check_single_conflict(self, new_pattern: str) -> list[Conflict]:
        """检查新模式的冲突"""
        conflicts = []

        for existing_pattern in self._routes:
            conflict = self._check_pattern_pair(new_pattern, existing_pattern)
            if conflict:
                conflicts.append(conflict)

        return conflicts

    def _check_pattern_pair(self, p1: str, p2: str) -> Conflict | None:
        """检查两个模式的冲突"""
        # 精确重复
        if p1 == p2:
            return Conflict(
                pattern1=p1,
                pattern2=p2,
                conflict_type="exact_duplicate",
                severity="error",
                description=f"精确重复：{p1}",
            )

        # 重叠检测
        if self._patterns_overlap(p1, p2):
            return Conflict(
                pattern1=p1,
                pattern2=p2,
                conflict_type="overlap",
                severity="warning",
                description=f"模式重叠：{p1} 和 {p2}",
            )

        # 遮蔽检测
        if self._pattern_shadows(p1, p2):
            return Conflict(
                pattern1=p1,
                pattern2=p2,
                conflict_type="shadow",
                severity="warning",
                description=f"模式遮蔽：{p1} 可能遮蔽 {p2}",
            )

        return None

    def _patterns_overlap(self, p1: str, p2: str) -> bool:
        """检查模式是否重叠"""
        # 转换为正则
        r1 = self._pattern_to_regex(p1)
        r2 = self._pattern_to_regex(p2)

        # 简化检查：如果有任何字符串同时匹配两个模式，则重叠
        test_cases = [
            "bos://R3/l2/test:test",
            "bos://R4/l4/organ:interface",
            "bos://R0/sys/core:init",
        ]

        for test in test_cases:
            if re.match(r1, test) and re.match(r2, test):
                return True

        return False

    def _pattern_shadows(self, p1: str, p2: str) -> bool:
        """检查模式遮蔽"""
        # 如果 p1 是更通用的模式，可能遮蔽 p2
        # 例如：bos://R3/* 遮蔽 bos://R3/l2/*
        if "*" in p1 and "*" not in p2:
            return p2.startswith(p1.replace("*", ""))
        return False

    def _compile_pattern(self, pattern: str) -> re.Pattern:
        """编译模式为正则"""
        regex = self._pattern_to_regex(pattern)
        compiled = re.compile(regex)
        self._pattern_cache[pattern] = compiled
        return compiled

    def _pattern_to_regex(self, pattern: str) -> str:
        """将模式转换为正则"""
        # 转义特殊字符
        regex = re.escape(pattern)

        # 通配符转换
        regex = regex.replace(r"\*", ".*")
        regex = regex.replace(r"\?", ".")

        return f"^{regex}$"

    def _match_pattern(self, pattern: str, uri: str) -> bool:
        """匹配 URI 到模式"""
        if pattern in self._pattern_cache:
            compiled = self._pattern_cache[pattern]
        else:
            compiled = self._compile_pattern(pattern)

        return bool(compiled.match(uri))
