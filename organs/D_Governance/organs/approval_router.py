from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Approval Router ≡ Router
# 内涵 ≝ {Approval, Router}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, ApprovalRouter)}
# 功能 ⊢ {Approval_Router, Init_Approval, Validate_Router}
# =============================================================================

# ---
# domain: D-Governance
# layer: organ
# status: active
# ---

"""Compatibility facade for the migrated D-Governance approval router surface."""

from importlib import import_module
from typing import TYPE_CHECKING

_TARGET_MODULE = "organs.D_Governance.organs.voting.approval_router"
_PRIVATE_EXPORTS: set[str] = set()

if TYPE_CHECKING:
    from organs.D_Governance.organs.voting.approval_router import (
        STATUS_APPROVED,
        STATUS_CANCELLED,
        STATUS_PENDING,
        STATUS_REJECTED,
        STATUS_ROUTED,
        ApprovalRequest,
        ApprovalResult,
        ApprovalRouter,
        Decision,
    )

__all__ = [
    "STATUS_APPROVED",
    "STATUS_CANCELLED",
    "STATUS_PENDING",
    "STATUS_REJECTED",
    "STATUS_ROUTED",
    "ApprovalRequest",
    "ApprovalResult",
    "ApprovalRouter",
    "Decision",
]


def _load_optional_event_bus_module() -> object | None:
    target_module = import_module(_TARGET_MODULE)
    helper = getattr(target_module, "_load_optional_event_bus_module", None)
    if helper is None:
        return None
    return helper()


def __getattr__(name: str) -> object:
    if name in _PRIVATE_EXPORTS or not name.startswith("_"):
        return getattr(import_module(_TARGET_MODULE), name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def __dir__() -> list[str]:
    return sorted(set(globals()) | set(__all__))
