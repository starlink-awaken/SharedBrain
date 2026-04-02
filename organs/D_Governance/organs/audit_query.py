# ---
# domain: D-Governance
# layer: organ
# status: active
# ---
from __future__ import annotations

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
