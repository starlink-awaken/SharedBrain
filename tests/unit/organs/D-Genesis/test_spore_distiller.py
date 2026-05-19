from __future__ import annotations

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
# Test Spore Distiller ≡ Test
# 内涵 ≝ {Test, Spore, Distiller}
# 外延 ≝ {e | e ∈ D-Genesis ∧ implements(e, TestSporeDistiller)}
# 功能 ⊢ {Test_Spore, Spore_Distiller, Distiller_Init}
# =============================================================================

# ---
# domain: D-Genesis
# layer: test
# status: active
# Version: 1.3.0 (Async Alignment)
# ---

import os
from unittest.mock import MagicMock, patch

import pytest

from organs.D_Genesis.organs.spore_distiller import SporeDistiller


@pytest.fixture
def distiller():
    return SporeDistiller()


@pytest.mark.asyncio
async def test_harvest_patterns_mocked(distiller):
    """验证模式捕获逻辑。"""
    mock_storage = MagicMock()
    mock_storage.fetch_all.return_value = [
        {"sub": "A", "pred": "B", "obj": "C", "importance": 0.9, "access_count": 10}
    ]
    distiller._storage = mock_storage

    patterns = await distiller.harvest_patterns()
    assert len(patterns) == 1
    assert patterns[0]["sub"] == "A"


@pytest.mark.asyncio
async def test_distill_batch_success(distiller):
    """验证批量提炼逻辑。"""
    patterns = [{"sub": "A", "pred": "B", "obj": "C"}]

    mock_gateway = MagicMock()
    mock_gateway.call.return_value = {"status": "success", "content": "class Distilled: pass"}

    with patch("nucleus.Z_Microkernel.gateways.cognitive_gateway.Gateway", mock_gateway):
        result = await distiller.distill_batch(patterns, component_name="TestComp")
        assert result["status"] == "success"
        assert "Distilled" in result["content"]


def test_assess_risk_logic(distiller):
    """验证风险评估逻辑。"""
    # 低风险
    report_low = distiller._assess_risk("def add(a,b): return a+b", utility_score=0.9)
    assert report_low["risk_level"] == "low"

    # 高风险：包含危险关键字
    report_high = distiller._assess_risk("import os; os.system('rm -rf /')", utility_score=0.9)
    assert report_high["risk_level"] == "high"
    assert any("Dangerous keyword" in r for r in report_high["reasons"])


@pytest.mark.asyncio
async def test_metabolic_trigger_insufficient_eu(distiller):
    """验证能量不足时跳过。"""
    mock_ledger = MagicMock()
    mock_ledger.get_balance.return_value = 500.0  # 低于 1000.0

    with patch("organs.D_Economy.organs.energy_ledger.EnergyLedger", return_value=mock_ledger):
        result = await distiller.metabolic_trigger(eu_threshold=1000.0)
        assert result["status"] == "skipped"
        assert "Insufficient EU" in result["reason"]


@pytest.mark.asyncio
async def test_commit_to_genome(distiller, tmp_path):
    """验证基因组持久化。"""
    code = "class Generated: pass"

    with patch("organs.D_Genesis.organs.spore_distiller.PathResolver") as mock_resolver:
        mock_resolver.get_root.return_value = str(tmp_path)
        file_path = distiller._commit_to_genome(code, "MyComponent")
        assert os.path.exists(file_path)
        assert "distilled_mycomponent.py" in file_path
        with open(file_path) as f:
            content = f.read()
            assert "Generated" in content
            assert "Origin: SporeDistiller" in content
