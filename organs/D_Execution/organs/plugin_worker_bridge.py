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
# Plugin Worker Bridge ≡ Worker
# 内涵 ≝ {Plugin, Worker, Bridge}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, PluginWorkerBridge)}
# 功能 ⊢ {Plugin_Worker, Worker_Bridge, Bridge_Init}
# =============================================================================

# ---
# domain: D-Execution
# layer: organ
# status: active
# ---

"""Compatibility facade for the migrated D-Extension worker bridge surface."""

from importlib import import_module

_TARGET_MODULE = "organs.D_Extension.organs.plugin.plugin_worker_bridge"

__all__ = [  # noqa: F822
    "MigrationHelper",
    "PluginRegistryBridge",
    "PluginWorkerAdapter",
]


def __getattr__(name: str) -> object:
    if name.startswith("_"):
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    return getattr(import_module(_TARGET_MODULE), name)


def __dir__() -> list[str]:
    return sorted(set(globals()) | set(__all__))
