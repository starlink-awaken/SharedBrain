from __future__ import annotations

"""
---
Type: Test
Layer: L1
Domain: Z-Microkernel
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Summary: 'Unit tests for EncryptedStateMgmt.'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test State Mgmt Encrypted ≡ Test
# 内涵 ≝ {Test, State, Mgmt, Encrypted}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestStateMgmtEncrypted)}
# 功能 ⊢ {Test_State, State_Mgmt, Mgmt_Init}
# =============================================================================



import pytest

from nucleus.Z_Microkernel.organs.state_mgmt import StateType
from nucleus.Z_Microkernel.organs.state_mgmt_encrypted import (
    EncryptedStateMgmt,
    generate_encryption_key,
)


class TestGenerateEncryptionKey:
    """Test key generation."""

    def test_generates_valid_key(self):
        """Key generation should produce valid key."""
        key = generate_encryption_key()

        assert isinstance(key, str)
        assert len(key) > 0

    def test_generates_unique_keys(self):
        """Each call should generate unique key."""
        key1 = generate_encryption_key()
        key2 = generate_encryption_key()

        assert key1 != key2


class TestEncryptedStateMgmt:
    """Test encrypted state management."""

    @pytest.fixture
    def encryption_key(self):
        """Generate test encryption key."""
        return generate_encryption_key()

    @pytest.fixture
    def encrypted_mgmt(self, encryption_key):
        """Create encrypted state management instance."""
        mgmt = EncryptedStateMgmt(':memory:', encryption_key=encryption_key)
        yield mgmt
        mgmt.close()

    @pytest.mark.asyncio
    async def test_encryption_enabled(self, encrypted_mgmt):
        """Encryption should be enabled with key."""
        status = encrypted_mgmt.get_encryption_status()

        assert status['encryption_enabled'] is True
        assert status['has_cipher'] is True

    @pytest.mark.asyncio
    async def test_transition_with_metadata(self, encrypted_mgmt):
        """Transition should encrypt metadata."""
        await encrypted_mgmt.transition(
            entity_id='test-entity',
            to_state='running',
            state_type=StateType.ORGAN,
            metadata={'secret': 'value123'},
        )

        state = encrypted_mgmt.get_state('test-entity')
        assert state == 'running'

    @pytest.mark.asyncio
    async def test_metadata_roundtrip(self, encrypted_mgmt):
        """Metadata should be decrypted correctly."""
        original_metadata = {
            'api_key': 'secret123',
            'user_id': 'user@example.com',
            'nested': {'deep': 'value'},
        }

        await encrypted_mgmt.transition(
            entity_id='test-entity',
            to_state='running',
            metadata=original_metadata,
        )

        history = encrypted_mgmt.get_history('test-entity')
        retrieved_metadata = history[0].metadata

        assert retrieved_metadata == original_metadata

    @pytest.mark.asyncio
    async def test_multiple_transitions(self, encrypted_mgmt):
        """Multiple transitions should all be encrypted."""
        for i in range(5):
            await encrypted_mgmt.transition(
                entity_id='test-entity',
                to_state=f'state-{i}',
                metadata={'iteration': i, 'secret': f'value-{i}'},
            )

        history = encrypted_mgmt.get_history('test-entity')

        # Each transition records PENDING and SUCCESS (2 entries per transition)
        assert len(history) == 10

        # Check SUCCESS transitions (every other entry)
        success_transitions = [t for t in history if t.status.name == 'SUCCESS']
        assert len(success_transitions) == 5

        for i, transition in enumerate(reversed(success_transitions)):
            assert transition.metadata['iteration'] == i
            assert transition.metadata['secret'] == f'value-{i}'

    def test_password_like_key_requires_explicit_salt(self):
        with pytest.raises(
            ValueError,
            match="key_derivation_salt or BOS_STATEMGMT_SALT",
        ):
            EncryptedStateMgmt(":memory:", encryption_key="password-like-secret")

    @pytest.mark.asyncio
    async def test_password_like_key_with_explicit_salt_encrypts(self):
        mgmt = EncryptedStateMgmt(
            ":memory:",
            encryption_key="password-like-secret",
            key_derivation_salt=b"deployment-salt",
        )
        try:
            await mgmt.transition(
                entity_id="salted-entity",
                to_state="running",
                metadata={"secret": "value123"},
            )
            history = mgmt.get_history("salted-entity")
            assert history[0].metadata["secret"] == "value123"
        finally:
            mgmt.close()

    def test_fernet_like_string_with_explicit_salt_still_uses_derivation(self):
        fernet_like_key = generate_encryption_key()
        salted = EncryptedStateMgmt(
            ":memory:",
            encryption_key=fernet_like_key,
            key_derivation_salt=b"deployment-salt",
        )
        direct = EncryptedStateMgmt(":memory:", encryption_key=fernet_like_key)
        try:
            ciphertext = salted._encrypt_metadata({"secret": "value123"})
            assert direct._decrypt_metadata(ciphertext) == {"_decryption_error": True}
            assert salted._decrypt_metadata(ciphertext)["secret"] == "value123"
        finally:
            salted.close()
            direct.close()


class TestEncryptedStateMgmtFallback:
    """Test fallback to plaintext mode."""

    def test_no_key_runs_in_plaintext(self):
        """Without key, should run in plaintext mode."""
        import os

        # Ensure no env key
        env_key = os.environ.pop('BOS_STATEMGMT_ENCRYPTION_KEY', None)

        try:
            mgmt = EncryptedStateMgmt(':memory:')
            status = mgmt.get_encryption_status()

            assert status['encryption_enabled'] is False
            mgmt.close()
        finally:
            # Restore env key if existed
            if env_key:
                os.environ['BOS_STATEMGMT_ENCRYPTION_KEY'] = env_key

    @pytest.mark.asyncio
    async def test_plaintext_still_works(self):
        """Plaintext mode should still function correctly."""
        import os

        env_key = os.environ.pop('BOS_STATEMGMT_ENCRYPTION_KEY', None)

        try:
            mgmt = EncryptedStateMgmt(':memory:')

            await mgmt.transition(
                entity_id='test',
                to_state='running',
                metadata={'key': 'value'},
            )

            history = mgmt.get_history('test')
            assert history[0].metadata['key'] == 'value'
            mgmt.close()
        finally:
            if env_key:
                os.environ['BOS_STATEMGMT_ENCRYPTION_KEY'] = env_key


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
