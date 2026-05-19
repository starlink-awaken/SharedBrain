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
# Test Spore Distiller Phase3 ≡ Test
# 内涵 ≝ {Test, Spore, Distiller, Phase3}
# 外延 ≝ {e | e ∈ D-Genesis ∧ implements(e, TestSporeDistillerPhase3)}
# 功能 ⊢ {Test_Spore, Spore_Distiller, Distiller_Init}
# =============================================================================


import os
from unittest.mock import MagicMock, patch

import pytest

from organs.D_Genesis.organs.spore_distiller import SporeDistiller


@pytest.fixture
def distiller():
    return SporeDistiller()


@pytest.mark.asyncio
async def test_assess_risk_high_complexity(distiller):
    """Verify that complex code or low utility results in high risk (deliberation required)."""
    # Large code snippet or high-risk keywords
    complex_code = "import os\n" * 50 + "eval(x)"

    # Mock storage to return a fact that indicates risk
    risk_report = distiller._assess_risk(complex_code, utility_score=0.4)

    assert risk_report["risk_level"] == "high"
    assert risk_report["requires_deliberation"] is True


@pytest.mark.asyncio
async def test_assess_risk_low_complexity(distiller):
    """Verify that simple code with high utility results in low risk (auto-approve)."""
    simple_code = "def add(a, b): return a + b"

    risk_report = distiller._assess_risk(simple_code, utility_score=0.9)

    assert risk_report["risk_level"] == "low"
    assert risk_report["requires_deliberation"] is False


@pytest.mark.asyncio
async def test_genomic_persistence_commit(distiller, tmp_path):
    """Test safe file writing to Z-Spore archetypes directory."""
    distilled_code = "class DistilledCell: pass"
    component_name = "test_cell"

    # Mock get_root to use tmp_path
    with patch("organs.D_Genesis.organs.spore_distiller.PathResolver") as mock_resolver:
        mock_resolver.get_root.return_value = str(tmp_path)
        file_path = distiller._commit_to_genome(distilled_code, component_name)

        # In implementation, it writes to {root}/nucleus/Z-Spore/archetypes/cells
        expected_dir = tmp_path / "nucleus" / "Z-Spore" / "archetypes" / "cells"
        expected_file = expected_dir / "distilled_test_cell.py"

        assert os.path.exists(expected_file)
        assert str(expected_file) == file_path


@pytest.mark.asyncio
async def test_governance_gate_integration(distiller):
    """Test the full flow: distill -> assess risk -> (mock) deliberate/commit."""
    patterns = [{"sub": "A", "pred": "B", "obj": "C"}]

    mock_gateway = MagicMock()
    mock_gateway.call.return_value = {"status": "success", "content": "class AutoCell: pass"}

    mock_committee = MagicMock()
    mock_committee.submit_rfc.return_value = "rfc-123"

    with (
        patch("nucleus.Z_Microkernel.gateways.cognitive_gateway.Gateway", mock_gateway),
        patch(
            "organs.D_Governance.organs.committee_hall.CommitteeHall", return_value=mock_committee
        ),
        patch.object(distiller, "_commit_to_genome", return_value="/tmp/test.py"),
    ):
        # Scenario: Low risk, auto-commit
        results = await distiller.distill_with_governance(
            patterns, "LowRiskCell", utility_score=0.9
        )
        assert results["governance"] == "auto-approved"
        assert results["file_path"] == "/tmp/test.py"

        # Scenario: High risk, deliberate
        with patch.object(
            distiller,
            "_assess_risk",
            return_value={"risk_level": "high", "requires_deliberation": True},
        ):
            results = await distiller.distill_with_governance(
                patterns, "HighRiskCell", utility_score=0.3
            )
            assert results["governance"] == "deliberation_initiated"
            assert results["rfc_id"] == "rfc-123"


@pytest.mark.asyncio
async def test_governance_unavailable_blocks_high_risk_distillation(distiller, monkeypatch):
    patterns = [{"sub": "A", "pred": "B", "obj": "C"}]

    async def fake_distill_batch(*_args, **_kwargs):
        return {"status": "success", "content": "import os\nos.system('echo risky')"}

    monkeypatch.setattr(distiller, "distill_batch", fake_distill_batch)

    import importlib as stdlib_importlib

    original_import_module = stdlib_importlib.import_module

    def guarded_import(name: str, package: str | None = None):
        if name == "organs.D_Governance.organs.committee_hall":
            raise ImportError("committee missing")
        return original_import_module(name, package)

    monkeypatch.setattr(stdlib_importlib, "import_module", guarded_import)

    result = await distiller.distill_with_governance(patterns, "HighRiskCell", utility_score=0.3)

    assert result["status"] == "blocked"
    assert result["reason"] == "Governance layer unavailable for high-risk component"
