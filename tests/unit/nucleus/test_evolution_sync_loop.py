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
# Test Evolution Sync Loop ≡ Test
# 内涵 ≝ {Test, Evolution, Sync, Loop}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestEvolutionSyncLoop)}
# 功能 ⊢ {Test_Evolution, Evolution_Sync, Sync_Init}
# =============================================================================

import os
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from organs.D_Genesis.organs.spore_distiller import SporeDistiller


@pytest.mark.asyncio
async def test_full_evolution_sync_loop(tmp_path):
    """
    Full integration test:
    Fact -> Distill -> Commit -> Auto-Reload.
    """
    distiller = SporeDistiller()

    # 1. Mock Patterns
    patterns = [{"sub": "SelfHealer", "pred": "success", "obj": "DB_Fix"}]
    component_name = "EvolutionTestCell"

    # 2. Mock Gateway (LLM)
    mock_gateway = MagicMock()
    mock_gateway.call.return_value = {
        "status": "success",
        "content": "class EvolutionCell: version = 1"
    }

    # 3. Mock HotLoader
    # We want to verify that safe_reload was called with the correct module name
    mock_loader = MagicMock()
    mock_loader.safe_reload = AsyncMock(return_value=True)

    with patch("nucleus.Z_Microkernel.gateways.cognitive_gateway.Gateway", mock_gateway), \
         patch("nucleus.Z_Microkernel.infrastructure.hot_loader.HotLoader", return_value=mock_loader), \
         patch("organs.D_Genesis.organs.spore_distiller.PathResolver") as mock_resolver:
        mock_resolver.get_root.return_value = str(tmp_path)

        # Trigger distillation with governance (low risk)
        result = await distiller.distill_with_governance(patterns, component_name, utility_score=0.9)

        # Verify success
        assert result["status"] == "success"
        assert result["governance"] == "auto-approved"

        # Verify HotLoader was called
        expected_module = f"nucleus.Z_Spore.archetypes.cells.distilled_{component_name.lower()}"
        mock_loader.safe_reload.assert_called_with(expected_module)

        # Verify file exists
        expected_path = tmp_path / "nucleus" / "Z-Spore" / "archetypes" / "cells" / f"distilled_{component_name.lower()}.py"
        assert os.path.exists(expected_path)
