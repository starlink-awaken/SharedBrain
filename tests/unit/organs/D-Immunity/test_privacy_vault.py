"""
---
Type: Tests
Status: ACTIVE
Version: 1.0.0
Layer: L3-Immunity
Summary: Privacy Vault PROTOTYPE warning compliance tests.
Authority: organs/D-Immunity/AGENTS.md
---

Verifies that PrivacyVault encryption is correctly marked as PROTOTYPE
and not production-ready.
"""

from __future__ import annotations

import importlib.util
from importlib import import_module
from pathlib import Path

import pytest

if __package__ in {None, ""}:
    bootstrap_path = Path(__file__).with_name("bootstrap.py")
    spec = importlib.util.spec_from_file_location(
        "tests_unit_organs_bootstrap",
        bootstrap_path,
    )
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load bootstrap helper from {bootstrap_path}")
    bootstrap_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bootstrap_module)
    ensure_project_root_on_sys_path = bootstrap_module.ensure_project_root_on_sys_path
else:
    ensure_project_root_on_sys_path = import_module(
        f"{__package__}.bootstrap"
    ).ensure_project_root_on_sys_path

ensure_project_root_on_sys_path()

import asyncio
import logging

from organs.D_Immunity.organs.privacy_vault import (
    FernetCipher,
    HomomorphicEngine,
    PrivacyLevel,
    PrivacyVault,
    ZKProver,
)


class TestPrivacyVaultPrototypeWarning:
    """Tests verifying PrivacyVault encryption is marked as PROTOTYPE."""

    def test_module_header_has_prototype_warning(self):
        """The privacy_vault module header declares PROTOTYPE status."""
        import organs.D_Immunity.organs.privacy_vault as pv_module

        source_file = Path(pv_module.__file__)
        content = source_file.read_text()
        assert "PROTOTYPE WARNING" in content
        assert "SECURITY REVIEW REQUIRED" in content
        assert "NOT" in content and "production" in content.lower()

    def test_homomorphic_engine_has_prototype_warning(self):
        """HomomorphicEngine docstring warns it is not production-ready."""
        doc = HomomorphicEngine.__doc__ or ""
        assert "placeholder" in doc.lower()
        assert "not" in doc.lower()
        assert "production" in doc.lower()

    def test_zk_prover_has_prototype_warning(self):
        """ZKProver docstring warns it is not production-ready."""
        doc = ZKProver.__doc__ or ""
        assert "placeholder" in doc.lower()
        assert "not" in doc.lower()
        assert "production" in doc.lower()

    def test_store_issues_prototype_warning_log(self, caplog):
        """store() emits a PROTOTYPE warning log message."""
        caplog.set_level(logging.WARNING)

        vault = PrivacyVault()
        # Initialize synchronously-like via run
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            loop.run_until_complete(vault.initialize())
        finally:
            loop.close()

        vault.store({"test": "data"}, PrivacyLevel.CONFIDENTIAL)

        warning_messages = [
            r.message for r in caplog.records if r.levelno == logging.WARNING
        ]
        assert any("PROTOTYPE" in msg for msg in warning_messages)
        assert any("production" in msg.lower() for msg in warning_messages)

    def test_retrieve_issues_prototype_warning_log(self, caplog):
        """retrieve() emits a PROTOTYPE warning log message."""
        caplog.set_level(logging.WARNING)

        vault = PrivacyVault()
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            loop.run_until_complete(vault.initialize())
        finally:
            loop.close()

        data_id = vault.store({"test": "data"}, PrivacyLevel.CONFIDENTIAL)
        caplog.clear()

        vault.retrieve(data_id)

        warning_messages = [
            r.message for r in caplog.records if r.levelno == logging.WARNING
        ]
        assert any("PROTOTYPE" in msg for msg in warning_messages)
        assert any("production" in msg.lower() for msg in warning_messages)

    @pytest.mark.asyncio
    async def test_vault_initialization_succeeds(self):
        """Vault can be initialized without error (smoke test)."""
        vault = PrivacyVault()
        result = await vault.initialize()
        assert result is True
        assert vault._initialized is True

    def test_encryption_uses_fernet(self):
        """Encryption internals use Fernet (AES-based), not XOR or custom crypto."""
        from cryptography.fernet import Fernet

        key = Fernet.generate_key()
        cipher = FernetCipher(key)

        plaintext = b"secret message"
        ciphertext, nonce, tag = cipher.encrypt(plaintext)

        # Fernet encrypt returns a token (not raw bytes)
        assert isinstance(ciphertext, bytes)
        assert len(ciphertext) > 0

        # Round-trip
        decrypted = cipher.decrypt(ciphertext, nonce, tag)
        assert decrypted == plaintext

    def test_homomorphic_engine_is_placeholder(self):
        """HomomorphicEngine uses SHA-256 as a placeholder, not real homomorphic encryption."""
        engine = HomomorphicEngine()
        engine.generate_keys()

        # SHA-256 digest is always 32 bytes — not actual homomorphic ciphertext
        result = engine.encrypt(42.0)
        assert isinstance(result, bytes)
        assert len(result) == 32  # SHA-256 output size

        # SHA-256 is deterministic for same input — trivially forgeable
        result2 = engine.encrypt(42.0)
        assert result == result2  # deterministic = forgeable

    def test_zk_prover_produces_deterministic_proofs(self):
        """ZKProver produces deterministic SHA-256 digests, trivially forgeable."""
        prover = ZKProver()

        proof1 = prover.prove_membership("alice", "set_hash_abc")
        proof2 = prover.prove_membership("alice", "set_hash_abc")

        # Same inputs → same output (deterministic, not cryptographically sound)
        assert proof1.proof_data == proof2.proof_data
        assert len(proof1.proof_data) == 32  # SHA-256

    def test_fernet_cipher_roundtrip(self):
        """FernetCipher encrypt/decrypt roundtrip works correctly."""
        from cryptography.fernet import Fernet

        key = Fernet.generate_key()
        cipher = FernetCipher(key)

        original = b"private data at rest"
        token, nonce, tag = cipher.encrypt(original)

        decrypted = cipher.decrypt(token, nonce, tag)
        assert decrypted == original
