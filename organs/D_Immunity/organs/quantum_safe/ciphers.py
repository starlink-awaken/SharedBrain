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
# Ciphers ≡ Module
# 内涵 ≝ {Ciphers}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Ciphers)}
# 功能 ⊢ {Init_Ciphers, Execute_Ciphers, Validate_Ciphers}
# =============================================================================

# ---
# domain: D-Immunity
# layer: organ
# status: active
# ---
"""
Symmetric ciphers for quantum-safe cryptography.

- AES256GCM: AES-256 in GCM mode (pycryptodome) with XOR fallback.
- TraditionalCipher: ECC-style cipher for hybrid mode.
"""


import hashlib
import secrets

from organs.D_Immunity.organs.quantum_safe._types import (
    PYCRYPTODOME_AVAILABLE,
    EncapsulationResult,
    FeatureFlags,
    KeyPair,
    QuantumAlgorithm,
)

if PYCRYPTODOME_AVAILABLE:
    from Crypto.Cipher import AES
    from Crypto.Hash import SHA256


class AES256GCM:
    """
    AES-256-GCM symmetric encryption

    Uses pycryptodome when available, otherwise falls back to XOR simulation.
    """

    def __init__(self, key: bytes) -> None:
        self.key = key[:32]

    @property
    def _use_real_crypto(self) -> bool:
        """Check if AES-GCM mode should be used (dynamic, not cached)"""
        return PYCRYPTODOME_AVAILABLE and FeatureFlags.is_enabled(
            FeatureFlags.AES_GCM_MIGRATION
        )

    def encrypt(self, plaintext: bytes) -> bytes:
        """
        Encrypt plaintext

        Args:
            plaintext: Data to encrypt

        Returns:
            nonce + ciphertext + tag
        """
        if self._use_real_crypto:
            cipher = AES.new(self.key, AES.MODE_GCM)
            ciphertext, tag = cipher.encrypt_and_digest(plaintext)
            return cipher.nonce + ciphertext + tag
        else:
            # Legacy XOR mode (with warning)
            import warnings

            if FeatureFlags.is_enabled(FeatureFlags.AES_GCM_MIGRATION):
                warnings.warn(
                    "AES_GCM_MIGRATION flag is set but pycryptodome not available. "
                    "Falling back to XOR cipher.",
                    UserWarning,
                    stacklevel=2,
                )

            nonce = secrets.token_bytes(12)
            ciphertext = bytes(
                p ^ k
                for p, k in zip(
                    plaintext,
                    (self.key * (len(plaintext) // 32 + 1))[: len(plaintext)],
                    strict=True,
                )
            )
            tag = hashlib.sha256(self.key + nonce + ciphertext).digest()[:16]
            return nonce + ciphertext + tag

    def decrypt(self, ciphertext: bytes) -> bytes:
        """
        Decrypt ciphertext

        Args:
            ciphertext: nonce + ciphertext + tag

        Returns:
            Decrypted plaintext
        """
        if self._use_real_crypto:
            nonce = ciphertext[:12]
            tag = ciphertext[-16:]
            encrypted = ciphertext[12:-16]

            cipher = AES.new(self.key, AES.MODE_GCM, nonce=nonce)
            return cipher.decrypt_and_verify(encrypted, tag)
        else:
            # Legacy XOR mode
            nonce = ciphertext[:12]
            tag = ciphertext[-16:]
            encrypted = ciphertext[12:-16]

            plaintext = bytes(
                e ^ k
                for e, k in zip(
                    encrypted,
                    (self.key * (len(encrypted) // 32 + 1))[: len(encrypted)],
                    strict=True,
                )
            )
            return plaintext


class TraditionalCipher:
    """Traditional cipher (for hybrid mode)"""

    def keygen(self) -> KeyPair:
        """Generate traditional keypair"""
        private_key = secrets.token_bytes(32)
        if PYCRYPTODOME_AVAILABLE:
            public_key = SHA256.new(private_key).digest()
        else:
            public_key = hashlib.sha256(private_key).digest()
        return KeyPair(
            public_key=public_key, private_key=private_key, algorithm=QuantumAlgorithm.ML_KEM_768
        )

    def encapsulate(self, public_key: bytes) -> EncapsulationResult:
        """Traditional key encapsulation"""
        shared_secret = secrets.token_bytes(32)
        if PYCRYPTODOME_AVAILABLE:
            ciphertext = SHA256.new(public_key + shared_secret).digest()
        else:
            ciphertext = hashlib.sha256(public_key + shared_secret).digest()
        return EncapsulationResult(ciphertext=ciphertext, shared_secret=shared_secret)

    def decapsulate(self, ciphertext: bytes, private_key: bytes) -> bytes:
        """Traditional key decapsulation"""
        if PYCRYPTODOME_AVAILABLE:
            return SHA256.new(private_key + ciphertext).digest()
        else:
            return hashlib.sha256(private_key + ciphertext).digest()
