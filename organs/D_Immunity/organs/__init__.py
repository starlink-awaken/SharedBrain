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

"""D-Immunity organs package."""


from importlib import import_module

from organs.D_Immunity.organs.llm_retry import ExponentialBackoff  # noqa: F401


def __getattr__(name: str) -> object:
    """Expose stable D-Immunity shared factories lazily."""
    if name != "get_extension_security_validator":
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    value = import_module(
        "organs.D_Immunity.organs.extension_security_validator"
    )
    factory = value.get_extension_security_validator
    globals()[name] = factory
    return factory

__all__ = [
    "ExponentialBackoff",
    "get_extension_security_validator",
]
