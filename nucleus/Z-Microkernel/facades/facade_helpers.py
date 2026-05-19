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
# Facade Helpers ≡ Module
# 内涵 ≝ {Facade, Helpers}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, FacadeHelpers)}
# 功能 ⊢ {Facade_Helpers, Init_Facade, Validate_Helpers}
# =============================================================================

"""
---
Type: Infrastructure
Layer: L1
Domain: Z-Microkernel
Status: ACTIVE
Version: 1.0.0
Summary: Common facade helper functions for L2 organs
---

Provides helper functions for common facade usage patterns
to reduce boilerplate code in organs.
"""


import functools
import logging
from typing import Any, TypeVar

logger = logging.getLogger(__name__)

T = TypeVar("T")


def with_fallback(fallback_value: T, exceptions: tuple[type[Exception], ...] = (Exception,)):
    """Decorator that provides a fallback value when the function raises specified exceptions.

    Args:
        fallback_value: Value to return when exception is caught
        exceptions: Tuple of exception types to catch

    Returns:
        Decorated function
    """
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except exceptions as e:
                logger.debug("%s failed, using fallback: %s", func.__name__, str(e))
                return fallback_value
        return wrapper
    return decorator


def lazy_import(module_path: str, class_name: str | None = None) -> Any | None:
    """Lazy import a module or class with proper error handling.

    Args:
        module_path: Full module path (e.g., 'nucleus.Z_Core.L0_Genome.path_resolver')
        class_name: Optional class name to import from module

    Returns:
        Imported module/class or None if import fails
    """
    try:
        import importlib
        module = importlib.import_module(module_path)
        if class_name:
            return getattr(module, class_name)
        return module
    except (ImportError, AttributeError) as e:
        logger.debug("Failed to import %s: %s", module_path, str(e))
        return None


def get_facade_instance(facade_class: type[T]) -> T:
    """Get or create a singleton facade instance.

    Args:
        facade_class: The facade class to instantiate

    Returns:
        Singleton instance of the facade
    """
    if not hasattr(facade_class, "_instance") or facade_class._instance is None:
        facade_class._instance = facade_class()
    return facade_class._instance


def safe_resolve_path(path: str, base: str | None = None) -> str:
    """Safely resolve a path using PathResolverFacade.

    Args:
        path: Path to resolve
        base: Optional base directory

    Returns:
        Resolved absolute path as string
    """
    from nucleus.Z_Microkernel.facades.path_resolver_facade import get_path_resolver

    resolver = get_path_resolver()
    try:
        result = resolver.resolve(path, base)
        return str(result)
    except (AttributeError, RuntimeError, OSError) as e:
        logger.debug("Path resolution failed: %s", str(e))
        import os
        return os.path.abspath(path)


def safe_resolve_db_path(domain: str, db_name: str) -> str:
    """Safely resolve a database path for an organ domain.

    Args:
        domain: Domain/organ name (e.g., 'genesis', 'memory')
        db_name: Database filename

    Returns:
        Absolute path to database file
    """
    from nucleus.Z_Microkernel.facades.path_resolver_facade import get_path_resolver

    resolver = get_path_resolver()
    return resolver.resolve_db(domain, db_name)


def check_permission_safe(actor: str, action: str, resource: str) -> bool:
    """Check permission with safe fallback to deny.

    Args:
        actor: The actor requesting permission
        action: The action being requested
        resource: The resource being accessed

    Returns:
        True if allowed, False otherwise (deny by default)
    """
    import asyncio

    from nucleus.Z_Microkernel.facades.governance_facade import get_governance_facade

    facade = get_governance_facade()
    try:
        result = asyncio.run(facade.check_permission(actor, action, resource))
        return result.allowed
    except (AttributeError, RuntimeError) as e:
        logger.debug("Permission check failed: %s", str(e))
        return False
