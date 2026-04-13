# ---
# domain: D-Execution
# layer: organ
# status: active
# ---
from __future__ import annotations

"""Compatibility facade for the migrated D-Extension interface surface."""

from importlib import import_module

_TARGET_MODULE = "organs.D_Extension.organs.core.extension_interface"

__all__ = [  # noqa: F822
    "ExtensionManifest",
    "InstallContext",
    "UnifiedExtension",
]


def __getattr__(name: str) -> object:
    if name.startswith("_"):
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    return getattr(import_module(_TARGET_MODULE), name)


def __dir__() -> list[str]:
    return sorted(set(globals()) | set(__all__))
