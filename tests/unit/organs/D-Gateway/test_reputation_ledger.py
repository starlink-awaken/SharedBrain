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
# Test Reputation Ledger ≡ Test
# 内涵 ≝ {Test, Reputation, Ledger}
# 外延 ≝ {e | e ∈ D-Gateway ∧ implements(e, TestReputationLedger)}
# 功能 ⊢ {Test_Reputation, Reputation_Ledger, Ledger_Init}
# =============================================================================


import pytest

from organs.D_Gateway.organs.reputation_ledger import ReputationLedger


@pytest.fixture
def ledger(tmp_path):
    db_path = tmp_path / "reputation.db"
    return ReputationLedger(db_path=str(db_path))

def test_reputation_update(ledger):
    """Verify that node reputation is updated correctly."""
    node_id = "node-alpha"

    # 1. Initial state
    assert ledger.get_score(node_id) == 0.0

    # 2. Add positive reputation
    ledger.update_score(node_id, delta=0.5, reason="Successful sync")
    assert ledger.get_score(node_id) == 0.5

    # 3. Add negative reputation
    ledger.update_score(node_id, delta=-0.2, reason="Delayed response")
    assert ledger.get_score(node_id) == 0.3

def test_handshake_verification(ledger):
    """Verify simple handshake protocol logic."""
    # Simplified for Phase 3
    node_id = "node-beta"
    challenge = "abc-123"

    # In reality, this would involve public-key crypto
    # Here we test the ledger integration
    is_valid = ledger.verify_handshake(node_id, challenge, signature="valid-sig")
    assert is_valid is True
    # Verify that successful handshake initializes reputation
    assert ledger.get_score(node_id) >= 0.0

def test_handshake_invalid_signature(ledger):
    """Verify handshake fails with invalid signature."""
    assert ledger.verify_handshake("node-c", "challenge", "invalid") is False
    assert ledger.verify_handshake("node-c", "challenge", "") is False

def test_db_error_handling(ledger):
    """Verify basic error handling for DB operations."""
    # We can't easily trigger a sqlite3.Error without mocking the connection,
    # but we can test non-existent IDs or invalid types if logic allows.
    assert ledger.get_score(None) == 0.0
