"""
---
Type: Integration Test
Status: ACTIVE
Version: 1.0.0
Layer: Cross-Node Integration
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Swarm Evolution Loop ≡ Test
# 内涵 ≝ {Test, Swarm, Evolution, Loop}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestSwarmEvolutionLoop)}
# 功能 ⊢ {Test_Swarm, Swarm_Evolution, Evolution_Init}
# =============================================================================

import asyncio
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from organs.D_Gateway.organs.gene_receiver import GeneReceiver
from organs.D_Genesis.organs.spore_distiller import SporeDistiller


@pytest.mark.asyncio
async def test_swarm_inheritance_flow(tmp_path):
    """
    Simulation:
    1. Node A (Distiller) creates a gene.
    2. Node A broadcasts it.
    3. Node B (Receiver) handles the incoming package.
    4. Node B auto-loads it because Node A is trusted.
    """
    # --- Setup Node A ---
    distiller = SporeDistiller()
    distiller.distill_batch_with_fallback = AsyncMock(return_value={
        "status": "success",
        "content": "class InheritedGene: version = 1"
    })
    distiller._assess_risk = MagicMock(return_value={"requires_deliberation": False})
    distiller._commit_to_genome = MagicMock(return_value="/tmp/node_a/gene.py")

    # --- Setup Node B ---
    receiver = GeneReceiver()
    mock_ledger_b = MagicMock()
    mock_ledger_b.get_score.return_value = 0.95 # Node A is highly trusted by Node B
    receiver._ledger = mock_ledger_b

    # --- Integration Bridge (The 'Network') ---
    # We capture the package sent by Node A and feed it to Node B
    captured_package = None

    async def mock_broadcast(package):
        nonlocal captured_package
        captured_package = package
        return 1

    # --- Execution ---
    from pathlib import Path
    with patch("organs.D_Gateway.organs.gene_gossip.GeneGossipTransmitter.broadcast_gene", side_effect=mock_broadcast), \
         patch("nucleus.Z_Microkernel.infrastructure.hot_loader.HotLoader.safe_reload", return_value=True) as mock_reload_b, \
         patch("nucleus.Z_Core.L0_Genome.path_resolver.PathResolver.get_root", return_value=Path(tmp_path)):

        # 1. Node A Evolves
        await distiller.distill_with_governance([], "EvolvedTrait")
        await asyncio.sleep(0.1) # Wait for background task

        assert captured_package is not None
        assert captured_package.metadata["name"] == "EvolvedTrait"

        # 2. Node B Inherits
        serialized_data = captured_package.serialize()
        result = await receiver.handle_incoming_package("node-a", serialized_data)

        # --- Verification ---
        assert result == "auto_loaded"
        # Verify Node B wrote the file
        expected_file_b = tmp_path / "nucleus" / "Z-Spore" / "archetypes" / "cells" / "distilled_evolvedtrait.py"
        assert expected_file_b.exists()
        assert "InheritedGene" in expected_file_b.read_text()

        # Verify Node B reloaded
        assert mock_reload_b.call_count == 2
        mock_reload_b.assert_any_call("nucleus.Z_Spore.archetypes.cells.distilled_evolvedtrait")
