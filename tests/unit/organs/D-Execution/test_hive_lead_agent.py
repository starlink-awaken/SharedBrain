"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
import pytest
from unittest.mock import patch, AsyncMock, MagicMock
from organs.D_Execution.organs.hive_lead_agent import HiveLeadAgent

@pytest.fixture
def lead_agent():
    return HiveLeadAgent()

@pytest.mark.asyncio
async def test_fulfill_vision_federated(lead_agent):
    """Verify end-to-end vision fulfillment in HiveLeadAgent."""
    vision = "Test Vision"
    mock_tasks = [{"id": "t1", "action": "Test"}]
    
    with patch.object(lead_agent, "decompose_vision", return_value=mock_tasks):
        with patch.object(lead_agent._auctioneer, "broadcast_batch_rfp", return_value=AsyncMock()) as mock_broadcast:
            with patch.object(lead_agent._auctioneer, "run_auction", return_value=AsyncMock()) as mock_auction:
                mock_auction.return_value = {"node_id": "node-1"}
                with patch.object(lead_agent._synthesizer, "synthesize", return_value=AsyncMock()) as mock_synth:
                    mock_synth.return_value = "Success"
                    
                    result = await lead_agent.fulfill_vision_federated(vision)
                    
                    assert result == "Success"
                    mock_broadcast.assert_called_once()
                    mock_auction.assert_called_once()
                    mock_synth.assert_called_once()
