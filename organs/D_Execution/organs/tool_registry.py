# ---
# domain: D-Execution
# layer: organ
# status: deprecated-shim
# ---
from __future__ import annotations

"""Backward-compat shim — canonical module moved to D-Extension."""

from importlib import import_module

_TARGET_MODULE = "organs.D_Extension.organs.tool.tool_registry"

__all__ = [  # noqa: F822
    "ParameterSchema",
    "ToolCall",
    "ToolRegistry",
    "ToolResult",
    "ToolSchema",
    "get_default_registry",
]


def __getattr__(name: str) -> object:
    if name.startswith("_"):
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    return getattr(import_module(_TARGET_MODULE), name)


def __dir__() -> list[str]:
    return sorted(set(globals()) | set(__all__))
