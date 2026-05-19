from __future__ import annotations

"""
---
Type: Kernel
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for di_container.py'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Di Container ≡ Module
# 内涵 ≝ {Di, Container}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, DiContainer)}
# 功能 ⊢ {Di_Container, Init_Di, Validate_Container}
# =============================================================================


"""
Dependency Injection Container

Manages service registration, resolution, and lifecycle.
"""

import inspect
import logging
import threading
from abc import ABC, abstractmethod
from collections.abc import Callable
from contextlib import ExitStack
from enum import Enum
from typing import Any, TypeVar

_log = logging.getLogger(__name__)


logger = logging.getLogger(__name__)

T = TypeVar("T")
_DISPOSAL_FAILURES = (AttributeError, OSError, RuntimeError, TypeError, ValueError)


def _dispose_instance(service: str, instance: Any, *, scoped: bool = False) -> None:
    try:
        instance.dispose()
    except _DISPOSAL_FAILURES as e:
        if scoped:
            logger.error(f"Error disposing scoped service {service}: {e}")
        else:
            logger.error(f"Error disposing {service}: {e}")


class Lifecycle(Enum):
    """依赖生命周期"""

    TRANSIENT = "transient"  # 每次请求新实例
    SCOPED = "scoped"  # 作用域内单例
    SINGLETON = "singleton"  # 全局单例


class IDIContainer(ABC):
    """依赖注入容器接口"""

    @abstractmethod
    def register(self, service: str, impl: Any, lifecycle: Lifecycle = Lifecycle.TRANSIENT) -> None:
        """注册服务"""
        pass

    @abstractmethod
    def resolve(self, service: str) -> Any:
        """解析服务"""
        pass

    @abstractmethod
    def lifecycle(self, scope: str) -> LifecycleManager:
        """获取生命周期管理器"""
        pass

    @abstractmethod
    def dispose(self) -> None:
        """释放所有资源"""
        pass

    @abstractmethod
    def is_registered(self, service: str) -> bool:
        """检查服务是否已注册"""
        pass

    @abstractmethod
    def unregister(self, service: str) -> bool:
        """注销服务"""
        pass


class LifecycleManager(ABC):
    """生命周期管理器"""

    @abstractmethod
    def __enter__(self) -> LifecycleManager:
        pass

    @abstractmethod
    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        pass

    @abstractmethod
    def resolve(self, service: str) -> Any:
        """在作用域内解析服务"""
        pass


class DIContainer(IDIContainer):
    """
    依赖注入容器实现

    职责:
    1. 管理服务注册和解析
    2. 支持三种生命周期模式
    3. 提供作用域管理
    4. 自动依赖解析

    Example:
        >>> container = DIContainer()
        >>>
        >>> # 注册服务
        >>> container.register("config", {"debug": True}, Lifecycle.SINGLETON)
        >>> container.register("logger", Logger, Lifecycle.SINGLETON)
        >>> container.register("db_connection", create_db_connection, Lifecycle.SCOPED)
        >>> container.register("memory_manager", MemoryManager, Lifecycle.TRANSIENT)
        >>>
        >>> # 解析服务 (单例)
        >>> config = container.resolve("config")
        >>> logger = container.resolve("logger")
        >>>
        >>> # 作用域内解析 (SCOPED)
        >>> with container.lifecycle("request") as scope:
        ...     db = scope.resolve("db_connection")
        ...     # 使用 db 处理请求
        >>>
        >>> # 瞬态服务 (每次新实例)
        >>> manager1 = container.resolve("memory_manager")
        >>> manager2 = container.resolve("memory_manager")
        >>> assert manager1 is not manager2  # True
        >>>
        >>> # 自动依赖注入
        >>> class TaskService:
        ...     def __init__(self, memory_manager, logger, config):
        ...         self.memory = memory_manager
        ...         self.logger = logger
        ...         self.config = config
        >>> container.register("task_service", TaskService, Lifecycle.SINGLETON)
        >>> task_service = container.resolve("task_service")  # 自动注入依赖
        >>>
        >>> # 释放资源
        >>> container.dispose()
    """

    def __init__(self) -> None:
        self._services: dict[str, Any] = {}
        self._lifecycle: dict[str, Lifecycle] = {}
        self._singletons: dict[str, Any] = {}
        self._scoped_services: dict[str, dict[str, Any]] = {}
        self._lock = threading.RLock()
        self._current_scope: str | None = None
        self._disposed = False

    def register(
        self, service: str, impl: Any, lifecycle: Lifecycle = Lifecycle.TRANSIENT
    ) -> DIContainer:
        """
        注册服务

        Args:
            service: 服务名称
            impl: 实现 (可以是类、实例或工厂函数)
            lifecycle: 生命周期模式

        Returns:
            DIContainer: 链式调用支持

        Example:
            >>> container = DIContainer()
            >>> container.register("memory_manager", MemoryManager, Lifecycle.SINGLETON)
            >>> container.register("config", {"debug": True}, Lifecycle.SINGLETON)
            >>> container.register("db_connection", lambda: create_db_conn(), Lifecycle.SCOPED)
        """
        if self._disposed:
            raise RuntimeError("Cannot register service on disposed container")

        with self._lock:
            self._services[service] = impl
            self._lifecycle[service] = lifecycle

            if lifecycle == Lifecycle.SINGLETON:
                # 立即创建单例
                self._singletons[service] = self._create_instance(impl)

            logger.info(f"Registered service {service} with lifecycle {lifecycle.value}")

        return self

    def register_factory(
        self, service: str, factory: Callable, lifecycle: Lifecycle = Lifecycle.TRANSIENT
    ) -> DIContainer:
        """
        注册工厂函数

        Args:
            service: 服务名称
            factory: 工厂函数
            lifecycle: 生命周期模式

        Returns:
            DIContainer: 链式调用支持
        """
        return self.register(service, factory, lifecycle)

    def register_instance(self, service: str, instance: Any) -> DIContainer:
        """
        注册实例

        Args:
            service: 服务名称
            instance: 实例对象

        Returns:
            DIContainer: 链式调用支持
        """
        with self._lock:
            self._services[service] = instance
            self._lifecycle[service] = Lifecycle.SINGLETON
            self._singletons[service] = instance
            logger.info(f"Registered instance for service {service}")

        return self

    def resolve(self, service: str) -> Any:
        """
        解析服务

        Args:
            service: 服务名称

        Returns:
            服务实例

        Raises:
            KeyError: 如果服务未注册
            RuntimeError: 如果容器已释放
        """
        if self._disposed:
            raise RuntimeError("Cannot resolve service on disposed container")

        with self._lock:
            if service not in self._services:
                raise KeyError(f"Service {service} not found")

            lifecycle = self._lifecycle.get(service, Lifecycle.TRANSIENT)

            if lifecycle == Lifecycle.SINGLETON:
                return self._singletons[service]

            if lifecycle == Lifecycle.SCOPED:
                if self._current_scope is None:
                    raise RuntimeError("Scoped service resolved outside of scope")
                scope_services = self._scoped_services.get(self._current_scope, {})
                if service not in scope_services:
                    scope_services[service] = self._create_instance(self._services[service])
                    self._scoped_services[self._current_scope] = scope_services
                return scope_services[service]

            # TRANSIENT - 每次创建新实例
            return self._create_instance(self._services[service])

    def resolve_optional(self, service: str, default: Any = None) -> Any:
        """
        可选地解析服务

        Args:
            service: 服务名称
            default: 默认值，如果服务不存在

        Returns:
            服务实例或默认值
        """
        try:
            return self.resolve(service)
        except KeyError:
            return default

    def lifecycle(self, scope: str) -> ScopedLifecycleManager:
        """
        获取生命周期管理器

        Args:
            scope: 作用域名称

        Returns:
            生命周期管理器

        Example:
            >>> with container.lifecycle("request") as scope:
            ...     db = scope.resolve("db_connection")
            ...     # 使用 db
        """
        return ScopedLifecycleManager(self, scope)

    def dispose(self) -> None:
        """释放所有资源"""
        if self._disposed:
            return

        with self._lock:
            try:
                with ExitStack() as stack:
                    # 清理单例
                    for service, instance in list(self._singletons.items()):
                        if hasattr(instance, "dispose"):
                            stack.callback(_dispose_instance, service, instance)

                    # 清理作用域服务
                    for _scope, services in list(self._scoped_services.items()):
                        for service, instance in list(services.items()):
                            if hasattr(instance, "dispose"):
                                stack.callback(_dispose_instance, service, instance)
            finally:
                self._singletons.clear()
                self._scoped_services.clear()
                self._services.clear()
                self._lifecycle.clear()
                self._disposed = True

                logger.info("DIContainer disposed")

    def is_registered(self, service: str) -> bool:
        """检查服务是否已注册"""
        with self._lock:
            return service in self._services

    def unregister(self, service: str) -> bool:
        """
        注销服务

        Args:
            service: 服务名称

        Returns:
            bool: 是否成功注销
        """
        with self._lock:
            if service not in self._services:
                return False

            # 如果是单例，先释放
            instance = None
            if self._lifecycle.get(service) == Lifecycle.SINGLETON:
                instance = self._singletons.pop(service, None)

            try:
                if instance and hasattr(instance, "dispose"):
                    _dispose_instance(service, instance)
            finally:
                del self._services[service]
                del self._lifecycle[service]

                # 清理所有作用域中的该服务
                for scope_services in self._scoped_services.values():
                    scope_services.pop(service, None)

                logger.info(f"Unregistered service {service}")
            return True

    def _create_instance(self, impl: Any) -> Any:
        """创建实例"""
        if isinstance(impl, type):
            # 类 - 尝试自动依赖注入
            return self._autowire(impl)
        elif callable(impl) and not isinstance(impl, type):
            # 工厂函数
            result = impl()
            # 如果工厂返回的是类，尝试自动依赖注入
            if isinstance(result, type):
                return self._autowire(result)
            return result
        else:
            # 已经是实例
            return impl

    def _autowire(self, cls: type) -> Any:
        """
        自动依赖注入

        分析构造函数的参数类型，尝试从容器解析依赖。
        """
        sig = inspect.signature(cls.__init__)
        kwargs = {}

        for name, param in sig.parameters.items():
            if name == "self":
                continue

            # 尝试从容器解析依赖
            if name in self._services:
                kwargs[name] = self.resolve(name)
            elif param.annotation != inspect.Parameter.empty:
                # 尝试通过类型注解解析
                type_name = getattr(param.annotation, "__name__", None)
                if type_name and type_name in self._services:
                    kwargs[name] = self.resolve(type_name)
            elif param.default is not inspect.Parameter.empty:
                kwargs[name] = param.default

        return cls(**kwargs)

    def get_registered_services(self) -> list[str]:
        """获取所有已注册的服务"""
        with self._lock:
            return list(self._services.keys())

    def get_service_info(self, service: str) -> dict[str, Any] | None:
        """
        获取服务信息

        Args:
            service: 服务名称

        Returns:
            Dict: 服务信息，如果服务不存在则返回 None
        """
        with self._lock:
            if service not in self._services:
                return None

            return {
                "name": service,
                "lifecycle": self._lifecycle.get(service, Lifecycle.TRANSIENT).value,
                "is_singleton": self._lifecycle.get(service) == Lifecycle.SINGLETON,
                "has_instance": service in self._singletons,
            }

    def get_stats(self) -> dict[str, Any]:
        """
        获取容器统计信息

        Returns:
            Dict: 统计信息
        """
        with self._lock:
            lifecycle_counts = {lifecycle.value: 0 for lifecycle in Lifecycle}
            for lifecycle in self._lifecycle.values():
                lifecycle_counts[lifecycle.value] += 1

            return {
                "total_services": len(self._services),
                "singleton_count": lifecycle_counts["singleton"],
                "scoped_count": lifecycle_counts["scoped"],
                "transient_count": lifecycle_counts["transient"],
                "active_scopes": len(self._scoped_services),
                "is_disposed": self._disposed,
            }


class ScopedLifecycleManager(LifecycleManager):
    """作用域生命周期管理器"""

    def __init__(self, container: DIContainer, scope: str):
        self._container = container
        self._scope = scope
        self._previous_scope: str | None = None

    def __enter__(self) -> ScopedLifecycleManager:
        self._previous_scope = self._container._current_scope
        self._container._current_scope = self._scope
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        # 清理作用域内的服务
        with self._container._lock:
            try:
                if self._scope in self._container._scoped_services:
                    services = self._container._scoped_services[self._scope]
                    with ExitStack() as stack:
                        for service, instance in list(services.items()):
                            if hasattr(instance, "dispose"):
                                stack.callback(_dispose_instance, service, instance, scoped=True)
            finally:
                if self._scope in self._container._scoped_services:
                    del self._container._scoped_services[self._scope]

                # 恢复之前的作用域
                self._container._current_scope = self._previous_scope

    def resolve(self, service: str) -> Any:
        return self._container.resolve(service)

    @property
    def scope_name(self) -> str:
        """获取作用域名称"""
        return self._scope
