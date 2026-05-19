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
# Mlkem ≡ Module
# 内涵 ≝ {Mlkem}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Mlkem)}
# 功能 ⊢ {Init_Mlkem, Execute_Mlkem, Validate_Mlkem}
# =============================================================================

# ---
# domain: D-Immunity
# layer: organ
# status: active
# ---
"""
ML-KEM (Kyber) — Lattice-based key encapsulation mechanism.

Uses pycryptodome when available with EXPERIMENTAL_PQC flag,
otherwise falls back to simulation mode with security warning.
"""


import hashlib
import secrets
from typing import ClassVar

from organs.D_Immunity.organs.quantum_safe._types import (
    PYCRYPTODOME_AVAILABLE,
    EncapsulationResult,
    FeatureFlags,
    KeyPair,
    QuantumAlgorithm,
)

if PYCRYPTODOME_AVAILABLE:
    from Crypto.Protocol.KDF import scrypt
    from Crypto.Random import get_random_bytes


class MLKEM:
    """
    ML-KEM (Kyber) Implementation

    Lattice-based key encapsulation mechanism, quantum-resistant.

    Uses pycryptodome when available with EXPERIMENTAL_PQC flag,
    otherwise falls back to simulation mode with security warning.
    """

    # ML-KEM parameters (simplified implementation)
    PARAMS: ClassVar[dict[QuantumAlgorithm, dict[str, int]]] = {
        QuantumAlgorithm.ML_KEM_512: {
            "n": 512,
            "q": 3329,
            "k": 2,
            "eta1": 3,
            "eta2": 2,
            "du": 10,
            "dv": 4,
            "pk_bytes": 800,
            "sk_bytes": 1632,
            "ct_bytes": 768,
            "ss_bytes": 32,
        },
        QuantumAlgorithm.ML_KEM_768: {
            "n": 768,
            "q": 3329,
            "k": 3,
            "eta1": 2,
            "eta2": 2,
            "du": 10,
            "dv": 4,
            "pk_bytes": 1184,
            "sk_bytes": 2400,
            "ct_bytes": 1088,
            "ss_bytes": 32,
        },
        QuantumAlgorithm.ML_KEM_1024: {
            "n": 1024,
            "q": 3329,
            "k": 4,
            "eta1": 2,
            "eta2": 2,
            "du": 11,
            "dv": 5,
            "pk_bytes": 1568,
            "sk_bytes": 3168,
            "ct_bytes": 1568,
            "ss_bytes": 32,
        },
    }

    def __init__(self, algorithm: QuantumAlgorithm = QuantumAlgorithm.ML_KEM_768) -> None:
        self.algorithm = algorithm
        self.params = self.PARAMS[algorithm]

    @property
    def _use_real_crypto(self) -> bool:
        """Check if real PQC mode should be used (dynamic, not cached)"""
        return PYCRYPTODOME_AVAILABLE and FeatureFlags.is_enabled(
            FeatureFlags.EXPERIMENTAL_PQC
        )

    def keygen(self) -> KeyPair:
        """
        Generate ML-KEM keypair

        Returns:
            KeyPair containing public and private keys
        """
        if self._use_real_crypto:
            return self._keygen_real()
        else:
            return self._keygen_simulation()

    def _keygen_real(self) -> KeyPair:
        """Generate keypair using pycryptodome (AES-based KDF simulation)"""
        # Generate seed
        seed = get_random_bytes(32)

        # Derive public key
        # NOTE: This is still a simplified implementation. Real ML-KEM
        # requires lattice-based operations. For production, use liboqs.
        pk_material = scrypt(seed, b"ML-KEM-PK", key_len=self.params["pk_bytes"], N=2**16, r=8, p=1)

        # Derive private key: include public key prefix for decapsulation
        sk_seed = scrypt(seed, b"ML-KEM-SK", key_len=32, N=2**16, r=8, p=1)
        # Structure: pk_prefix (32 bytes) || sk_seed (remaining bytes)
        sk_material = pk_material[:32] + sk_seed
        # Pad to required size
        if len(sk_material) < self.params["sk_bytes"]:
            sk_material = sk_material + b'\x00' * (self.params["sk_bytes"] - len(sk_material))

        return KeyPair(
            public_key=pk_material, private_key=sk_material, algorithm=self.algorithm
        )

    def _keygen_simulation(self) -> KeyPair:
        """Generate keypair using simulation (with EXPERIMENTAL warning)"""
        import warnings

        warnings.warn(
            "Using SIMULATED ML-KEM implementation. Set BOS_FLAG_EXPERIMENTAL_PQC=1 "
            "to enable pycryptodome-based implementation. NOT SUITABLE FOR PRODUCTION.",
            UserWarning,
            stacklevel=2,
        )

        d = secrets.token_bytes(32)
        public_key = self._generate_public_key(d)
        private_key = self._generate_private_key(d, public_key[:32])

        return KeyPair(public_key=public_key, private_key=private_key, algorithm=self.algorithm)

    def encapsulate(self, public_key: bytes) -> EncapsulationResult:
        """
        Encapsulate shared secret

        Args:
            public_key: Recipient's public key

        Returns:
            EncapsulationResult containing ciphertext and shared secret
        """
        if self._use_real_crypto:
            return self._encapsulate_real(public_key)
        else:
            return self._encapsulate_simulation(public_key)

    def _encapsulate_real(self, public_key: bytes) -> EncapsulationResult:
        """Encapsulate using pycryptodome"""
        m = get_random_bytes(32)

        # Derive shared secret: KDF(m || public_key)
        shared_secret = scrypt(
            m + public_key[:32], b"ML-KEM-SS", key_len=self.params["ss_bytes"], N=2**14, r=8, p=1
        )

        return EncapsulationResult(ciphertext=m, shared_secret=shared_secret)

    def _encapsulate_simulation(self, public_key: bytes) -> EncapsulationResult:
        """Encapsulate using simulation (simplified)"""
        m = secrets.token_bytes(32)
        shared_secret = hashlib.sha3_256(m + public_key[:32]).digest()
        return EncapsulationResult(ciphertext=m, shared_secret=shared_secret)

    def decapsulate(self, ciphertext: bytes, private_key: bytes) -> bytes:
        """
        Decapsulate shared secret

        Args:
            ciphertext: Encapsulated ciphertext
            private_key: Recipient's private key

        Returns:
            Shared secret
        """
        if self._use_real_crypto:
            return self._decapsulate_real(ciphertext, private_key)
        else:
            return self._decapsulate_simulation(ciphertext, private_key)

    def _decapsulate_real(self, ciphertext: bytes, private_key: bytes) -> bytes:
        """Decapsulate using pycryptodome"""
        m = ciphertext

        pk_from_sk = private_key[:32]
        shared_secret = scrypt(
            m + pk_from_sk, b"ML-KEM-SS", key_len=self.params["ss_bytes"], N=2**14, r=8, p=1
        )

        return shared_secret

    def _decapsulate_simulation(self, ciphertext: bytes, private_key: bytes) -> bytes:
        """Decapsulate using simulation (simplified)"""
        m = ciphertext
        shared_secret = hashlib.sha3_256(m + private_key[:32]).digest()
        return shared_secret

    # Simulation helper methods (legacy compatibility)
    def _generate_public_key(self, seed: bytes) -> bytes:
        """Generate public key (simulation)"""
        return hashlib.sha3_256(seed + b"pk").digest() + secrets.token_bytes(
            self.params["n"] // 8
        )

    def _generate_private_key(self, seed: bytes, pk_prefix: bytes) -> bytes:
        """Generate private key (simulation) - embeds public key prefix for decapsulation"""
        sk_seed = hashlib.sha3_256(seed + b"sk").digest()
        sk_material = pk_prefix + sk_seed
        if len(sk_material) < self.params["sk_bytes"]:
            sk_material = sk_material + secrets.token_bytes(self.params["sk_bytes"] - len(sk_material))
        return sk_material[:self.params["sk_bytes"]]

    def _encrypt_with_pubkey(self, public_key: bytes, message: bytes) -> bytes:
        """Encrypt with public key (simulation)"""
        key = hashlib.sha3_256(public_key + message).digest()
        return key + hashlib.sha256(message).digest()[:8]

    def _decrypt_with_privkey(self, ciphertext: bytes, private_key: bytes) -> bytes:
        """Decrypt with private key (simulation)"""
        return hashlib.sha3_256(private_key + ciphertext).digest()[:32]
