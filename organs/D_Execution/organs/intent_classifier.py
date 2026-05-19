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
# Intent Classifier ≡ Module
# 内涵 ≝ {Intent, Classifier}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, IntentClassifier)}
# 功能 ⊢ {Intent_Classifier, Init_Intent, Validate_Classifier}
# =============================================================================

# ---
# domain: D-Execution
# layer: organ
# status: deprecated-shim
# ---

"""Deprecated: use organs.D_Intelligence.organs.intent_classifier directly. Compatibility facade for the migrated D-Intelligence intent-classifier surface."""

from importlib import import_module

_TARGET_MODULE = "organs.D_Intelligence.organs.intent_classifier"
_PRIVATE_EXPORTS = set()
__all__ = [  # noqa: F822
    "ClassificationResult",
    "ComplexityLevel",
    "IntentClassifier",
]


def __getattr__(name: str) -> object:
    if name in _PRIVATE_EXPORTS or not name.startswith("_"):
        return getattr(import_module(_TARGET_MODULE), name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def __dir__() -> list[str]:
    return sorted(set(globals()) | set(__all__))
