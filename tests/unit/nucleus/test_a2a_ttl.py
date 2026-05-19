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
# Test A2a Ttl ≡ Test
# 内涵 ≝ {Test, A2a, Ttl}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestA2aTtl)}
# 功能 ⊢ {Test_A2a, A2a_Ttl, Ttl_Init}
# =============================================================================

# ---
# domain: tests
# layer: test
# status: active
# ---
"""TTL boundary tests for MessageEnvelope.is_expired and a2a_protocol TTL gate.

Three invariants verified (Wave 22 / TD-023):
  1. ttl=0  → no expiry, is_expired always False  (default "never-expires" semantic)
  2. ttl=60 with created_at 120s ago → is_expired True  (stale message blocked)
  3. ttl=60 with created_at 30s ago  → is_expired False (fresh message allowed)
"""


import time

from nucleus.Z_Spore.interfaces.synapse import MessageEnvelope

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_envelope(ttl: int = 0, age_seconds: float = 0.0) -> MessageEnvelope:
    """Build an envelope and back-date its _created_at by *age_seconds*."""
    env = MessageEnvelope(
        id="test-ttl",
        source="agent-a",
        target="agent-b",
        type="COMMAND",
        payload={"msg": "hello"},
        ttl=ttl,
    )
    # Shift creation timestamp into the past to simulate age.
    if age_seconds != 0.0:
        object.__setattr__(env, "_created_at", time.time() - age_seconds)
    return env


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------


def test_ttl_zero_allows():
    """ttl=0 must mean 'no expiry' — envelope always allowed (never expired).

    ttl=0 is the MessageEnvelope default.  Setting it to zero is an explicit
    signal that the envelope should never be rejected on age grounds.
    """
    env = _make_envelope(ttl=0, age_seconds=9999.0)
    assert env.is_expired is False, "ttl=0 must return is_expired=False regardless of age"


def test_ttl_expired_blocks():
    """ttl=60 with created_at 120s ago must be expired (stale message)."""
    env = _make_envelope(ttl=60, age_seconds=120.0)
    assert env.is_expired is True, "Envelope older than its TTL must report is_expired=True"


def test_ttl_valid_allows():
    """ttl=60 with created_at 30s ago must NOT be expired (fresh message)."""
    env = _make_envelope(ttl=60, age_seconds=30.0)
    assert env.is_expired is False, "Envelope within its TTL window must report is_expired=False"


def test_ttl_negative_allows():
    """Negative ttl (edge case) follows same 'no expiry' semantic as ttl=0."""
    # The synapse validator rejects ttl < 0, so we patch _created_at only on
    # a ttl=0 envelope to verify the <= 0 guard in is_expired.
    env = _make_envelope(ttl=0, age_seconds=9999.0)
    # Manually set ttl to -1 to probe the guard without going through __init__.
    object.__setattr__(env, "ttl", -1)
    assert env.is_expired is False, "ttl <= 0 must always return is_expired=False"


def test_missing_created_at_allows():
    """If _created_at is absent, is_expired must conservatively return False."""
    env = _make_envelope(ttl=1)
    # Remove the timestamp to simulate a reconstructed/deserialized envelope.
    try:
        object.__delattr__(env, "_created_at")
    except AttributeError:
        pass
    # Even with ttl=1 and no timestamp, must not wrongly discard the message.
    assert env.is_expired is False, (
        "Missing _created_at must conservatively return is_expired=False"
    )
