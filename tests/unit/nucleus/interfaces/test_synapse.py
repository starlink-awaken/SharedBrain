from __future__ import annotations

"""
---
Type: Tests
Status: ACTIVE
Layer: Z-Microkernel
Summary: Unit tests for nucleus/interfaces/synapse.py — MessageEnvelope is_expired, _created_at.
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Synapse ≡ Test
# 内涵 ≝ {Test, Synapse}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestSynapse)}
# 功能 ⊢ {Test_Synapse, Init_Test, Validate_Synapse}
# =============================================================================
import time

import pytest

from nucleus.Z_Spore.interfaces.synapse import MessageEnvelope

# ---------------------------------------------------------------------------
# _created_at — set on instantiation
# ---------------------------------------------------------------------------


class TestCreatedAt:
    """_created_at must be set at __post_init__ time."""

    def test_created_at_set_on_init(self):
        before = time.time()
        env = MessageEnvelope(source="a", target="b", type="COMMAND")
        after = time.time()
        created = getattr(env, "_created_at", None)
        assert created is not None, "_created_at should be set after __post_init__"
        assert before <= created <= after

    def test_created_at_is_float(self):
        env = MessageEnvelope()
        assert isinstance(env._created_at, float)

    def test_two_envelopes_have_independent_timestamps(self):
        e1 = MessageEnvelope()
        time.sleep(0.01)
        e2 = MessageEnvelope()
        assert e2._created_at >= e1._created_at


# ---------------------------------------------------------------------------
# is_expired property
# ---------------------------------------------------------------------------


class TestIsExpired:
    """is_expired returns True only when TTL has elapsed."""

    def test_ttl_none_never_expires(self):
        """TTL=0 (the default / no-expiry sentinel) should never be expired."""
        env = MessageEnvelope(ttl=0)
        assert env.is_expired is False

    def test_ttl_large_not_yet_expired(self):
        """TTL=3600 means the message won't expire for an hour."""
        env = MessageEnvelope(ttl=3600)
        assert env.is_expired is False

    def test_ttl_tiny_immediately_expired(self):
        """Create an envelope then manually back-date _created_at so TTL has elapsed."""
        env = MessageEnvelope(ttl=1)
        # Back-date by 10 seconds — definitely expired
        object.__setattr__(env, "_created_at", time.time() - 10)
        assert env.is_expired is True

    def test_ttl_zero_never_expires(self):
        """Explicit ttl=0 means 'no expiry'; is_expired stays False."""
        env = MessageEnvelope(ttl=0)
        object.__setattr__(env, "_created_at", time.time() - 9999)
        assert env.is_expired is False

    def test_ttl_negative_rejected(self):
        """Negative TTL must be rejected by __post_init__."""
        with pytest.raises(ValueError, match="ttl must be >= 0"):
            MessageEnvelope(ttl=-1)

    def test_not_yet_expired_boundary(self):
        """Just-created envelope with TTL=10 should not be expired."""
        env = MessageEnvelope(ttl=10)
        assert env.is_expired is False

    def test_missing_created_at_returns_false(self):
        """When _created_at is absent, conservatively return False (never discard)."""
        env = MessageEnvelope(ttl=1)
        # Remove the attribute to simulate a weird state
        try:
            object.__delattr__(env, "_created_at")
        except AttributeError:
            pass
        # Manually force it missing using __dict__ if accessible
        if hasattr(env, "__dict__"):
            env.__dict__.pop("_created_at", None)
        # The property should not raise, and should return False
        assert env.is_expired is False


# ---------------------------------------------------------------------------
# Additional MessageEnvelope construction checks
# ---------------------------------------------------------------------------


class TestMessageEnvelopeConstruction:
    """Basic construction and validation smoke tests."""

    def test_valid_type_accepted(self):
        env = MessageEnvelope(type="EVENT")
        assert env.type == "EVENT"

    def test_invalid_type_raises(self):
        with pytest.raises(ValueError, match="not valid"):
            MessageEnvelope(type="BOGUS_TYPE")

    def test_negative_eu_budget_raises(self):
        with pytest.raises(ValueError, match="eu_budget must be >= 0"):
            MessageEnvelope(eu_budget=-1.0)

    def test_context_hash_auto_generated(self):
        env = MessageEnvelope(source="s", target="t", type="COMMAND", payload={"k": "v"})
        assert env.context_hash != ""
        assert len(env.context_hash) == 16

    def test_explicit_context_hash_not_overwritten(self):
        env = MessageEnvelope(context_hash="myhash1234567890")
        assert env.context_hash == "myhash1234567890"
