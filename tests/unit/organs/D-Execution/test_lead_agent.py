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
# Test Lead Agent ≡ Test
# 内涵 ≝ {Test, Lead, Agent}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestLeadAgent)}
# 功能 ⊢ {Test_Lead, Lead_Agent, Agent_Init}
# =============================================================================

from unittest.mock import MagicMock, patch

import pytest

from organs.D_Execution.organs.lead_agent import LeadAgent


@pytest.fixture
def lead_agent():
    return LeadAgent()

@pytest.mark.asyncio
async def test_classify_intent_simple(lead_agent):
    """Verify that a simple intent is correctly classified."""
    vision = "Add a new fact to memory about system stability."

    # Mock LLM response
    mock_gateway = MagicMock()
    mock_gateway.call.return_value = {"status": "success", "content": "MEMORY_WRITE"}

    with patch("organs.D_Execution.organs.lead_agent.Gateway", mock_gateway):
        intent = await lead_agent.classify_intent(vision)
        assert intent == "MEMORY_WRITE"

@pytest.mark.asyncio
async def test_decompose_vision_complex(lead_agent):
    """Verify that a complex vision is decomposed into multiple sub-tasks."""
    vision = "Scan the filesystem for logs and then alert the dashboard."

    # Mock structured JSON output from LLM
    decomposition = [
        {"id": "task-1", "action": "FILE_SCAN", "params": {"path": "analysis/analysis/logs/"}},
        {"id": "task-2", "action": "DASHBOARD_ALERT", "params": {"message": "Scan complete"}, "depends_on": ["task-1"]}
    ]

    mock_gateway = MagicMock()
    import json
    mock_gateway.call.return_value = {"status": "success", "content": json.dumps(decomposition)}

    with patch("organs.D_Execution.organs.lead_agent.Gateway", mock_gateway):
        tasks = await lead_agent.decompose_vision(vision)
        assert len(tasks) == 2
        assert tasks[0]["action"] == "FILE_SCAN"
        assert tasks[1]["depends_on"] == ["task-1"]

@pytest.mark.asyncio
async def test_classify_intent_failure(lead_agent):
    """Verify handling of LLM classification failure."""
    mock_gateway = MagicMock()
    mock_gateway.call.return_value = {"status": "error"}

    with patch("organs.D_Execution.organs.lead_agent.Gateway", mock_gateway):
        intent = await lead_agent.classify_intent("Test")
        assert intent == "UNKNOWN"

@pytest.mark.asyncio
async def test_decompose_vision_invalid_json(lead_agent):
    """Verify handling of invalid JSON decomposition."""
    mock_gateway = MagicMock()
    mock_gateway.call.return_value = {"status": "success", "content": "not-json"}

    with patch("organs.D_Execution.organs.lead_agent.Gateway", mock_gateway):
        tasks = await lead_agent.decompose_vision("Test")
        assert tasks == []
