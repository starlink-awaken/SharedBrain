# ---
# domain: D-Excretion
# layer: organ
# status: active
# ---
from __future__ import annotations

"""Compatibility facade for the migrated D-Excretion knowledge_distillation_pipeline surface."""

from importlib import import_module

_TARGET_MODULE = "organs.D_Excretion.organs.distillation.knowledge_distillation_pipeline"
_PRIVATE_EXPORTS: set[str] = set()


def __getattr__(name: str) -> object:
    if name in _PRIVATE_EXPORTS or not name.startswith("_"):
        return getattr(import_module(_TARGET_MODULE), name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def __dir__() -> list[str]:
    target_module = import_module(_TARGET_MODULE)
    public_names = {name for name in dir(target_module) if not name.startswith("_")}
    return sorted(set(globals()) | public_names)
