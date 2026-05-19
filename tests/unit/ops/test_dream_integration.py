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
# Test Dream Integration ≡ Test
# 内涵 ≝ {Test, Dream, Integration}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestDreamIntegration)}
# 功能 ⊢ {Test_Dream, Dream_Integration, Integration_Init}
# =============================================================================

from unittest.mock import MagicMock, patch

import pytest


@pytest.mark.asyncio
async def test_full_dream_to_search_loop():
    """Verify the full cognitive loop: Clustering -> Dreaming -> Model -> Retrieval."""
    from organs.D_Memory.organs.dream_engine import DreamEngine
    from organs.D_Memory.organs.utils.search_utils import MonteCarloSampler

    engine = DreamEngine()
    sampler = MonteCarloSampler()

    # 1. Mock Data
    facts = [
        {"id": 1, "sub": "X", "pred": "did", "obj": "Y", "embedding": [0.1, 0.1]},
        {"id": 2, "sub": "X", "pred": "did", "obj": "Z", "embedding": [0.11, 0.11]}
    ]

    # 2. Dreaming
    mock_gate = MagicMock()
    mock_gate.call.return_value = {"status": "success", "content": "Rule: X is a frequent doer."}

    with patch.object(engine, "_fetch_recent_facts", return_value=facts), \
         patch("organs.D_Memory.organs.dream_engine.Gateway", mock_gate):

        clusters = engine.scan_knowledge_clusters(threshold=0.05)
        assert len(clusters) == 1

        model_text = await engine.synthesize_mental_model(clusters[0])
        assert "Rule: X" in model_text

        # 3. Search Integration (Simulated)
        # We expect search results to include MentalModels in Phase 3
        # Add 2 more neighbors to satisfy neighbor_count >= 2
        search_results = [
            {"id": "mm-1", "type": "MentalModel", "content": model_text, "score": 0.95, "pos": [0.1, 0.1]},
            {"id": "mm-2", "type": "MentalModel", "content": "Neighbor", "score": 0.9, "pos": [0.11, 0.11]},
            {"id": "mm-3", "type": "MentalModel", "content": "Neighbor", "score": 0.9, "pos": [0.12, 0.12]},
            {"id": "fact-1", "type": "Fact", "content": "Raw data", "score": 0.4, "pos": [0.5, 0.5]}
        ]

        roi = sampler.identify_roi(search_results, radius=0.1)
        assert len(roi) >= 1
        assert roi[0]["id"] == "mm-1"
