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
# Test Synthesis Engine ≡ Test
# 内涵 ≝ {Test, Synthesis, Engine}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestSynthesisEngine)}
# 功能 ⊢ {Test_Synthesis, Synthesis_Engine, Engine_Init}
# =============================================================================

from unittest.mock import MagicMock, patch

import pytest

from organs.D_Execution.organs.synthesis_engine import SynthesisEngine


@pytest.fixture
def engine():
    return SynthesisEngine()

@pytest.mark.asyncio
async def test_synthesis_merge_logic(engine):
    """Verify that sub-agent results are merged correctly."""
    original_vision = "Get system status and alert dashboard."
    sub_results = [
        {"id": "t1", "status": "success", "result": {"cpu": "10%", "mem": "20%"}},
        {"id": "t2", "status": "success", "result": "Dashboard alerted"}
    ]

    # Mock LLM for synthesis
    mock_gateway = MagicMock()
    mock_gateway.call.return_value = {
        "status": "success",
        "content": "System is healthy (CPU 10%) and dashboard was updated."
    }

    with patch("organs.D_Execution.organs.synthesis_engine.Gateway", mock_gateway):
        final_result = await engine.synthesize(original_vision, sub_results)
        assert "System is healthy" in final_result
        assert "CPU 10%" in final_result

def test_is_complete_check(engine):
    """Verify the completion check for a batch of results."""
    results = [
        {"id": "t1", "status": "success"},
        {"id": "t2", "status": "pending"}
    ]
    assert engine.is_complete(results) is False

    results[1]["status"] = "success"
    assert engine.is_complete(results) is True
