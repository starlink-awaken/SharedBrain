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
# Perception Manager ≡ Manager
# 内涵 ≝ {Perception, Manager}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, PerceptionManager)}
# 功能 ⊢ {Perception_Manager, Init_Perception, Validate_Manager}
# =============================================================================

# ---
# domain: D-Execution
# layer: organ
# status: deprecated-shim
# ---

"""Deprecated: use organs.D_Intelligence.organs.perception_manager directly. Compatibility facade for the migrated D-Intelligence perception-manager surface."""

from importlib import import_module

_TARGET_MODULE = "organs.D_Intelligence.organs.perception_manager"
_PRIVATE_EXPORTS = set()
__all__ = [  # noqa: F822
    "PerceptionManager",
    "Perception",
]


def __getattr__(name: str) -> object:
    if name in _PRIVATE_EXPORTS or not name.startswith("_"):
        return getattr(import_module(_TARGET_MODULE), name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def __dir__() -> list[str]:
    return sorted(set(globals()) | set(__all__))
