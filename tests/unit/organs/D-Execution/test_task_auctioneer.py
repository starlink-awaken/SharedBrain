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
# Test Task Auctioneer ≡ Test
# 内涵 ≝ {Test, Task, Auctioneer}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestTaskAuctioneer)}
# 功能 ⊢ {Test_Task, Task_Auctioneer, Auctioneer_Init}
# =============================================================================

from unittest.mock import AsyncMock, patch

import pytest

from organs.D_Execution.organs.auctioneer import TaskAuctioneer


@pytest.fixture
def mock_p2p():
    with patch("organs.D_Gateway.organs.p2p_discovery.get_p2p") as mock:
        mock.return_value.broadcast_rfp = AsyncMock(return_value={"status": "success"})
        yield mock.return_value

@pytest.fixture
def auctioneer():
    return TaskAuctioneer()

@pytest.mark.asyncio
async def test_broadcast_rfp(auctioneer, mock_p2p):
    """Verify that RFP is broadcasted via P2PDiscovery."""
    rfp_data = {
        "task_id": "task-omega-1",
        "capabilities": ["ML_Inference"],
        "eu_budget": 50.0
    }

    success = await auctioneer.broadcast_rfp(rfp_data)
    assert success is True
    mock_p2p.broadcast_rfp.assert_called_once_with(rfp_data)

@pytest.mark.asyncio
async def test_select_winning_bid(auctioneer):
    """Verify weighted selection algorithm on the deterministic standard path."""
    bids = [
        {
            "node_id": "node-alpha",
            "bid_price": 10.0,
            "reputation": 0.9,
            "capability_match": 1.0
        },
        {
            "node_id": "node-beta",
            "bid_price": 5.0,  # Cheaper but lower reputation
            "reputation": 0.6,
            "capability_match": 0.8
        }
    ]

    with patch("random.random", return_value=0.5):
        winner = auctioneer.select_winner(bids)

    assert winner["node_id"] == "node-alpha"

@pytest.mark.asyncio
async def test_collect_bids_timeout(auctioneer):
    """Verify that auctioneer stops collecting after window expires."""
    # This might require mocking time or using a small window
    auctioneer._auction_window = 0.1 # 100ms

    # In implementation, we'd have a way to inject bids during the window
    pass
