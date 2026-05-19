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
# Test Knowledge Sync ≡ Test
# 内涵 ≝ {Test, Knowledge, Sync}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, TestKnowledgeSync)}
# 功能 ⊢ {Test_Knowledge, Knowledge_Sync, Sync_Init}
# =============================================================================

import asyncio
import os
from unittest.mock import AsyncMock, patch

import pytest

from organs.D_Memory.organs.fact_graph import FactGraph
from organs.D_Memory.organs.knowledge_sync import KnowledgeSynchronizer


@pytest.mark.asyncio
async def test_knowledge_sync_lazy_pull(tmp_path):
    db_path = str(tmp_path / "sync_test.db")
    graph = FactGraph(db_path=db_path)

    # 1. Setup Synchronizer with the test graph
    sync = KnowledgeSynchronizer()

    # 2. Mock Discovery to return a "remote" node
    with (
        patch(
            "nucleus.Z_Microkernel.mesh.discovery.distributed_discovery.Discovery.lookup"
        ) as mock_lookup,
        patch(
            "organs.D_Memory.organs.knowledge_sync.Router.call", new_callable=AsyncMock
        ) as mock_route,
        patch("organs.D_Memory.organs.fact_graph.get_graph", return_value=graph),
    ):
        mock_lookup.return_value = [{"node_id": "remote-node", "endpoint": "http://1.2.3.4"}]
        os.environ["BOS_NODE_ID"] = "local-node"

        # 3. Mock remote diff response
        mock_route.return_value = {
            "status": "success",
            "facts": [
                {
                    "sub": "RemoteSub",
                    "pred": "RemotePred",
                    "obj": "RemoteObj",
                    "metadata": {"source": "remote"},
                }
            ],
        }

        # 4. Trigger lazy sync
        await sync.perform_lazy_sync()

        # 5. Verify local graph has the remote fact
        results = graph.query(sub="RemoteSub")
        assert len(results) == 1
        assert results[0]["obj"] == "RemoteObj"


@pytest.mark.asyncio
async def test_knowledge_sync_lifecycle():
    sync = KnowledgeSynchronizer(sync_interval=0.1)

    with patch.object(sync, "perform_lazy_sync", new_callable=AsyncMock) as mock_sync:
        await sync.start()
        assert sync.is_running is True

        # Allow loop to run a bit
        await asyncio.sleep(0.2)
        assert mock_sync.called

        await sync.stop()
        assert sync.is_running is False
