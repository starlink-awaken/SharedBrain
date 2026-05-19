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
# Test Task Bidder ≡ Test
# 内涵 ≝ {Test, Task, Bidder}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestTaskBidder)}
# 功能 ⊢ {Test_Task, Task_Bidder, Bidder_Init}
# =============================================================================

from unittest.mock import patch

import pytest

from organs.D_Execution.organs.bidder import TaskBidder


@pytest.fixture
def mock_economy():
    with patch("organs.D_Economy.organs.energy_ledger.get_ledger") as mock:
        mock.return_value.get_balance.return_value = 100.0
        yield mock.return_value

@pytest.fixture
def bidder():
    return TaskBidder(node_id="node-test")

def test_evaluate_rfp_match(bidder):
    """Verify RFP evaluation for capability match."""
    rfp = {
        "task_id": "task-1",
        "capabilities": ["ML_Inference"],
        "eu_budget": 50.0
    }

    # Node has ML_Inference
    bidder.add_capability("ML_Inference")

    match = bidder.evaluate_capability_match(rfp)
    assert match == 1.0

    # RFP requires something node doesn't have
    rfp_hard = {"task_id": "t2", "capabilities": ["Quantum_Compute"]}
    assert bidder.evaluate_capability_match(rfp_hard) == 0.0

def test_calculate_bid_price(bidder, mock_economy):
    """Verify bid price calculation based on EU and load."""
    rfp = {"eu_budget": 50.0}

    # Low load, high EU -> Lower price (more competitive)
    price = bidder.calculate_bid_price(rfp, load=0.1)
    assert price < 50.0

    # High load -> Higher price
    high_price = bidder.calculate_bid_price(rfp, load=0.9)
    assert high_price > price

def test_create_batch_bid(bidder, mock_economy):
    """Verify batch bid creation."""
    batch_rfp = {
        "tasks": [
            {"task_id": "t1", "action": "Code", "eu_budget": 50.0},
            {"task_id": "t2", "action": "Audit", "eu_budget": 30.0},
        ]
    }
    bidder.add_capability("Code")
    bidder.add_capability("Audit")

    bids = bidder.create_batch_bid(batch_rfp)
    assert len(bids) == 2
    assert bids[0]["task_id"] == "t1"
    assert bids[1]["task_id"] == "t2"

def test_dynamic_pricing_loss_loop(bidder, mock_economy):
    """Verify price reduction after consecutive losses."""
    rfp = {"eu_budget": 100.0}

    # Initial price
    initial_price = bidder.calculate_bid_price(rfp)

    # 1st loss
    bidder.record_loss()
    assert bidder.calculate_bid_price(rfp) == initial_price

    # 2nd loss
    bidder.record_loss()
    assert bidder.calculate_bid_price(rfp) == initial_price

    # 3rd loss -> Price should drop by 5%
    bidder.record_loss()
    new_price = bidder.calculate_bid_price(rfp)
    assert new_price < initial_price
    assert pytest.approx(new_price, 0.01) == initial_price * 0.95

    # Win should reset price
    bidder.record_win()
    assert bidder.calculate_bid_price(rfp) == initial_price
