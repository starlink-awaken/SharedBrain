from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Tool Dispatcher ≡ Tool
# 内涵 ≝ {Tool, Dispatcher}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, ToolDispatcher)}
# 功能 ⊢ {Tool_Dispatcher, Init_Tool, Validate_Dispatcher}
# =============================================================================

# ---
# domain: D-Execution
# layer: organ
# status: deprecated-shim
# ---

"""Backward-compat shim — canonical module moved to D-Extension."""

from importlib import import_module

_TARGET_MODULE = "organs.D_Extension.organs.tool.tool_dispatcher"

__all__ = [  # noqa: F822
    "Dispatcher",
    "ToolDispatcher",
]


def __getattr__(name: str) -> object:
    if name.startswith("_"):
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    return getattr(import_module(_TARGET_MODULE), name)


def __dir__() -> list[str]:
    return sorted(set(globals()) | set(__all__))
