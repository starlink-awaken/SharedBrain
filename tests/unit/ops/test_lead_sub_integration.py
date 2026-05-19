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
# Test Lead Sub Integration ≡ Test
# 内涵 ≝ {Test, Lead, Sub, Integration}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestLeadSubIntegration)}
# 功能 ⊢ {Test_Lead, Lead_Sub, Sub_Init}
# =============================================================================



import json
from unittest.mock import AsyncMock, MagicMock, patch

import pytest


@pytest.mark.asyncio
async def test_lead_sub_full_flow_integration():
    """Verify end-to-end integration: Vision -> Decompose -> Parallel Execute -> Synthesize."""
    from organs.D_Execution.organs.lead_agent import LeadAgent
    from organs.D_Execution.organs.sub_agent_runner import SubAgentRunner
    from organs.D_Execution.organs.synthesis_engine import SynthesisEngine

    lead = LeadAgent()
    runner = SubAgentRunner()
    synthesis = SynthesisEngine()

    vision = "Perform audit and sync memory."

    # 1. Mock Decomposition
    decomposition = [
        {"id": "t1", "action": "AUDIT", "params": {}},
        {"id": "t2", "action": "SYNC", "params": {}}
    ]

    mock_gate = MagicMock()
    # Mock both decomposition and synthesis
    mock_gate.call.side_effect = [
        {"status": "success", "content": json.dumps(decomposition)}, # Decompose call
        {"status": "success", "content": "Flow complete: Audit and Sync done."} # Synthesize call
    ]

    # 2. Mock Execution
    mock_dispatcher = MagicMock()
    mock_dispatcher.call = AsyncMock(return_value={"status": "done"})

    with patch("organs.D_Execution.organs.lead_agent.Gateway", mock_gate), \
         patch("organs.D_Execution.organs.synthesis_engine.Gateway", mock_gate), \
         patch("organs.D_Execution.organs.sub_agent_runner.ToolDispatcher", return_value=mock_dispatcher):

        # --- THE FLOW ---
        # A. Decompose
        tasks = await lead.decompose_vision(vision)
        assert len(tasks) == 2

        routed_tasks = [{**task, "tool_id": "test-tool"} for task in tasks]

        # B. Execute Parallel
        results = await runner.run_batch(routed_tasks)
        assert len(results) == 2
        assert all(r["status"] == "success" for r in results)

        # C. Synthesize
        final_summary = await synthesis.synthesize(vision, results)
        assert "Flow complete" in final_summary
