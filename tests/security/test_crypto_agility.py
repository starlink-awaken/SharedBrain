# ---
# domain: D-Immunity
# layer: test
# status: active
# ---
"""Cryptographic agility placeholder tests."""

import pytest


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
