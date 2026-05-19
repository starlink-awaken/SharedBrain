"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3 Integration
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Spore Gossip Bridge ≡ Test
# 内涵 ≝ {Test, Spore, Gossip, Bridge}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestSporeGossipBridge)}
# 功能 ⊢ {Test_Spore, Spore_Gossip, Gossip_Init}
# =============================================================================

import asyncio
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from organs.D_Genesis.organs.spore_distiller import SporeDistiller


@pytest.mark.asyncio
async def test_spore_distiller_broadcast_trigger():
    """Verify that successful distillation triggers a swarm broadcast."""
    distiller = SporeDistiller()

    # 1. Mock internal methods to simulate success
    distiller.distill_batch_with_fallback = AsyncMock(return_value={
        "status": "success",
        "content": "class SharedGene: pass"
    })
    distiller._assess_risk = MagicMock(return_value={"requires_deliberation": False})
    distiller._commit_to_genome = MagicMock(return_value="/path/to/gene.py")

    # 2. Mock HotLoader to avoid side effects
    with patch("nucleus.Z_Microkernel.infrastructure.hot_loader.HotLoader", return_value=AsyncMock()):
        # 3. Mock the Gossip Transmitter
        with patch("organs.D_Gateway.organs.gene_gossip.GeneGossipTransmitter") as MockTransmitter:
            mock_transmitter = MockTransmitter.return_value
            mock_transmitter.broadcast_gene = AsyncMock(return_value=1)

            # 4. Action
            patterns = [{"sub": "A", "pred": "B", "obj": "C"}]
            await distiller.distill_with_governance(patterns, "TestGene")

            # Give background task time to run
            await asyncio.sleep(0.1)

            # 5. Assert: broadcast_gene was called
            mock_transmitter.broadcast_gene.assert_called_once()
            args, _ = mock_transmitter.broadcast_gene.call_args
            package = args[0]
            assert package.source_code == "class SharedGene: pass"
            assert package.metadata["name"] == "TestGene"
