from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L3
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
Dependency Injection Container for B-OS Core Infrastructure.

Provides a simple DI container to manage singleton instances and reduce
global state across the codebase.

---
Type: Module
Status: ACTIVE
Layer: L1
Authority: nucleus/Z_Microkernel/infrastructure/README.md
---
"""


import logging
import threading
from collections.abc import Callable
from typing import Any, TypeVar

_log = logging.getLogger(__name__)

T = TypeVar("T")


class DIContainer:
    """
    Simple dependency injection container for managing singleton instances.

    Thread-safe implementation supporting both direct instance registration
    and lazy singleton factory registration.

    Example:
        container = DIContainer.get_instance()
        container.register_singleton(AuditLog, AuditLog)
        audit_log = container.resolve(AuditLog)
    """

    _instance: DIContainer | None = None
    _class_lock: threading.Lock = threading.Lock()

    def __init__(self) -> None:
        """Private constructor - use get_instance() instead."""
        if not hasattr(self, "_initialized"):
            self._registry: dict[type, object] = {}
            self._factories: dict[type, Callable[[], object]] = {}
            self._lock: threading.RLock = threading.RLock()
            self._initialized = True

    @classmethod
    def get_instance(cls) -> DIContainer:
        """
        Get the singleton DIContainer instance.

        Returns:
            The global DIContainer instance
        """
        if cls._instance is None:
            with cls._class_lock:
                if cls._instance is None:
                    cls._instance = cls()
                    _log.debug("DIContainer singleton created")
        return cls._instance

    @classmethod
    def reset(cls) -> None:
        """
        Reset the DIContainer singleton.

        WARNING: This is primarily intended for testing purposes.
        Calling this in production code will clear all registered services.
        """
        with cls._class_lock:
            if cls._instance is not None:
                pass  # type: ignore
                cls._instance._registry.clear()
                cls._instance._factories.clear()
                cls._instance = None
                _log.debug("DIContainer reset")

    def register(self, interface: type[T], implementation: T) -> None:
        """
        Register a direct instance implementation.

        Args:
            interface: The interface/type to register
            implementation: The instance to register

        Raises:
            ValueError: If interface already registered
        """
        with self._lock:
            if interface in self._registry:
                _log.warning(f"Interface {interface.__name__} already registered, overwriting")
            self._registry[interface] = implementation
            _log.debug(f"Registered {interface.__name__} implementation")

    def register_singleton(self, interface: type[T], factory: Callable[[], T]) -> None:
        """
        Register a lazy singleton factory.

        The factory will be called on first resolve() and cached.

        Args:
            interface: The interface/type to register
            factory: A callable that creates the singleton instance

        Raises:
            ValueError: If interface already registered
        """
        with self._lock:
            if interface in self._registry or interface in self._factories:
                _log.warning(f"Interface {interface.__name__} already registered, overwriting")
            self._factories[interface] = factory
            _log.debug(f"Registered singleton factory for {interface.__name__}")

    def resolve(self, interface: type[T]) -> T:
        """
        Resolve an interface to its implementation.

        Args:
            interface: The interface/type to resolve

        Returns:
            The registered implementation instance

        Raises:
            ValueError: If interface not registered
            RuntimeError: If factory fails to create instance
        """
        with self._lock:
            # Check direct registry first
            if interface in self._registry:
                return self._registry[interface]  # type: ignore

            # Check factory registry
            if interface in self._factories:
                try:
                    instance = self._factories[interface]()
                    # Cache the created instance
                    self._registry[interface] = instance
                    del self._factories[interface]
                    _log.debug(f"Lazily created instance for {interface.__name__}")
                    return instance  # type: ignore
                except Exception as e:
                    _log.error(f"Failed to create instance for {interface.__name__}: {e}")
                    raise RuntimeError(f"Factory failed for {interface.__name__}: {e}") from e

            raise ValueError(
                f"No registration found for {interface.__name__}. "
                f"Did you forget to call register() or register_singleton()?"
            )

    def is_registered(self, interface: type) -> bool:
        """
        Check if an interface is registered.

        Args:
            interface: The interface/type to check

        Returns:
            True if registered, False otherwise
        """
        with self._lock:
            return interface in self._registry or interface in self._factories

    def get_stats(self) -> dict[str, Any]:
        """
        Get container statistics.

        Returns:
            Dictionary with registration statistics
        """
        with self._lock:
            return {
                "direct_registrations": len(self._registry),
                "factory_registrations": len(self._factories),
                "total_registrations": len(self._registry) + len(self._factories),
                "registered_types": [
                    iface.__name__
                    for iface in list(self._registry.keys()) + list(self._factories.keys())
                ],
            }


# Global convenience functions
def get_container() -> DIContainer:
    """Get the global DIContainer instance."""
    return DIContainer.get_instance()


def register_service(interface: type[T], implementation: T) -> None:  # noqa: UP047
    """Register a service instance."""
    get_container().register(interface, implementation)


def register_singleton_service(interface: type[T], factory: Callable[[], T]) -> None:  # noqa: UP047
    """Register a singleton factory."""
    get_container().register_singleton(interface, factory)


def resolve_service(interface: type[T]) -> T:  # noqa: UP047
    """Resolve a service interface."""
    return get_container().resolve(interface)
