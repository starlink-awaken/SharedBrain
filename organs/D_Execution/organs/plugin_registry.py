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
# Plugin Registry ≡ Module
# 内涵 ≝ {Plugin, Registry}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, PluginRegistry)}
# 功能 ⊢ {Plugin_Registry, Init_Plugin, Validate_Registry}
# =============================================================================

# ---
# domain: D-Execution
# layer: organ
# status: active
# ---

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
