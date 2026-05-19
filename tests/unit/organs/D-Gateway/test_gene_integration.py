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
# Test Gene Integration ≡ Test
# 内涵 ≝ {Test, Gene, Integration}
# 外延 ≝ {e | e ∈ D-Gateway ∧ implements(e, TestGeneIntegration)}
# 功能 ⊢ {Test_Gene, Gene_Integration, Integration_Init}
# =============================================================================

from unittest.mock import AsyncMock, patch

import pytest

from nucleus.Z_Core.L0_Genome.gene_package import GenePackage
from organs.D_Gateway.organs.gene_receiver import GeneReceiver


@pytest.mark.asyncio
async def test_gene_auto_load_integration(tmp_path):
    """Verify that auto-load correctly writes file and triggers reload."""
    receiver = GeneReceiver()
    pkg = GenePackage(
        source_code="class ReceivedGene: version = 1",
        metadata={"name": "IntegrationTest"}
    )

    # Mock PathResolver to use tmp_path
    with patch("nucleus.Z_Core.L0_Genome.path_resolver.PathResolver.get_root", return_value=str(tmp_path)):
        # Mock HotLoader
        with patch("nucleus.Z_Microkernel.infrastructure.hot_loader.HotLoader") as MockLoader:
            mock_loader = MockLoader.return_value
            mock_loader.safe_reload = AsyncMock(return_value=True)

            # Action
            success = await receiver._auto_load(pkg)

            # Assertions
            assert success is True
            # Verify file was written
            expected_file = tmp_path / "nucleus" / "Z-Spore" / "archetypes" / "cells" / "distilled_integrationtest.py"
            assert expected_file.exists()
            assert expected_file.read_text() == pkg.source_code

            # Verify HotLoader was called
            mock_loader.safe_reload.assert_called_once_with("nucleus.Z_Spore.archetypes.cells.distilled_integrationtest")
