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
# Test Lead Agent Swarm ≡ Test
# 内涵 ≝ {Test, Lead, Agent, Swarm}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestLeadAgentSwarm)}
# 功能 ⊢ {Test_Lead, Lead_Agent, Agent_Init}
# =============================================================================

from unittest.mock import AsyncMock, patch

import pytest

from organs.D_Execution.organs.lead_agent import LeadAgent


@pytest.fixture
def agent():
    return LeadAgent()

@pytest.mark.asyncio
async def test_decompose_vision_invokes_swarm_bridge(agent):
    """Verify that vision decomposition triggers swarm associative search."""
    vision = "Fix the hotloader timeout bug"

    # Mock Gateway to avoid LLM call
    with patch("nucleus.Z_Microkernel.gateways.cognitive_gateway.Gateway.call") as mock_call:
        mock_call.return_value = {"status": "success", "content": "[]"}

        # 1. Mock SwarmMemoryBridge
        with patch("organs.D_Memory.organs.swarm_bridge.SwarmMemoryBridge.broadcast_semantic_query", new_callable=AsyncMock) as mock_swarm:
            mock_swarm.return_value = [{"node_id": "node-1", "fact": "Neighbor solution", "relevance_score": 0.9}]

            # Action
            await agent.decompose_vision(vision)

            # 2. Verify Swarm Bridge was called
            mock_swarm.assert_called_once()

            # 3. Verify that the prompt sent to Gateway contains the swarm wisdom
            # (We check if the prompt argument in Gateway.call contains 'Neighbor solution')
            call_args = mock_call.call_args[0][0]
            assert "Neighbor solution" in call_args
            assert "SWARM WISDOM" in call_args

@pytest.mark.asyncio
async def test_classify_intent(agent):
    """Verify intent classification."""
    with patch("nucleus.Z_Microkernel.gateways.cognitive_gateway.Gateway.call") as mock_call:
        mock_call.return_value = {"status": "success", "content": "FILE_OPS"}
        intent = await agent.classify_intent("Create a folder")
        assert intent == "FILE_OPS"

def test_extract_json_array_variants(agent):
    """Verify robust JSON extraction from various formats."""
    # 1. Clean JSON
    assert agent._extract_json_array("[{\"id\": 1}]") == [{"id": 1}]

    # 2. Markdown block
    text_md = "Here is your plan:\n```json\n[{\"id\": 2}]\n```\nHope it helps."
    assert agent._extract_json_array(text_md) == [{"id": 2}]

    # 3. Text with brackets
    text_bracket = "The list is: [{\"id\": 3}] - enjoy!"
    assert agent._extract_json_array(text_bracket) == [{"id": 3}]

    # 4. Invalid
    assert agent._extract_json_array("Not a list") == []
