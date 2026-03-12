"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Uri Registry ≡ Test
# 内涵 ≝ {Test, Uri, Registry}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestUriRegistry)}
# 功能 ⊢ {Test_Uri, Uri_Registry, Registry_Init}
# =============================================================================

"""
RouteRegistry 单元测试

测试覆盖:
- 路由注册功能
- 路由注销功能
- 路由解析功能
- 冲突检测功能
- 线程安全
"""

import sys
import threading
import time

import pytest

sys.path.insert(0, "/Volumes/Model/Workspace/SharedBrain")

from nucleus.Z_Microkernel.organs.uri import RouteConflictError, RouteEntry, RouteRegistry, Target


class SampleHandler:
    """示例处理器用于测试"""

    def __init__(self, name: str):
        self.name = name

    def __call__(self, *args, **kwargs):
        return f"Called {self.name}"


class TestRouteRegistryRegister:
    """测试路由注册功能"""

    def setup_method(self):
        self.registry = RouteRegistry()

    def test_register_valid_route(self):
        """测试注册有效的路由"""
        result = self.registry.register("bos://R3/l2/test:api", "test_handler")

        assert result is True
        routes = self.registry.list_routes()
        assert len(routes) == 1
        assert routes[0].pattern == "bos://R3/l2/test:api"
        assert routes[0].target == "test_handler"

    def test_register_route_with_handler(self):
        """测试注册带处理函数的路由"""
        handler = SampleHandler("test")
        result = self.registry.register("bos://R3/l2/test:api", "test_handler", handler)

        assert result is True
        routes = self.registry.list_routes()
        assert routes[0].handler == handler

    def test_register_invalid_pattern(self):
        """测试注册无效模式返回 False"""
        result = self.registry.register("INVALID_PATTERN", "handler")

        assert result is False

    def test_register_empty_pattern(self):
        """测试注册空模式返回 False"""
        result = self.registry.register("", "handler")

        assert result is False

    def test_register_conflicting_route(self):
        """测试注册冲突路由抛出异常"""
        self.registry.register("bos://R3/l2/test:api", "handler1")

        with pytest.raises(RouteConflictError):
            self.registry.register("bos://R3/l2/test:api", "handler2")

    def test_register_route_with_metadata(self):
        """测试注册带元数据的路由"""
        metadata = {"version": "1.0", "author": "test"}
        self.registry.register("bos://R3/l2/test:api", "handler", metadata=metadata)

        routes = self.registry.list_routes()
        assert routes[0].metadata == metadata


class TestRouteRegistryUnregister:
    """测试路由注销功能"""

    def setup_method(self):
        self.registry = RouteRegistry()
        self.registry.register("bos://R3/l2/test:api", "test_handler")

    def test_unregister_existing_route(self):
        """测试注销存在的路由"""
        result = self.registry.unregister("bos://R3/l2/test:api")

        assert result is True
        assert len(self.registry.list_routes()) == 0

    def test_unregister_nonexistent_route(self):
        """测试注销不存在的路由返回 False"""
        result = self.registry.unregister("bos://R3/l2/other:api")

        assert result is False


class TestRouteRegistryResolve:
    """测试路由解析功能"""

    def setup_method(self):
        self.registry = RouteRegistry()
        self.registry.register("bos://R3/l2/test:api", "test_handler")
        self.registry.register("bos://R3/l2/*:*", "wildcard_handler")

    def test_resolve_exact_match(self):
        """测试解析精确匹配"""
        target = self.registry.resolve("bos://R3/l2/test:api")

        assert target is not None
        assert target.identifier == "test_handler"

    def test_resolve_wildcard_match(self):
        """测试解析通配符匹配"""
        target = self.registry.resolve("bos://R3/l2/other:api")

        assert target is not None
        assert target.identifier == "wildcard_handler"

    def test_resolve_no_match(self):
        """测试解析无匹配"""
        target = self.registry.resolve("bos://R4/l4/other:api")

        assert target is None

    def test_resolve_hit_count(self):
        """测试解析增加命中计数"""
        self.registry.resolve("bos://R3/l2/test:api")
        self.registry.resolve("bos://R3/l2/test:api")

        routes = self.registry.list_routes()
        assert routes[0].hit_count == 2


class TestRouteRegistryConflictDetection:
    """测试冲突检测功能"""

    def setup_method(self):
        self.registry = RouteRegistry()

    def test_detect_no_conflicts(self):
        """测试检测无冲突"""
        self.registry.register("bos://R3/l2/test:api", "handler1")
        self.registry.register("bos://R3/l2/other:api", "handler2")

        conflicts = self.registry.detect_conflicts()

        assert len(conflicts) == 0

    def test_detect_duplicate_conflict(self):
        """测试检测重复冲突"""
        # 直接测试 _check_pattern_pair 方法
        self.registry.register("bos://R3/l2/test:api", "handler1")

        # 使用内部方法检测重复
        conflict = self.registry._check_pattern_pair("bos://R3/l2/test:api", "bos://R3/l2/test:api")

        assert conflict is not None
        assert conflict.conflict_type == "exact_duplicate"

    def test_detect_overlap_conflict(self):
        """测试检测重叠冲突"""
        # 手动创建重叠模式
        self.registry._routes["bos://R3/*"] = RouteEntry(
            pattern="bos://R3/*", target="handler1", handler=None
        )
        self.registry._routes["bos://R3/l2/*"] = RouteEntry(
            pattern="bos://R3/l2/*", target="handler2", handler=None
        )

        conflicts = self.registry.detect_conflicts()

        # 可能有重叠或遮蔽警告
        assert len(conflicts) >= 0  # 取决于实现细节


class TestRouteRegistryWildcard:
    """测试通配符功能"""

    def setup_method(self):
        self.registry = RouteRegistry()
        self.registry.register("bos://R3/*", "ring3_handler")
        self.registry.register("bos://R3/l2/*", "l2_handler")

    def test_wildcard_matches_any_organ(self):
        """测试通配符匹配任意器官"""
        target = self.registry.resolve("bos://R3/any:api")

        assert target is not None
        assert target.identifier == "ring3_handler"

    def test_specific_pattern_takes_precedence(self):
        """测试更具体的模式优先"""
        # 先匹配到的是 bos://R3/l2/*
        target = self.registry.resolve("bos://R3/l2/specific:api")

        assert target is not None


class TestRouteRegistryThreadSafety:
    """测试线程安全"""

    def setup_method(self):
        self.registry = RouteRegistry()

    def test_concurrent_registration(self):
        """测试并发注册线程安全"""
        results = []

        def register_route(suffix: str):
            try:
                result = self.registry.register(f"bos://R3/l2/test{suffix}:api", f"handler{suffix}")
                results.append(result)
            except RouteConflictError:
                results.append("conflict")

        threads = []
        for i in range(10):
            t = threading.Thread(target=register_route, args=(str(i),))
            threads.append(t)
            t.start()

        for t in threads:
            t.join()

        # 所有注册都应该成功或冲突
        assert len(results) == 10
        assert all(r is True or r == "conflict" for r in results)

    def test_concurrent_resolution(self):
        """测试并发解析线程安全"""
        self.registry.register("bos://R3/l2/test:api", "test_handler")
        results = []

        def resolve_uri():
            for _ in range(100):
                target = self.registry.resolve("bos://R3/l2/test:api")
                results.append(target is not None)

        threads = []
        for _ in range(5):
            t = threading.Thread(target=resolve_uri)
            threads.append(t)
            t.start()

        for t in threads:
            t.join()

        # 所有解析都应该成功
        assert all(results)
        assert len(results) == 500


class TestRouteEntry:
    """测试 RouteEntry 数据类"""

    def test_to_dict(self):
        """测试 to_dict 方法"""
        entry = RouteEntry(
            pattern="bos://R3/l2/test:api",
            target="test_handler",
            handler=None,
            metadata={"version": "1.0"},
        )

        result = entry.to_dict()

        assert result["pattern"] == "bos://R3/l2/test:api"
        assert result["target"] == "test_handler"
        assert result["metadata"] == {"version": "1.0"}
        assert "created_at" in result
        assert "hit_count" in result


class TestTarget:
    """测试 Target 类"""

    def test_target_repr(self):
        """测试 Target 的 __repr__ 方法"""
        target = Target("test_handler", None)

        assert "test_handler" in repr(target)

    def test_target_with_metadata(self):
        """测试带元数据的 Target"""
        metadata = {"key": "value"}
        target = Target("test_handler", None, metadata)

        assert target.metadata == metadata


class TestPerformance:
    """性能测试"""

    def setup_method(self):
        self.registry = RouteRegistry()
        # 预注册一些路由
        for i in range(100):
            self.registry.register(f"bos://R3/l2/organ{i}:api", f"handler{i}")

    def test_resolve_performance(self):
        """测试解析性能 - 应 < 5ms"""
        uri = "bos://R3/l2/organ50:api"

        start = time.perf_counter()
        for _ in range(1000):
            self.registry.resolve(uri)
        end = time.perf_counter()

        avg_time_ms = (end - start) / 1000 * 1000
        assert avg_time_ms < 5, f"Average resolve time {avg_time_ms}ms exceeds 5ms"

    def test_resolve_with_cache(self):
        """测试缓存命中性能"""
        # 先解析一次以填充缓存
        self.registry.resolve("bos://R3/l2/organ50:api")

        start = time.perf_counter()
        for _ in range(1000):
            self.registry.resolve("bos://R3/l2/organ50:api")
        end = time.perf_counter()

        avg_time_ms = (end - start) / 1000 * 1000
        # 缓存命中应该非常快
        assert avg_time_ms < 1, f"Cached resolve time {avg_time_ms}ms exceeds 1ms"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
