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
# Test Swarm Memory Bridge ≡ Test
# 内涵 ≝ {Test, Swarm, Memory, Bridge}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, TestSwarmMemoryBridge)}
# 功能 ⊢ {Test_Swarm, Swarm_Memory, Memory_Init}
# =============================================================================

from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from organs.D_Memory.organs.swarm_bridge import SwarmMemoryBridge
from organs.D_Memory.organs.vector_backends.base import VectorSearchResult


@pytest.fixture
def mock_p2p():
    with patch("organs.D_Gateway.organs.p2p_discovery.get_p2p") as mock:
        mock.return_value.query_facts = AsyncMock(return_value=[])
        yield mock.return_value

@pytest.fixture
def mock_ledger():
    with patch("organs.D_Gateway.organs.reputation_ledger.ReputationLedger") as mock:
        # Node alpha is trusted (0.9), Node bad is not (0.1)
        mock.return_value.get_score.side_effect = lambda node_id: 0.9 if node_id == "node-alpha" else 0.1
        yield mock.return_value

@pytest.fixture
def bridge():
    return SwarmMemoryBridge()

@pytest.mark.asyncio
async def test_broadcast_semantic_query(bridge, mock_p2p, mock_ledger):
    """Verify that semantic query is broadcasted and filtered by reputation."""
    embedding = [0.1, 0.2, 0.3]

    # Mock remote responses from swarm
    # node-alpha: (0.9 * 0.7) + (0.9 * 0.3) = 0.63 + 0.27 = 0.9 (Pass >= 0.6)
    # node-bad:   (0.5 * 0.7) + (0.1 * 0.3) = 0.35 + 0.03 = 0.38 (Fail < 0.6)
    mock_p2p.query_facts.return_value = [
        {"node_id": "node-alpha", "fact": "Trusted wisdom", "similarity": 0.9},
        {"node_id": "node-bad", "fact": "Malicious noise", "similarity": 0.5}
    ]

    results = await bridge.broadcast_semantic_query(embedding, threshold=0.6)

    # Assertions
    assert len(results) == 1
    assert results[0]["node_id"] == "node-alpha"
    assert "Trusted wisdom" in results[0]["fact"]
    assert results[0]["relevance_score"] == pytest.approx(0.9)

@pytest.mark.asyncio
async def test_handle_incoming_request(bridge):
    """Verify handling of incoming remote query with privacy filtering."""
    mock_results = [
        VectorSearchResult(entry_id="1", content="Secret", similarity=0.9, metadata={"tags": ["private"]}),
        VectorSearchResult(entry_id="2", content="Public", similarity=0.8, metadata={"tags": ["public"]})
    ]

    with patch("organs.D_Memory.organs.vector_memory_gateway_v2.global_vector_gateway_v2") as mock_gw:
        mock_backend = MagicMock()
        mock_backend.search.return_value = mock_results
        mock_gw._get_backend.return_value = mock_backend

        # Action
        results = await bridge.handle_remote_query([0.1], limit=5)

        # Verify privacy filtering
        assert len(results) == 1
        assert results[0]["fact"] == "Public"
