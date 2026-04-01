# ---
# domain: D-Execution
# layer: organ
# status: active
# ---
from __future__ import annotations

"""Compatibility facade for the migrated D-Continuity atomic-state surface."""

from importlib import import_module

_TARGET_MODULE = "organs.D_Continuity.organs.state.atomic_state_manager"
_PRIVATE = {"_state", "_lock"}
__all__ = ['logger', 'TransactionStatus', 'Transaction', 'OptimisticLockError', 'VersionConflictError', 'WorkerLockError', 'AtomicStateManager', 'create_atomic_manager']


def __getattr__(name: str) -> object:
    if name in _PRIVATE or name.startswith("__"):
        raise AttributeError(name)
    return getattr(import_module(_TARGET_MODULE), name)


def __dir__() -> list[str]:
    return sorted(set(globals()) | set(__all__))
