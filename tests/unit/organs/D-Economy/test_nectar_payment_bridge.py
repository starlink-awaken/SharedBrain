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
# Test Nectar Payment Bridge ≡ Test
# 内涵 ≝ {Test, Nectar, Payment, Bridge}
# 外延 ≝ {e | e ∈ D-Economy ∧ implements(e, TestNectarPaymentBridge)}
# 功能 ⊢ {Test_Nectar, Nectar_Payment, Payment_Init}
# =============================================================================

import pytest

from organs.D_Economy.organs.energy_ledger import EnergyLedger
from organs.D_Economy.organs.nectar_payment_bridge import NectarPaymentBridge


@pytest.fixture
def ledger():
    # Use in-memory DB for tests
    ledger = EnergyLedger(db_path=":memory:")
    ledger.initialize(initial_balance=1000.0, force=True)
    return ledger

@pytest.fixture
def bridge(ledger):
    return NectarPaymentBridge(ledger=ledger)

def test_gene_transfer_payment(bridge, ledger):
    """Verify that nectar is transferred from local to peer."""
    peer_id = "node-bob"
    gene_name = "optimizer_v2"
    amount = 50.0

    # Initial balance is 1000.0 (Global)
    success = bridge.pay_for_gene(peer_id, gene_name, amount)

    assert success is True

    # 1. Verify per-agent balances
    balances = ledger.get_all_balances()
    # @Prime (initial) = 1000.0
    # @System (Purchase): Balance becomes 950.0
    # node-bob (Sale): Balance becomes 1000.0
    assert balances["@System"] == 950.0
    assert balances[peer_id] == 1000.0

    # 2. Global balance should be 1000.0
    assert ledger.get_balance() == 1000.0

def test_insufficient_funds_payment(bridge, ledger):
    """Verify that payment fails if balance is too low."""
    ledger.initialize(initial_balance=10.0, force=True)

    success = bridge.pay_for_gene("peer", "gene", 100.0)
    assert success is False
    assert ledger.get_balance() == 10.0
