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
#   Init   ≡ Module
# 内涵 ≝ {, , Init, , }
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Init)}
# 功能 ⊢ {Init_  Init  , Execute_  Init  , Validate_  Init  }
# =============================================================================

"""D-Economy organs package."""


from importlib import import_module


def __getattr__(name: str) -> object:
    """Expose stable D-Economy shared factories lazily."""
    if name != "get_ledger":
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    value = import_module(
        "organs.D_Economy.organs.energy_ledger"
    )
    factory = value.get_ledger
    globals()[name] = factory
    return factory


__all__ = ["get_ledger"]
