# ---
# domain: D-Execution
# layer: organ
# status: active
# ---
from __future__ import annotations

"""Compatibility facade for the migrated D-Harness controller surface."""

from importlib import import_module

_TARGET_MODULE = "organs.D_Harness.organs.core.harness_controller"
_PRIVATE_EXPORTS = set()
__all__ = ['BOS_ROOT', 'HarnessController', 'get_harness_controller', 'reset_harness_controller', 'call_tool', 'create_snapshot', 'rollback', 'validate_model', 'reshape_output']  # noqa: F822


def __getattr__(name: str) -> object:
    if name in _PRIVATE_EXPORTS or not name.startswith("_"):
        return getattr(import_module(_TARGET_MODULE), name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def __dir__() -> list[str]:
    return sorted(set(globals()) | set(__all__))
