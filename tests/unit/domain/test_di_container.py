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
# Test Di Container ≡ Test
# 内涵 ≝ {Test, Di, Container}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestDiContainer)}
# 功能 ⊢ {Test_Di, Di_Container, Container_Init}
# =============================================================================

"""
Tests for Dependency Injection Container
"""

import pytest

from nucleus.Z_Microkernel.organs.domain.di_container import (
    DIContainer,
    Lifecycle,
    ScopedLifecycleManager,
)


class SimpleService:
    """简单服务用于测试"""

    def __init__(self):
        self.value = "simple"


class ServiceWithDependencies:
    """带依赖的服务"""

    def __init__(self, config, logger):
        self.config = config
        self.logger = logger
        self.value = "with_deps"


class DisposableService:
    """可释放资源的服务"""

    def __init__(self):
        self.disposed = False

    def dispose(self):
        self.disposed = True


class TestLifecycle:
    """Lifecycle 枚举测试"""

    def test_lifecycle_values(self):
        """测试生命周期值"""
        assert Lifecycle.TRANSIENT.value == "transient"
        assert Lifecycle.SCOPED.value == "scoped"
        assert Lifecycle.SINGLETON.value == "singleton"


class TestDIContainer:
    """DIContainer 核心功能测试"""

    def test_container_creation(self):
        """测试容器创建"""
        container = DIContainer()

        assert container.get_registered_services() == []
        assert container.get_stats()["total_services"] == 0
        assert container.get_stats()["is_disposed"] is False

    def test_register_transient(self):
        """测试注册瞬态服务"""
        container = DIContainer()
        container.register("service", SimpleService, Lifecycle.TRANSIENT)

        assert container.is_registered("service") is True

        # 每次解析都返回新实例
        s1 = container.resolve("service")
        s2 = container.resolve("service")

        assert s1 is not s2
        assert isinstance(s1, SimpleService)
        assert isinstance(s2, SimpleService)

    def test_register_singleton(self):
        """测试注册单例服务"""
        container = DIContainer()
        container.register("service", SimpleService, Lifecycle.SINGLETON)

        # 单例在注册时就创建
        assert container.get_stats()["singleton_count"] == 1

        # 每次解析都返回同一实例
        s1 = container.resolve("service")
        s2 = container.resolve("service")

        assert s1 is s2

    def test_register_scoped(self):
        """测试注册作用域服务"""
        container = DIContainer()
        container.register("service", SimpleService, Lifecycle.SCOPED)

        # 在作用域外解析应该报错
        with pytest.raises(RuntimeError, match="Scoped service resolved outside of scope"):
            container.resolve("service")

        # 在作用域内解析
        with container.lifecycle("request") as scope:
            s1 = scope.resolve("service")
            s2 = scope.resolve("service")

            # 同一作用域内返回同一实例
            assert s1 is s2

        # 不同作用域返回不同实例
        with container.lifecycle("request1") as scope1:
            s1 = scope1.resolve("service")

        with container.lifecycle("request2") as scope2:
            s2 = scope2.resolve("service")

        assert s1 is not s2

    def test_register_instance(self):
        """测试注册实例"""
        container = DIContainer()
        instance = SimpleService()

        container.register_instance("service", instance)

        resolved = container.resolve("service")
        assert resolved is instance

    def test_register_factory(self):
        """测试注册工厂函数"""
        container = DIContainer()

        def factory():
            return SimpleService()

        container.register_factory("service", factory)

        service = container.resolve("service")
        assert isinstance(service, SimpleService)

    def test_resolve_nonexistent(self):
        """测试解析不存在的服务"""
        container = DIContainer()

        with pytest.raises(KeyError, match="Service nonexistent not found"):
            container.resolve("nonexistent")

    def test_resolve_optional(self):
        """测试可选解析"""
        container = DIContainer()

        # 不存在的服务返回默认值
        result = container.resolve_optional("nonexistent", default="default_value")
        assert result == "default_value"

        # 存在的服务返回实例
        container.register("service", SimpleService)
        result = container.resolve_optional("service")
        assert isinstance(result, SimpleService)

    def test_unregister(self):
        """测试注销服务"""
        container = DIContainer()
        container.register("service", SimpleService, Lifecycle.SINGLETON)

        assert container.is_registered("service") is True

        result = container.unregister("service")
        assert result is True
        assert container.is_registered("service") is False

        # 注销不存在的服务
        result = container.unregister("nonexistent")
        assert result is False

    def test_unregister_disposable(self):
        """测试注销可释放服务"""
        container = DIContainer()
        container.register("service", DisposableService, Lifecycle.SINGLETON)

        service = container.resolve("service")
        assert service.disposed is False

        container.unregister("service")
        assert service.disposed is True

    def test_dispose(self):
        """测试释放容器"""
        container = DIContainer()

        container.register("singleton", DisposableService, Lifecycle.SINGLETON)
        singleton = container.resolve("singleton")

        with container.lifecycle("scope") as scope:
            container.register("scoped", DisposableService, Lifecycle.SCOPED)
            scoped = scope.resolve("scoped")

        container.dispose()

        assert singleton.disposed is True
        assert scoped.disposed is True
        assert container.get_stats()["is_disposed"] is True

    def test_dispose_twice(self):
        """测试重复释放"""
        container = DIContainer()
        container.register("service", SimpleService)

        container.dispose()
        container.dispose()  # 不应该报错

    def test_resolve_after_dispose(self):
        """测试释放后解析服务"""
        container = DIContainer()
        container.register("service", SimpleService)

        container.dispose()

        with pytest.raises(RuntimeError, match="Cannot resolve service on disposed container"):
            container.resolve("service")

    def test_register_after_dispose(self):
        """测试释放后注册服务"""
        container = DIContainer()
        container.dispose()

        with pytest.raises(RuntimeError, match="Cannot register service on disposed container"):
            container.register("service", SimpleService)

    def test_autowire(self):
        """测试自动依赖注入"""
        container = DIContainer()

        container.register("config", {"debug": True}, Lifecycle.SINGLETON)
        container.register("logger", "logger_instance", Lifecycle.SINGLETON)
        container.register("service", ServiceWithDependencies, Lifecycle.TRANSIENT)

        service = container.resolve("service")

        assert isinstance(service, ServiceWithDependencies)
        assert service.config == {"debug": True}
        assert service.logger == "logger_instance"
        assert service.value == "with_deps"

    def test_autowire_with_defaults(self):
        """测试带默认值的自动依赖注入"""
        container = DIContainer()

        class ServiceWithDefaults:
            def __init__(self, config=None, name="default"):
                self.config = config
                self.name = name

        container.register("service", ServiceWithDefaults)

        service = container.resolve("service")
        assert service.config is None
        assert service.name == "default"

    def test_get_service_info(self):
        """测试获取服务信息"""
        container = DIContainer()

        container.register("transient", SimpleService, Lifecycle.TRANSIENT)
        container.register("singleton", SimpleService, Lifecycle.SINGLETON)

        transient_info = container.get_service_info("transient")
        assert transient_info["lifecycle"] == "transient"
        assert transient_info["is_singleton"] is False

        singleton_info = container.get_service_info("singleton")
        assert singleton_info["lifecycle"] == "singleton"
        assert singleton_info["is_singleton"] is True
        assert singleton_info["has_instance"] is True

        # 不存在的服务
        info = container.get_service_info("nonexistent")
        assert info is None

    def test_get_stats(self):
        """测试统计信息"""
        container = DIContainer()

        container.register("t1", SimpleService, Lifecycle.TRANSIENT)
        container.register("t2", SimpleService, Lifecycle.TRANSIENT)
        container.register("s1", SimpleService, Lifecycle.SINGLETON)
        container.register("sc1", SimpleService, Lifecycle.SCOPED)

        stats = container.get_stats()

        assert stats["total_services"] == 4
        assert stats["singleton_count"] == 1
        assert stats["scoped_count"] == 1
        assert stats["transient_count"] == 2
        assert stats["active_scopes"] == 0
        assert stats["is_disposed"] is False

    def test_chained_registration(self):
        """测试链式注册"""
        container = DIContainer()

        result = (
            container.register("service1", SimpleService)
            .register("service2", SimpleService)
            .register("service3", SimpleService)
        )

        assert result is container
        assert container.get_stats()["total_services"] == 3

    def test_get_registered_services(self):
        """测试获取已注册服务列表"""
        container = DIContainer()

        container.register("a", SimpleService)
        container.register("b", SimpleService)
        container.register("c", SimpleService)

        services = container.get_registered_services()

        assert len(services) == 3
        assert "a" in services
        assert "b" in services
        assert "c" in services


class TestScopedLifecycleManager:
    """ScopedLifecycleManager 测试"""

    def test_scope_enter_exit(self):
        """测试作用域进入和退出"""
        container = DIContainer()
        manager = ScopedLifecycleManager(container, "test_scope")

        assert container._current_scope is None

        with manager:
            assert container._current_scope == "test_scope"

        assert container._current_scope is None

    def test_nested_scopes(self):
        """测试嵌套作用域"""
        container = DIContainer()

        with container.lifecycle("outer"):
            assert container._current_scope == "outer"

            with container.lifecycle("inner"):
                assert container._current_scope == "inner"

            assert container._current_scope == "outer"

        assert container._current_scope is None

    def test_scope_name_property(self):
        """测试作用域名称属性"""
        container = DIContainer()
        manager = ScopedLifecycleManager(container, "my_scope")

        assert manager.scope_name == "my_scope"

    def test_scope_cleanup_on_exception(self):
        """测试异常时作用域清理"""
        container = DIContainer()
        container.register("service", DisposableService, Lifecycle.SCOPED)

        try:
            with container.lifecycle("scope") as scope:
                scope.resolve("service")
                raise ValueError("Test exception")
        except ValueError:
            pass

        # 作用域服务应该被清理
        assert "scope" not in container._scoped_services


class TestServiceLifetime:
    """服务生命周期测试"""

    def test_singleton_lifecycle(self):
        """测试单例生命周期"""
        container = DIContainer()
        call_count = 0

        def factory():
            nonlocal call_count
            call_count += 1
            return SimpleService()

        container.register("service", factory, Lifecycle.SINGLETON)

        # 注册时就创建
        assert call_count == 1

        # 解析不会创建新实例
        container.resolve("service")
        assert call_count == 1

    def test_transient_lifecycle(self):
        """测试瞬态生命周期"""
        container = DIContainer()
        call_count = 0

        def factory():
            nonlocal call_count
            call_count += 1
            return SimpleService()

        container.register("service", factory, Lifecycle.TRANSIENT)

        # 注册时不创建
        assert call_count == 0

        # 每次解析都创建新实例
        container.resolve("service")
        assert call_count == 1

        container.resolve("service")
        assert call_count == 2

    def test_scoped_lifecycle(self):
        """测试作用域生命周期"""
        container = DIContainer()
        call_count = 0

        def factory():
            nonlocal call_count
            call_count += 1
            return SimpleService()

        container.register("service", factory, Lifecycle.SCOPED)

        # 第一个作用域
        with container.lifecycle("scope1") as scope1:
            scope1.resolve("service")
            assert call_count == 1

            # 同一作用域内不创建新实例
            scope1.resolve("service")
            assert call_count == 1

        # 第二个作用域
        with container.lifecycle("scope2") as scope2:
            scope2.resolve("service")
            assert call_count == 2


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
