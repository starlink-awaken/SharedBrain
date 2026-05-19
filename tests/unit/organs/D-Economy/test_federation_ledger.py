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
# Test Federation Ledger ≡ Test
# 内涵 ≝ {Test, Federation, Ledger}
# 外延 ≝ {e | e ∈ D-Economy ∧ implements(e, TestFederationLedger)}
# 功能 ⊢ {Test_Federation, Federation_Ledger, Ledger_Init}
# =============================================================================

# ---
# domain: D-Economy
# layer: test
# status: active
# ---

from organs.D_Economy.organs.federation_ledger import FederationLedger, FederationTransaction


class TestNodeRegistration:
    def test_register_and_balance(self):
        fl = FederationLedger()
        fl.register_node("node-1", initial_balance=50.0)
        assert fl.get_balance("node-1") == 50.0

    def test_unknown_node_balance(self):
        fl = FederationLedger()
        assert fl.get_balance("unknown") is None

    def test_re_register_updates(self):
        fl = FederationLedger()
        fl.register_node("node-1", initial_balance=50.0)
        fl.register_node("node-1", initial_balance=75.0)
        assert fl.get_balance("node-1") == 75.0


class TestTransfer:
    def test_successful_transfer(self):
        fl = FederationLedger()
        fl.register_node("A", 100.0)
        fl.register_node("B", 50.0)
        tx = FederationTransaction(tx_id="tx-1", from_node="A", to_node="B", amount=30.0)
        assert fl.transfer(tx) is True
        assert fl.get_balance("A") == 70.0
        assert fl.get_balance("B") == 80.0

    def test_insufficient_funds(self):
        fl = FederationLedger()
        fl.register_node("A", 10.0, credit_limit=0.0)
        fl.register_node("B", 50.0)
        tx = FederationTransaction(tx_id="tx-2", from_node="A", to_node="B", amount=20.0)
        assert fl.transfer(tx) is False
        assert fl.get_balance("A") == 10.0

    def test_credit_limit_allows_overdraft(self):
        fl = FederationLedger()
        fl.register_node("A", 10.0, credit_limit=50.0)
        fl.register_node("B", 0.0)
        tx = FederationTransaction(tx_id="tx-3", from_node="A", to_node="B", amount=40.0)
        assert fl.transfer(tx) is True
        assert fl.get_balance("A") == -30.0

    def test_unknown_sender_rejected(self):
        fl = FederationLedger()
        fl.register_node("B", 50.0)
        tx = FederationTransaction(tx_id="tx-4", from_node="X", to_node="B", amount=10.0)
        assert fl.transfer(tx) is False

    def test_unknown_receiver_rejected(self):
        fl = FederationLedger()
        fl.register_node("A", 50.0)
        tx = FederationTransaction(tx_id="tx-5", from_node="A", to_node="Y", amount=10.0)
        assert fl.transfer(tx) is False


class TestTransactionHistory:
    def test_get_transaction(self):
        fl = FederationLedger()
        fl.register_node("A", 100.0)
        fl.register_node("B", 100.0)
        fl.transfer(
            FederationTransaction(tx_id="t1", from_node="A", to_node="B", amount=5.0, reason="test")
        )
        tx = fl.get_transaction("t1")
        assert tx is not None
        assert tx["status"] == "committed"
        assert tx["reason"] == "test"

    def test_get_node_transactions(self):
        fl = FederationLedger()
        fl.register_node("A", 100.0)
        fl.register_node("B", 100.0)
        fl.register_node("C", 100.0)
        fl.transfer(FederationTransaction(tx_id="t1", from_node="A", to_node="B", amount=1.0))
        fl.transfer(FederationTransaction(tx_id="t2", from_node="C", to_node="A", amount=2.0))
        fl.transfer(FederationTransaction(tx_id="t3", from_node="B", to_node="C", amount=3.0))
        txs = fl.get_node_transactions("A")
        assert len(txs) == 2  # A involved in t1, t2


class TestNetworkStats:
    def test_stats(self):
        fl = FederationLedger()
        fl.register_node("A", 100.0)
        fl.register_node("B", 50.0)
        fl.transfer(FederationTransaction(tx_id="t1", from_node="A", to_node="B", amount=10.0))
        stats = fl.get_network_stats()
        assert stats["node_count"] == 2
        assert stats["total_balance"] == 150.0
        assert stats["committed_tx_count"] == 1


class TestFederationTransaction:
    def test_defaults(self):
        tx = FederationTransaction(tx_id="x", from_node="A", to_node="B", amount=1.0)
        assert tx.currency == "EU"
        assert tx.status == "pending"
        assert tx.timestamp > 0
