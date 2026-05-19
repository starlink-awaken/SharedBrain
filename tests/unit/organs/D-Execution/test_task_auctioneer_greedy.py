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
# Test Task Auctioneer Greedy ≡ Test
# 内涵 ≝ {Test, Task, Auctioneer, Greedy}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestTaskAuctioneerGreedy)}
# 功能 ⊢ {Test_Task, Task_Auctioneer, Auctioneer_Init}
# =============================================================================

from unittest.mock import AsyncMock, patch

import pytest

from organs.D_Execution.organs.auctioneer import TaskAuctioneer


@pytest.fixture
def auctioneer():
    # Set a higher epsilon for easier testing of the random path
    return TaskAuctioneer()

def test_select_winner_standard_weighted(auctioneer):
    """Verify that the best bidder wins when not in epsilon path."""
    bids = [
        {"node_id": "node-best", "reputation": 0.9, "bid_price": 10.0, "capability_match": 1.0},
        {"node_id": "node-ok", "reputation": 0.7, "bid_price": 15.0, "capability_match": 0.8},
    ]

    # Mock random.random to return > 0.05 (standard path)
    with patch("random.random", return_value=0.5):
        winner = auctioneer.select_winner(bids)
        assert winner["node_id"] == "node-best"

def test_select_winner_epsilon_greedy(auctioneer):
    """Verify that a random bidder can win in the epsilon path."""
    bids = [
        {"node_id": "node-best", "reputation": 0.9, "bid_price": 10.0, "capability_match": 1.0},
        {"node_id": "node-random", "reputation": 0.5, "bid_price": 50.0, "capability_match": 0.1},
    ]

    # Mock random.random to return < 0.05 (epsilon path)
    with patch("random.random", return_value=0.01):
        # Mock random.choice to return the 'random' node
        with patch("random.choice", return_value=bids[1]):
            winner = auctioneer.select_winner(bids)
            assert winner["node_id"] == "node-random"

def test_epsilon_greedy_reputation_floor(auctioneer):
    """Verify that nodes below 0.4 rep are excluded from the epsilon path."""
    bids = [
        {"node_id": "node-best", "reputation": 0.9, "bid_price": 10.0, "capability_match": 1.0},
        {"node_id": "node-malicious", "reputation": 0.2, "bid_price": 1.0, "capability_match": 0.1},
    ]

    # Mock random.random to return < 0.05 (epsilon path)
    with patch("random.random", return_value=0.01):
        # Even in epsilon path, node-malicious should be ignored
        # random.choice should be called with only [node-best]
        with patch("random.choice", side_effect=lambda x: x[0]) as mock_choice:
            winner = auctioneer.select_winner(bids)
            assert winner["node_id"] == "node-best"
            # Verify random.choice was called with ONLY node-best
            call_args = mock_choice.call_args[0][0]
            assert len(call_args) == 1
            assert call_args[0]["node_id"] == "node-best"

@pytest.mark.asyncio
async def test_broadcast_rfp(auctioneer):
    """Verify RFP broadcast via P2PDiscovery."""
    rfp_data = {"task_id": "test-task", "eu_budget": 50.0}
    with patch("organs.D_Gateway.organs.p2p_discovery.get_p2p") as mock_get_p2p:
        mock_p2p = mock_get_p2p.return_value
        mock_p2p.broadcast_rfp = AsyncMock(return_value={"status": "success"})

        success = await auctioneer.broadcast_rfp(rfp_data)
        assert success is True
        assert "test-task" in auctioneer._active_auctions

@pytest.mark.asyncio
async def test_broadcast_rfp_failure(auctioneer):
    """Verify RFP broadcast failure handling."""
    rfp_data = {"task_id": "fail-task"}
    with patch("organs.D_Gateway.organs.p2p_discovery.get_p2p") as mock_get_p2p:
        mock_p2p = mock_get_p2p.return_value
        mock_p2p.broadcast_rfp = AsyncMock(return_value={"status": "error"})

        success = await auctioneer.broadcast_rfp(rfp_data)
        assert success is False
        assert "fail-task" not in auctioneer._active_auctions

def test_submit_bid(auctioneer):
    """Verify bid submission."""
    task_id = "task-1"
    auctioneer._active_auctions[task_id] = []
    bid = {"node_id": "node-1", "bid_price": 10.0}

    auctioneer.submit_bid(task_id, bid)
    assert len(auctioneer._active_auctions[task_id]) == 1
    assert auctioneer._active_auctions[task_id][0] == bid

@pytest.mark.asyncio
async def test_run_auction(auctioneer):
    """Verify full auction cycle."""
    task_id = "task-loop"
    auctioneer._auction_window = 0.1
    auctioneer._active_auctions[task_id] = [
        {"node_id": "node-1", "reputation": 0.9, "bid_price": 10.0, "capability_match": 1.0}
    ]

    winner = await auctioneer.run_auction(task_id)
    assert winner["node_id"] == "node-1"
    assert task_id not in auctioneer._active_auctions

def test_select_winner_empty_bids(auctioneer):
    """Verify that None is returned if no bids."""
    assert auctioneer.select_winner([]) is None

def test_select_winner_no_eligible_exploration(auctioneer):
    """Verify fallback to standard path if no eligible exploration nodes."""
    # Mock random.random to return < 0.05 (epsilon path)
    with patch("random.random", return_value=0.01):
        # Filtered list for exploration would be empty if we only had node-bad
        # But here node-best is eligible.
        # Let's make all of them ineligible.
        bad_bids = [{"node_id": "b1", "reputation": 0.1}]
        winner = auctioneer.select_winner(bad_bids)
        assert winner["node_id"] == "b1" # Fallback to standard weighted (which is just b1)

def test_submit_bid_inactive_task(auctioneer):
    """Verify that bids for non-existent auctions are ignored."""
    auctioneer.submit_bid("unknown-task", {"node_id": "n1"})
    assert "unknown-task" not in auctioneer._active_auctions

def test_price_ceiling_rejection(auctioneer):
    """Verify that bids exceeding max_bid_price are rejected."""
    task_id = "task-expensive"
    # Setup auction with price ceiling
    auctioneer._active_auctions[task_id] = []
    auctioneer._price_ceilings[task_id] = 50.0

    bid_expensive = {"node_id": "greedy", "bid_price": 60.0}
    bid_ok = {"node_id": "fair", "bid_price": 40.0}

    auctioneer.submit_bid(task_id, bid_expensive)
    auctioneer.submit_bid(task_id, bid_ok)

    # Should only have 1 bid
    assert len(auctioneer._active_auctions[task_id]) == 1
    assert auctioneer._active_auctions[task_id][0]["node_id"] == "fair"
