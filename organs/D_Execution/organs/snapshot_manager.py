# ---
# domain: D-Execution
# layer: organ
# status: active
# ---
from __future__ import annotations

"""Compatibility facade for the migrated D-Harness snapshot surface."""

from importlib import import_module

_TARGET_MODULE = "organs.D_Harness.organs.snapshot.snapshot_manager"
_PRIVATE_EXPORTS = set()
__all__ = ['StorageBackend', 'SnapshotInfo', 'OptimizedSnapshotManager']  # noqa: F822


def __getattr__(name: str) -> object:
    if name in _PRIVATE_EXPORTS or not name.startswith("_"):
        return getattr(import_module(_TARGET_MODULE), name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def __dir__() -> list[str]:
    return sorted(set(globals()) | set(__all__))
