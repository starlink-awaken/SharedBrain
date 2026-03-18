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
    # This will fail because SporeDistiller doesn't exist yet
    mock_storage = MagicMock()
    # Mock some facts
    mock_storage.fetch_all.return_value = [
        {"sub": "A", "pred": "is", "obj": "X", "importance": 0.9, "access_count": 10},
        {"sub": "B", "pred": "is", "obj": "Y", "importance": 0.5, "access_count": 2},
    ]

    with patch.object(distiller, "_storage", mock_storage):
        await distiller.harvest_patterns(importance_threshold=0.8, access_threshold=10)
        
        # Verify fetch_all was called with correct SQL params
        args, _ = mock_storage.fetch_all.call_args
        assert args[1] == (0.8, 10)
