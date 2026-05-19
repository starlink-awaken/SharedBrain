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
# Test Dream Engine ≡ Test
# 内涵 ≝ {Test, Dream, Engine}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, TestDreamEngine)}
# 功能 ⊢ {Test_Dream, Dream_Engine, Engine_Init}
# =============================================================================

from unittest.mock import MagicMock, patch

import pytest

from organs.D_Memory.organs.dream_engine import DreamEngine


@pytest.fixture
def engine():
    return DreamEngine()

@pytest.mark.asyncio
async def test_knowledge_clustering(engine):
    """Verify that DreamEngine can identify clusters of related facts."""
    # This will be implemented in Phase 1
    # Mock some raw facts with vector embeddings
    mock_facts = [
        {"id": 1, "sub": "AgentA", "pred": "did", "obj": "ActionX", "embedding": [0.1, 0.2]},
        {"id": 2, "sub": "AgentA", "pred": "did", "obj": "ActionY", "embedding": [0.11, 0.21]},
        {"id": 3, "sub": "Other", "pred": "is", "obj": "Static", "embedding": [0.9, 0.9]}
    ]

    with patch.object(engine, "_fetch_recent_facts", return_value=mock_facts):
        clusters = engine.scan_knowledge_clusters(threshold=0.1)
        assert len(clusters) >= 1
        # Cluster should contain facts 1 and 2
        cluster_ids = [f["id"] for f in clusters[0]]
        assert 1 in cluster_ids
        assert 2 in cluster_ids
        assert 3 not in cluster_ids

@pytest.mark.asyncio
async def test_mental_model_synthesis(engine):
    """Verify that a cluster of facts is synthesized into a mental model."""
    cluster = [
        {"sub": "AgentA", "pred": "did", "obj": "ActionX"},
        {"sub": "AgentA", "pred": "did", "obj": "ActionY"}
    ]

    mock_gateway = MagicMock()
    mock_gateway.call.return_value = {
        "status": "success",
        "content": "Mental Model: AgentA follows a specific action pattern."
    }

    with patch("organs.D_Memory.organs.dream_engine.Gateway", mock_gateway):
        model = await engine.synthesize_mental_model(cluster)
        assert "AgentA" in model
        assert "pattern" in model
