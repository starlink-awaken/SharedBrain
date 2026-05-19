from __future__ import annotations

"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: Z-Microkernel
Summary: 'OrganServiceRegistry: Decoupled service discovery for B-OS organs.'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Organ Service Registry ≡ Service
# 内涵 ≝ {Organ, Service, Registry}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, OrganServiceRegistry)}
# 功能 ⊢ {Organ_Service, Service_Registry, Registry_Init}
# =============================================================================



import logging
from collections.abc import Callable
from typing import Any, TypeVar

_log = logging.getLogger(__name__)

T = TypeVar("T")

class OrganServiceRegistry:
    """
    [TRK-034] 器官服务注册表 (OrganServiceRegistry)
    负责解耦服务接口与其具体实现，解决循环依赖问题。
    """

    _instance: OrganServiceRegistry | None = None

    def __new__(cls) -> OrganServiceRegistry:
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._services: dict[str, Any] = {}
            cls._instance._factories: dict[str, Callable[..., Any]] = {}
        return cls._instance

    def register_factory(self, interface_name: str, factory: Callable[..., Any]) -> None:
        """注册一个服务工厂。"""
        self._factories[interface_name] = factory
        _log.info("🔌 [ServiceRegistry] Factory registered for: %s", interface_name)

    def register_instance(self, interface_name: str, instance: Any) -> None:
        """注册一个已存在的服务实例。"""
        self._services[interface_name] = instance
        _log.info("🔌 [ServiceRegistry] Instance registered for: %s", interface_name)

    def resolve(self, interface_name: str, *args, **kwargs) -> Any:
        """
        解析并返回服务实例。
        优先返回已注册的实例，其次通过工厂生成。
        """
        if interface_name in self._services:
            return self._services[interface_name]

        if interface_name in self._factories:
            instance = self._factories[interface_name](*args, **kwargs)
            self._services[interface_name] = instance
            return instance

        raise ValueError(f"Service interface '{interface_name}' not registered in registry.")

    def clear(self) -> None:
        """清空注册表（主要用于测试）。"""
        self._services.clear()
        self._factories.clear()

def get_service_registry() -> OrganServiceRegistry:
    """获取 OrganServiceRegistry 全局单例。"""
    return OrganServiceRegistry()
