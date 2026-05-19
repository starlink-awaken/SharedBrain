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
# Audit Query ≡ Module
# 内涵 ≝ {Audit, Query}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, AuditQuery)}
# 功能 ⊢ {Audit_Query, Init_Audit, Validate_Query}
# =============================================================================

# ---
# domain: D-Governance
# layer: organ
# status: active
# ---

"""Compatibility facade for the migrated D-Governance audit query surface."""

from importlib import import_module
from typing import TYPE_CHECKING

_TARGET_MODULE = "organs.D_Governance.organs.audit.audit_query"
_PRIVATE_EXPORTS: set[str] = set()

if TYPE_CHECKING:
    from organs.D_Governance.organs.audit.audit_query import (
        SEVERITY_ERROR,
        SEVERITY_INFO,
        SEVERITY_WARN,
        AuditEvent,
        AuditQueryEngine,
    )

__all__ = [
    "SEVERITY_ERROR",
    "SEVERITY_INFO",
    "SEVERITY_WARN",
    "AuditEvent",
    "AuditQueryEngine",
]


def __getattr__(name: str) -> object:
    if name in _PRIVATE_EXPORTS or not name.startswith("_"):
        return getattr(import_module(_TARGET_MODULE), name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def __dir__() -> list[str]:
    return sorted(set(globals()) | set(__all__))
