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

# ---
# domain: D-Immunity
# layer: organ
# status: active
# ---
"""
quantum_safe — Extracted algorithm implementations for quantum-safe cryptography.

Re-exports all public symbols for convenience.
"""


from organs.D_Immunity.organs.quantum_safe._types import (
    PYCRYPTODOME_AVAILABLE,
    EncapsulationResult,
    FeatureFlags,
    KeyPair,
    QuantumAlgorithm,
    Signature,
)
from organs.D_Immunity.organs.quantum_safe.ciphers import AES256GCM, TraditionalCipher
from organs.D_Immunity.organs.quantum_safe.hybrid import HybridEncryption
from organs.D_Immunity.organs.quantum_safe.mlkem import MLKEM
from organs.D_Immunity.organs.quantum_safe.slhdsa import SLHDSA

__all__ = [
    "AES256GCM",
    "EncapsulationResult",
    "FeatureFlags",
    "HybridEncryption",
    "KeyPair",
    "MLKEM",
    "PYCRYPTODOME_AVAILABLE",
    "QuantumAlgorithm",
    "SLHDSA",
    "Signature",
    "TraditionalCipher",
]
