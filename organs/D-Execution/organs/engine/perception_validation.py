# ---
# domain: D-Execution
# layer: organ
# status: deprecated-shim
# ---
from __future__ import annotations

"""Compatibility facade for the migrated D-Intelligence perception-validation surface."""

from importlib import import_module

_TARGET_MODULE = "organs.D_Intelligence.organs.engine.perception_validation"
_PRIVATE_EXPORTS = set()
__all__ = [  # noqa: F822
    "PerceptionInput",
    "ValidationResult",
    "PerceptionValidation",
]


def __getattr__(name: str) -> object:
    if name in _PRIVATE_EXPORTS or not name.startswith("_"):
        return getattr(import_module(_TARGET_MODULE), name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def __dir__() -> list[str]:
    return sorted(set(globals()) | set(__all__))
