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
# Test Crypto Agility ≡ Test
# 内涵 ≝ {Test, Crypto, Agility}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestCryptoAgility)}
# 功能 ⊢ {Test_Crypto, Crypto_Agility, Agility_Init}
# =============================================================================

# ---
# domain: D-Immunity
# layer: test
# status: active
# ---
"""Cryptographic agility regression tests."""

from datetime import datetime

import pytest

from nucleus.Z_Microkernel.organs.domain import security as security_module
from nucleus.Z_Microkernel.organs.domain.security import DomainEncryptor, EncryptedMessage


def test_encrypt_requires_strong_crypto(monkeypatch):
    """Encryption requests fail fast when strong crypto is unavailable."""
    monkeypatch.setattr(security_module, "CRYPTO_AVAILABLE", False)

    encryptor = DomainEncryptor()
    encryptor.setup_domain_key("execution")
    encryptor.setup_domain_key("memory")

    with pytest.raises(RuntimeError, match="cryptography"):
        encryptor.encrypt("execution", "memory", b"secret message")


def test_decrypt_requires_strong_crypto(monkeypatch):
    """Decryption requests fail fast when strong crypto is unavailable."""
    monkeypatch.setattr(security_module, "CRYPTO_AVAILABLE", False)

    encryptor = DomainEncryptor()
    encryptor.setup_domain_key("execution")
    encryptor.setup_domain_key("memory")
    encrypted = EncryptedMessage(
        ciphertext=b"ciphertext",
        nonce=b"0123456789ab",
        auth_tag=b"",
        sender_domain="execution",
        receiver_domain="memory",
        timestamp=datetime.now(),
    )

    with pytest.raises(RuntimeError, match="cryptography"):
        encryptor.decrypt("memory", "execution", encrypted)


@pytest.mark.skip(reason="CryptoAgility module not yet integrated — TODO: integrate nucleus/Z_Crypto/CryptoAgility")
def test_new_data_uses_gcm():
    """Post-migration encrypt() uses AES-256-GCM."""
    pytest.xfail("Pending CryptoAgility integration")


@pytest.mark.skip(reason="CryptoAgility module not yet integrated")
def test_xor_legacy_decryption():
    """Data encrypted with old XOR scheme can still be decrypted."""
    pytest.xfail("Pending CryptoAgility integration")


@pytest.mark.skip(reason="CryptoAgility module not yet integrated")
def test_migration_re_encrypts_old_records():
    """Migrate tool re-encrypts XOR records to GCM."""
    pytest.xfail("Pending CryptoAgility integration")


@pytest.mark.skip(reason="CryptoAgility module not yet integrated")
def test_weak_key_detected_for_xor_era():
    """Keys used in XOR era are flagged as weak after migration deadline."""
    pytest.xfail("Pending CryptoAgility integration")
