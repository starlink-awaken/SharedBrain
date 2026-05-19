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
#  Types ≡ Module
# 内涵 ≝ {, Types}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Types)}
# 功能 ⊢ {Init_ Types, Execute_ Types, Validate_ Types}
# =============================================================================

# ---
# domain: D-Immunity
# layer: organ
# status: active
# ---
"""
Shared types and utilities for quantum-safe cryptography subpackage.

Defines enums, dataclasses, feature flags, and pycryptodome availability
used across all quantum_safe submodules.
"""


import importlib
import os
import time
from dataclasses import dataclass
from enum import Enum
from typing import ClassVar


def _load_feature_flags_class() -> object | None:
    try:
        module = importlib.import_module("organs.D_Genesis.config.feature_flags")
        return module.FeatureFlags
    except (ImportError, ModuleNotFoundError, AttributeError):
        return None


class FeatureFlags:
    """Lazy feature-flag facade that avoids static cross-organ imports."""

    EXPERIMENTAL_PQC: ClassVar[str] = "experimental_pqc"
    AES_GCM_MIGRATION: ClassVar[str] = "aes_gcm_migration"

    @staticmethod
    def is_enabled(flag: str) -> bool:
        feature_flags = _load_feature_flags_class()
        if feature_flags is not None:
            return bool(feature_flags.is_enabled(flag))
        return os.environ.get(f"BOS_FLAG_{flag.upper()}") == "1"

    @staticmethod
    def set_enabled(flag: str, enabled: bool) -> None:
        feature_flags = _load_feature_flags_class()
        if feature_flags is not None:
            feature_flags.set_enabled(flag, enabled)
            return
        if enabled:
            os.environ[f"BOS_FLAG_{flag.upper()}"] = "1"
            return
        os.environ.pop(f"BOS_FLAG_{flag.upper()}", None)


# Try to import pycryptodome for real crypto operations
try:
    from Crypto.Cipher import AES  # noqa: F401
    from Crypto.Hash import SHA3_256, SHA256  # noqa: F401
    from Crypto.Protocol.KDF import scrypt  # noqa: F401
    from Crypto.Random import get_random_bytes  # noqa: F401

    PYCRYPTODOME_AVAILABLE = True
except ImportError:
    PYCRYPTODOME_AVAILABLE = False


class QuantumAlgorithm(Enum):
    """Quantum-safe algorithm enumeration"""

    ML_KEM_512 = "ML-KEM-512"  # NIST Level 1
    ML_KEM_768 = "ML-KEM-768"  # NIST Level 3 (recommended)
    ML_KEM_1024 = "ML-KEM-1024"  # NIST Level 5
    SLH_DSA_SHA2_128S = "SLH-DSA-SHA2-128s"
    SLH_DSA_SHA2_128F = "SLH-DSA-SHA2-128f"
    SLH_DSA_SHA2_256S = "SLH-DSA-SHA2-256s"


@dataclass
class KeyPair:
    """Key pair dataclass"""

    public_key: bytes
    private_key: bytes
    algorithm: QuantumAlgorithm
    created_at: float = 0.0

    def __post_init__(self) -> None:
        if self.created_at == 0.0:
            self.created_at = time.time()


@dataclass
class EncapsulationResult:
    """Key encapsulation result"""

    ciphertext: bytes
    shared_secret: bytes


@dataclass
class Signature:
    """Digital signature dataclass"""

    value: bytes
    message_hash: str
    timestamp: float
    algorithm: QuantumAlgorithm
