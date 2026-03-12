"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Membrane Energy Loop ≡ Test
# 内涵 ≝ {Test, Membrane, Energy, Loop}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestMembraneEnergyLoop)}
# 功能 ⊢ {Test_Membrane, Membrane_Energy, Energy_Init}
# =============================================================================
import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

# --- B-OS 神经接驳 ---
BOS_ROOT = Path.cwd()
sys.path.insert(0, str(BOS_ROOT / "nucleus" / "Z-Spore" / "init"))

from base_membrane import BaseMembrane


class MockOrgan(BaseMembrane):
    def __init__(self, metadata_path):
        super().__init__(metadata_path=metadata_path)


def test_membrane_reports_energy_consumption():
    """测试 BaseMembrane 是否会通过总线报告能量消耗"""
    metadata_rel_path = "organs/D-Test/organs/test.py"
    organ = MockOrgan(metadata_rel_path)

    # 模拟总线调度器
    MagicMock()
    # 注入模拟总线 (假设 BaseMembrane 以后会使用某种方式获取总线)
    # 当前我们先通过 patch 内部可能调用的方法来验证

    with patch("base_membrane.BaseMembrane._report_to_economy") as mock_report:
        organ._constraint_check("test_op")

        # 验证是否调用了报告方法
        mock_report.assert_called_once()
        args, _ = mock_report.call_args
        assert args[0] > 0  # 消耗额度大于 0
