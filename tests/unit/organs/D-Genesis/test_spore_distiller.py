"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
from unittest.mock import MagicMock, patch

import pytest

from organs.D_Genesis.organs.spore_distiller import SporeDistiller


@pytest.fixture
def distiller():
    return SporeDistiller()

def test_spore_distiller_initialization(distiller):
    """Verify SporeDistiller initializes correctly."""
    assert distiller is not None
    assert hasattr(distiller, "harvest_patterns")
    assert hasattr(distiller, "distill_batch")

@pytest.mark.asyncio
async def test_harvest_patterns_utility_threshold(distiller):
    """Test that only high-utility facts are harvested."""
    mock_storage = MagicMock()
    # Mock facts: one should pass, one should be filtered by SQL params
    mock_storage.fetch_all.return_value = [
        {"sub": "A", "pred": "is", "obj": "X", "importance": 0.9, "access_count": 10},
    ]

    with patch.object(distiller, "_storage", mock_storage):
        results = await distiller.harvest_patterns(importance_threshold=0.8, access_threshold=5)

        # Verify SQL execution
        args, _ = mock_storage.fetch_all.call_args
        assert "importance >= ?" in args[0]
        assert "access_count >= ?" in args[0]
        assert args[1] == (0.8, 5)
        assert len(results) == 1
        assert results[0]["sub"] == "A"

@pytest.mark.asyncio
async def test_trace_causal_chains_logic(distiller):
    """
    Test recursive causal tracing from a success fact.
    Success Fact: (AutoHealer, healed, Error-X) -> Cause Fact: (Index-Y, fixed, Latency-Z)
    """
    mock_storage = MagicMock()
    # Mock recursive lookup:
    # 1. First call: Find success fact (AutoHealer)
    # 2. Second call: Find cause detail (Index-Y)
    # 3. Third call: Find the cause fact (Index-Y) for the recursion
    mock_storage.fetch_all.side_effect = [
        [{"sub": "AutoHealer", "pred": "healed", "obj": "Error-X", "metadata": '{"cause": "Index-Y"}'}],
        [{"sub": "Index-Y", "pred": "fixed", "obj": "Latency-Z", "metadata": '{}'}],
        [{"sub": "Index-Y", "pred": "fixed", "obj": "Latency-Z", "metadata": '{}'}]
    ]

    with patch.object(distiller, "_storage", mock_storage):
        # We expect this method to be implemented in the next step
        if not hasattr(distiller, "_trace_causal_chains"):
            pytest.fail("SporeDistiller is missing '_trace_causal_chains' method.")

        chains = await distiller._trace_causal_chains("AutoHealer", "healed", "Error-X")

        assert len(chains) == 2
        assert chains[0]["sub"] == "AutoHealer"
        assert chains[1]["sub"] == "Index-Y"
