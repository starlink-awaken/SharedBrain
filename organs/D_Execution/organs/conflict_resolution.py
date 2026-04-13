# ---
# domain: D-Execution
# layer: organ
# status: active
# ---
from __future__ import annotations

"""Compatibility facade for the migrated D-Continuity conflict-resolution surface."""

from importlib import import_module

_TARGET_MODULE = "organs.D_Continuity.organs.continuity.conflict_resolution"
_PRIVATE_EXPORTS = set()
__all__ = ['ConflictResolution', 'ResolutionStrategy', 'ConflictSeverity', 'ConflictRecord', 'ConflictEntry', 'VectorClock', 'LWWRegister', 'ORSet']  # noqa: F822


def __getattr__(name: str) -> object:
    if name in _PRIVATE_EXPORTS or not name.startswith("_"):
        return getattr(import_module(_TARGET_MODULE), name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def __dir__() -> list[str]:
    return sorted(set(globals()) | set(__all__))
