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
# Test Task Auctioneer Batch ≡ Test
# 内涵 ≝ {Test, Task, Auctioneer, Batch}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestTaskAuctioneerBatch)}
# 功能 ⊢ {Test_Task, Task_Auctioneer, Auctioneer_Init}
# =============================================================================

from unittest.mock import AsyncMock, patch

import pytest

from organs.D_Execution.organs.auctioneer import TaskAuctioneer


@pytest.fixture
def auctioneer():
    return TaskAuctioneer()

@pytest.mark.asyncio
async def test_broadcast_batch_rfp(auctioneer):
    """Verify that multiple tasks can be broadcasted in a single RFP."""
    batch_data = {
        "vision_id": "vision-123",
        "tasks": [
            {"id": "t1", "action": "Code", "eu_budget": 50.0},
            {"id": "t2", "action": "Audit", "eu_budget": 30.0},
        ]
    }

    with patch("organs.D_Gateway.organs.p2p_discovery.get_p2p") as mock_get_p2p:
        mock_p2p = mock_get_p2p.return_value
        mock_p2p.broadcast_rfp = AsyncMock(return_value={"status": "success"})

        success = await auctioneer.broadcast_batch_rfp(batch_data)
        assert success is True
        # Both tasks should be in active auctions
        assert "t1" in auctioneer._active_auctions
        assert "t2" in auctioneer._active_auctions

        mock_p2p.broadcast_rfp.assert_called_once_with(batch_data)
