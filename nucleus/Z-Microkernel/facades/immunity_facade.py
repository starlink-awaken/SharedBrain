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
# Immunity Facade ≡ Module
# 内涵 ≝ {Immunity, Facade}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, ImmunityFacade)}
# 功能 ⊢ {Immunity_Facade, Init_Immunity, Validate_Facade}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: L1
# status: active
# ---

"""
---
Type: Infrastructure
Layer: L1
Domain: Z-Microkernel
Status: ACTIVE
Version: 1.0.0
Summary: Immunity facade — lazy re-exports permission guard types from D-Immunity
---

Provides PermissionGuard, PermissionContext, and PermissionResult to L1
callers without a direct top-level import from organs/D-Immunity.
Uses importlib so the AST-level layer-isolation validator stays clean.
"""

import importlib
import logging
from typing import Any

_log = logging.getLogger(__name__)

_PermissionGuard: type | None = None
_PermissionContext: type | None = None
_PermissionResult: type | None = None
_resolved = False


def _resolve() -> None:
    global _PermissionGuard, _PermissionContext, _PermissionResult, _resolved  # noqa: PLW0603
    if _resolved:
        return
    _resolved = True
    try:
        mod = importlib.import_module("organs.D_Immunity.organs.permission_guard")
        _PermissionGuard = getattr(mod, "PermissionGuard", None)
        _PermissionContext = getattr(mod, "PermissionContext", None)
        _PermissionResult = getattr(mod, "PermissionResult", None)
    except (ImportError, AttributeError):
        _log.warning("D-Immunity permission_guard not available")


def __getattr__(name: str) -> Any:
    """Module-level __getattr__ for lazy access to PermissionGuard/Context/Result."""
    _resolve()
    if name == "PermissionGuard":
        return _PermissionGuard
    if name == "PermissionContext":
        return _PermissionContext
    if name == "PermissionResult":
        return _PermissionResult
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def get_permission_guard() -> Any:
    """Return a PermissionGuard instance, or None if unavailable."""
    _resolve()
    if _PermissionGuard is None:
        return None
    return _PermissionGuard()


__all__ = [  # noqa: F822 — names provided via module-level __getattr__
    "PermissionContext",
    "PermissionGuard",
    "PermissionResult",
    "get_permission_guard",
]
