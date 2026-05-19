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
# Hybrid ≡ Module
# 内涵 ≝ {Hybrid}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Hybrid)}
# 功能 ⊢ {Init_Hybrid, Execute_Hybrid, Validate_Hybrid}
# =============================================================================

# ---
# domain: D-Immunity
# layer: organ
# status: active
# ---
"""
Hybrid encryption — combines traditional ECC and quantum-safe algorithms.
"""


import hashlib

from organs.D_Immunity.organs.quantum_safe._types import (
    PYCRYPTODOME_AVAILABLE,
    KeyPair,
    QuantumAlgorithm,
)
from organs.D_Immunity.organs.quantum_safe.ciphers import TraditionalCipher
from organs.D_Immunity.organs.quantum_safe.mlkem import MLKEM

if PYCRYPTODOME_AVAILABLE:
    from Crypto.Hash import SHA3_256


class HybridEncryption:
    """
    Hybrid encryption system
    Combines traditional ECC and quantum-safe algorithms
    """

    def __init__(self) -> None:
        self.ml_kem = MLKEM(QuantumAlgorithm.ML_KEM_768)
        self.traditional_cipher = TraditionalCipher()

    def keygen_hybrid(self) -> tuple[KeyPair, KeyPair]:
        """
        Generate hybrid keypair

        Returns:
            Tuple of (post_quantum_keypair, traditional_keypair)
        """
        pq_keypair = self.ml_kem.keygen()
        traditional_keypair = self.traditional_cipher.keygen()
        return pq_keypair, traditional_keypair

    def encapsulate_hybrid(
        self, pq_pubkey: bytes, trad_pubkey: bytes
    ) -> tuple[bytes, bytes, bytes]:
        """
        Hybrid key encapsulation

        Args:
            pq_pubkey: Post-quantum public key
            trad_pubkey: Traditional public key

        Returns:
            Tuple of (pq_ciphertext, trad_ciphertext, combined_secret)
        """
        ml_kem_result = self.ml_kem.encapsulate(pq_pubkey)
        trad_result = self.traditional_cipher.encapsulate(trad_pubkey)

        if PYCRYPTODOME_AVAILABLE:
            combined_secret = SHA3_256.new(
                ml_kem_result.shared_secret + trad_result.shared_secret
            ).digest()
        else:
            combined_secret = hashlib.sha3_256(
                ml_kem_result.shared_secret + trad_result.shared_secret
            ).digest()

        return ml_kem_result.ciphertext, trad_result.ciphertext, combined_secret

    def decapsulate_hybrid(
        self, pq_ciphertext: bytes, trad_ciphertext: bytes, pq_privkey: bytes, trad_privkey: bytes
    ) -> bytes:
        """
        Hybrid key decapsulation

        Args:
            pq_ciphertext: Post-quantum ciphertext
            trad_ciphertext: Traditional ciphertext
            pq_privkey: Post-quantum private key
            trad_privkey: Traditional private key

        Returns:
            Combined shared secret
        """
        pq_secret = self.ml_kem.decapsulate(pq_ciphertext, pq_privkey)
        trad_secret = self.traditional_cipher.decapsulate(trad_ciphertext, trad_privkey)

        if PYCRYPTODOME_AVAILABLE:
            return SHA3_256.new(pq_secret + trad_secret).digest()
        else:
            return hashlib.sha3_256(pq_secret + trad_secret).digest()
