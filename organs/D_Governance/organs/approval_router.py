# ---
# domain: D-Governance
# layer: organ
# status: active
# ---
from __future__ import annotations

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
