"""Z-Spore Init — Bootstrap primitives.

Provides BaseMembrane and Bootloader for system initialization.
"""

from __future__ import annotations

from importlib import import_module
from typing import Any

__all__ = ["base_membrane", "organ_protocol", "trace_context"]


def __getattr__(name: str) -> Any:
    if name in __all__:
        return import_module(f"{__name__}.{name}")
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
