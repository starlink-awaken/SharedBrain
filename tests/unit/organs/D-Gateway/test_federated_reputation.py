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
# Test Federated Reputation ≡ Test
# 内涵 ≝ {Test, Federated, Reputation}
# 外延 ≝ {e | e ∈ D-Gateway ∧ implements(e, TestFederatedReputation)}
# 功能 ⊢ {Test_Federated, Federated_Reputation, Reputation_Init}
# =============================================================================


import pytest

from organs.D_Gateway.organs.reputation_ledger import ReputationLedger


@pytest.fixture
def ledger(tmp_path):
    db_path = tmp_path / "federated_reputation.db"
    return ReputationLedger(db_path=str(db_path))

def test_reputation_gossip_sync(ledger):
    """Verify weighted average sync from peers."""
    node_x = "node-x"

    # 1. Initial local score
    ledger.update_score(node_x, delta=0.5, reason="Local observation")
    assert ledger.get_score(node_x) == 0.5

    # 2. Sync with Peer A (who reports node-x score is 0.9)
    # Algorithm: NewScore = Local * 0.6 + Peer * 0.4
    # Expected: 0.5 * 0.6 + 0.9 * 0.4 = 0.3 + 0.36 = 0.66
    ledger.sync_with_peer("peer-a", {node_x: 0.9})
    assert pytest.approx(ledger.get_score(node_x), 0.01) == 0.66

    # 3. Sync with Peer B (reports node-x score is 0.1 - e.g. suspicious)
    # Expected: 0.66 * 0.6 + 0.1 * 0.4 = 0.396 + 0.04 = 0.436
    ledger.sync_with_peer("peer-b", {node_x: 0.1})
    assert pytest.approx(ledger.get_score(node_x), 0.01) == 0.436

def test_sync_new_node(ledger):
    """Verify that sync can initialize a previously unknown node."""
    node_new = "unknown-node"
    # Local score is 0.0
    # Peer reports 0.8
    # Expected: 0.0 * 0.6 + 0.8 * 0.4 = 0.32
    ledger.sync_with_peer("peer-c", {node_new: 0.8})
    assert pytest.approx(ledger.get_score(node_new), 0.01) == 0.32

def test_verify_handshake_logic(ledger):
    """Verify handshake behavior."""
    assert ledger.verify_handshake("node-h", "challenge", "valid-sig") is True
    assert ledger.get_score("node-h") == 0.0
    assert ledger.verify_handshake("node-h", "challenge", "invalid") is False

def test_update_score_delta(ledger):
    """Verify incremental updates."""
    ledger.update_score("node-d", 0.5, "test")
    ledger.update_score("node-d", 0.2, "test")
    assert ledger.get_score("node-d") == 0.7
