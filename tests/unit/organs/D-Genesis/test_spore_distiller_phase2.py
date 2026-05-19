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
# Test Spore Distiller Phase2 ≡ Test
# 内涵 ≝ {Test, Spore, Distiller, Phase2}
# 外延 ≝ {e | e ∈ D-Genesis ∧ implements(e, TestSporeDistillerPhase2)}
# 功能 ⊢ {Test_Spore, Spore_Distiller, Distiller_Init}
# =============================================================================


from unittest.mock import MagicMock, patch

import pytest

from organs.D_Genesis.organs.spore_distiller import SporeDistiller


@pytest.fixture
def distiller():
    return SporeDistiller()


@pytest.mark.asyncio
async def test_distill_batch_integration(distiller):
    """
    Test bridging SporeDistiller with ArchetypeExtractor logic.
    """
    patterns = [
        {
            "sub": "AutoHealer",
            "pred": "healed",
            "obj": "Error-X",
            "metadata": '{"cause": "Index-Y"}',
        },
        {"sub": "Index-Y", "pred": "fixed", "obj": "Latency-Z", "metadata": "{}"},
    ]

    mock_extractor = MagicMock()
    mock_extractor.distill_archetype.return_value = "class DistilledArchetype: pass"

    # Mock cognitive gateway for prompt testing
    mock_gateway = MagicMock()
    mock_gateway.call.return_value = {
        "status": "success",
        "content": "class DistilledArchetype: pass",
    }

    with (
        patch(
            "organs.D_Genesis.organs.archetype_extractor.ArchetypeExtractor",
            return_value=mock_extractor,
        ),
        patch("nucleus.Z_Microkernel.gateways.cognitive_gateway.Gateway", mock_gateway),
    ):
        results = await distiller.distill_batch(patterns, component_name="TestComponent")

        assert results["status"] == "success"
        assert "DistilledArchetype" in results["content"]
        assert results["count"] == 2


@pytest.mark.asyncio
async def test_reverse_transcription_prompt_generation(distiller):
    """Verify the LLM prompt contains the REVERSE_TRANSCRIPTION_AXIOM and facts."""
    patterns = [{"sub": "A", "pred": "B", "obj": "C", "metadata": "{}"}]

    mock_gateway = MagicMock()
    mock_gateway.call.return_value = {"status": "success", "content": "code"}

    with patch("nucleus.Z_Microkernel.gateways.cognitive_gateway.Gateway", mock_gateway):
        await distiller.distill_batch(patterns, component_name="TestPrompt")

        args, kwargs = mock_gateway.call.call_args
        prompt = args[0]
        assert "Reverse Transcription Axiom" in prompt
        assert "TestPrompt" in prompt
        assert "A B C" in prompt
