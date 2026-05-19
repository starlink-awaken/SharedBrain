"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Microkernel/AGENTS.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Intent Classifier ≡ Module
# 内涵 ≝ {Intent, Classifier}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, IntentClassifier)}
# 功能 ⊢ {Intent_Classifier, Init_Intent, Validate_Classifier}
# =============================================================================

# ---
# Type: Interface
# Status: ACTIVE
# Layer: L1
# Domain: nucleus.interfaces
# ---
"""Facade: Re-export from Z-Spore interfaces (TD-023 migration)."""
from nucleus.Z_Spore.interfaces.intent_classifier import (  # noqa: F401
    ClassificationResult,
    ComplexityLevel,
    IntentClassifier,
)

