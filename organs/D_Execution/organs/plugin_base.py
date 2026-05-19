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
# Plugin Base ≡ Module
# 内涵 ≝ {Plugin, Base}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, PluginBase)}
# 功能 ⊢ {Plugin_Base, Init_Plugin, Validate_Base}
# =============================================================================

# ---
# domain: D-Execution
# layer: organ
# status: active
# ---

"""Compatibility facade for the migrated D-Extension plugin base surface."""

from importlib import import_module

_TARGET_MODULE = "organs.D_Extension.organs.plugin.plugin_base"

__all__ = [  # noqa: F822
    "BosPlugin",
    "PluginState",
]


def __getattr__(name: str) -> object:
    if name.startswith("_"):
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    return getattr(import_module(_TARGET_MODULE), name)


def __dir__() -> list[str]:
    return sorted(set(globals()) | set(__all__))
