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
# Model Validator ≡ Validator
# 内涵 ≝ {Model, Validator}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, ModelValidator)}
# 功能 ⊢ {Model_Validator, Init_Model, Validate_Validator}
# =============================================================================

# ---
# domain: D-Execution
# layer: organ
# status: active
# ---

"""Compatibility facade for the migrated D-Harness model-validator surface."""

from importlib import import_module

_TARGET_MODULE = "organs.D_Harness.organs.validation.model_validator"
_PRIVATE_EXPORTS = set()
__all__ = ['ValidationStatus', 'ValidationResult', 'ModelValidator']  # noqa: F822


def __getattr__(name: str) -> object:
    if name in _PRIVATE_EXPORTS or not name.startswith("_"):
        return getattr(import_module(_TARGET_MODULE), name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def __dir__() -> list[str]:
    return sorted(set(globals()) | set(__all__))
