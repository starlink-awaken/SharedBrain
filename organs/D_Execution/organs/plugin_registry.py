# ---
# domain: D-Execution
# layer: organ
# status: active
# ---
from __future__ import annotations

"""Compatibility facade for the migrated D-Extension plugin registry surface."""

from importlib import import_module

_TARGET_MODULE = "organs.D_Extension.organs.plugin.plugin_registry"

__all__ = [  # noqa: F822
    "PluginRegistry",
    "RegistryEntry",
]


def __getattr__(name: str) -> object:
    if name.startswith("_"):
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    return getattr(import_module(_TARGET_MODULE), name)


def __dir__() -> list[str]:
    return sorted(set(globals()) | set(__all__))
