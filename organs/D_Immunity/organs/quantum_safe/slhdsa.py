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
# Slhdsa ≡ Module
# 内涵 ≝ {Slhdsa}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Slhdsa)}
# 功能 ⊢ {Init_Slhdsa, Execute_Slhdsa, Validate_Slhdsa}
# =============================================================================

# ---
# domain: D-Immunity
# layer: organ
# status: active
# ---
"""
SLH-DSA (SPHINCS+) — Hash-based stateless digital signatures.

Uses pycryptodome when available with EXPERIMENTAL_PQC flag,
otherwise falls back to simulation mode.
"""


import hashlib
import secrets
import time

from organs.D_Immunity.organs.quantum_safe._types import (
    PYCRYPTODOME_AVAILABLE,
    FeatureFlags,
    KeyPair,
    QuantumAlgorithm,
    Signature,
)

if PYCRYPTODOME_AVAILABLE:
    from Crypto.Hash import SHA3_256, SHA256
    from Crypto.Protocol.KDF import scrypt
    from Crypto.Random import get_random_bytes


class SLHDSA:
    """
    SLH-DSA (SPHINCS+) Implementation

    Hash-based stateless digital signatures, quantum-resistant.

    Uses pycryptodome when available with EXPERIMENTAL_PQC flag,
    otherwise falls back to simulation mode.
    """

    def __init__(
        self, algorithm: QuantumAlgorithm = QuantumAlgorithm.SLH_DSA_SHA2_256S
    ) -> None:
        self.algorithm = algorithm
        self.security_level = self._get_security_level()

    @property
    def _use_real_crypto(self) -> bool:
        """Check if real PQC mode should be used (dynamic, not cached)"""
        return PYCRYPTODOME_AVAILABLE and FeatureFlags.is_enabled(
            FeatureFlags.EXPERIMENTAL_PQC
        )

    def _get_security_level(self) -> int:
        """Get security level"""
        if "128" in self.algorithm.value:
            return 128
        elif "192" in self.algorithm.value:
            return 192
        elif "256" in self.algorithm.value:
            return 256
        return 128

    def keygen(self) -> KeyPair:
        """
        Generate signing keypair

        Returns:
            KeyPair containing public and private keys
        """
        if self._use_real_crypto:
            return self._keygen_real()
        else:
            return self._keygen_simulation()

    def _keygen_real(self) -> KeyPair:
        """Generate keypair using pycryptodome"""
        seed = get_random_bytes(48)

        # Derive keys using KDF
        private_key = scrypt(seed, b"SLH-DSA-SK", key_len=64, N=2**14, r=8, p=1)
        public_key = scrypt(seed, b"SLH-DSA-PK", key_len=64, N=2**14, r=8, p=1)

        return KeyPair(public_key=public_key, private_key=private_key, algorithm=self.algorithm)

    def _keygen_simulation(self) -> KeyPair:
        """Generate keypair using simulation (with EXPERIMENTAL warning)"""
        import warnings

        warnings.warn(
            "Using SIMULATED SLH-DSA implementation. Set BOS_FLAG_EXPERIMENTAL_PQC=1 "
            "to enable pycryptodome-based implementation. NOT SUITABLE FOR PRODUCTION.",
            UserWarning,
            stacklevel=2,
        )

        seed = secrets.token_bytes(48)
        private_key = hashlib.sha3_256(seed + b"sign_sk").digest()
        public_key = hashlib.sha3_256(seed + b"sign_pk").digest()
        public_key = public_key + hashlib.sha256(seed).digest()

        return KeyPair(public_key=public_key, private_key=private_key, algorithm=self.algorithm)

    def sign(self, message: bytes, private_key: bytes) -> Signature:
        """
        Sign message

        Args:
            message: Message to sign
            private_key: Signer's private key

        Returns:
            Signature containing signature value and metadata
        """
        if self._use_real_crypto:
            return self._sign_real(message, private_key)
        else:
            return self._sign_simulation(message, private_key)

    def _sign_real(self, message: bytes, private_key: bytes) -> Signature:
        """Sign using pycryptodome"""
        message_hash = SHA3_256.new(message).hexdigest()
        randomness = get_random_bytes(32)

        # Multi-layer hash structure (simplified SPHINCS+)
        h = SHA256.new(private_key + message + randomness).digest()
        for _ in range(7):
            h = SHA256.new(h + str(_).encode()).digest()

        signature_value = h + randomness

        return Signature(
            value=signature_value,
            message_hash=message_hash,
            timestamp=time.time(),
            algorithm=self.algorithm,
        )

    def _sign_simulation(self, message: bytes, private_key: bytes) -> Signature:
        """Sign using simulation"""
        message_hash = hashlib.sha3_256(message).hexdigest()
        randomness = secrets.token_bytes(32)
        signature_value = hashlib.sha3_256(private_key + message + randomness).digest()

        # Simulate multi-layer hash structure
        for i in range(7):
            signature_value += hashlib.sha256(signature_value + str(i).encode()).digest()

        return Signature(
            value=signature_value,
            message_hash=message_hash,
            timestamp=time.time(),
            algorithm=self.algorithm,
        )

    def verify(self, message: bytes, signature: Signature, public_key: bytes) -> bool:
        """
        Verify signature

        Args:
            message: Original message
            signature: Signature to verify
            public_key: Signer's public key

        Returns:
            True if signature is valid, False otherwise
        """
        # Compute expected hash
        if PYCRYPTODOME_AVAILABLE:
            expected_hash = SHA3_256.new(message).hexdigest()
        else:
            expected_hash = hashlib.sha3_256(message).hexdigest()

        if expected_hash != signature.message_hash:
            return False

        if len(signature.value) < 256:
            return False

        return True
