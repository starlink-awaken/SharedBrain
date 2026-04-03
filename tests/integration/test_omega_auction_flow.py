"""
---
Type: Integration Test
Status: ACTIVE
Version: 1.0.0
Layer: Cross-Node
---
"""
import pytest
import asyncio
from unittest.mock import MagicMock, AsyncMock, patch
from organs.D_Execution.organs.auctioneer import TaskAuctioneer
from organs.D_Execution.organs.bidder import TaskBidder

@pytest.mark.asyncio
async def test_full_auction_flow():
    """
    Simulate:
    1. Auctioneer broadcasts RFP.
    2. Two Bidders receive RFP and submit bids.
    3. Auctioneer selects winner.
    """
    auctioneer = TaskAuctioneer(auction_window=0.5)
    
    # Mock P2P Gateway for broadcast
    with patch("organs.D_Gateway.organs.p2p_discovery.get_p2p") as mock_p2p:
        mock_p2p.return_value.broadcast_rfp = AsyncMock(return_value={"status": "success"})
        
        # 1. Start Auction
        rfp = {
            "task_id": "test-task-123",
            "capabilities": ["Code_Audit"],
            "eu_budget": 100.0
        }
        await auctioneer.broadcast_rfp(rfp)
        
        # 2. Simulate Bidders submitting bids
        # Bidder 1: High Reputation, High Match, Mid Price
        bid1 = {
            "node_id": "node-1",
            "task_id": "test-task-123",
            "bid_price": 80.0,
            "capability_match": 1.0,
            "reputation": 0.9
        }
        # Bidder 2: Low Reputation, High Match, Low Price
        bid2 = {
            "node_id": "node-2",
            "task_id": "test-task-123",
            "bid_price": 40.0,
            "capability_match": 1.0,
            "reputation": 0.4
        }
        
        auctioneer.submit_bid(rfp["task_id"], bid1)
        auctioneer.submit_bid(rfp["task_id"], bid2)
        
        # 3. Resolve Auction
        winner = await auctioneer.run_auction(rfp["task_id"])
        
        # Calculations:
        # Score = (Reputation * 0.5) + (1 / BidPrice * 0.3) + (CapabilityMatch * 0.2)
        # Node 1: (0.9 * 0.5) + (1/80 * 0.3) + (1.0 * 0.2) = 0.45 + 0.00375 + 0.2 = 0.65375
        # Node 2: (0.4 * 0.5) + (1/40 * 0.3) + (1.0 * 0.2) = 0.2 + 0.0075 + 0.2 = 0.4075
        
        assert winner is not None
        assert winner["node_id"] == "node-1"
        assert winner["bid_price"] == 80.0
