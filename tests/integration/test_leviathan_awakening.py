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
# Component ≡ System_Module
# 内涵 ≝ {Function, Interface, State}
# 外延 ≝ {c | c ∈ System ∧ provides(c, Functionality)}
# 功能 ⊢ {ProvideFunction, MaintainState, ExposeInterface}
# =============================================================================

import os
import sys
import unittest
from pathlib import Path
from unittest.mock import MagicMock

# --- 🚀 B-OS 环境神经接驳 ---
BOS_ROOT = Path(__file__).parent.parent.parent.resolve()
os.environ.setdefault("BOS_ROOT", str(BOS_ROOT))

_DEP_PATHS = [
    BOS_ROOT / "nucleus/Z-Microkernel/organs",
    BOS_ROOT / "nucleus/Z-Spore/engine",
    BOS_ROOT / "organs/D-Execution/organs",
    BOS_ROOT / "organs/D-Execution/organs/engine",
    BOS_ROOT / "organs/D-Economy/organs",
    BOS_ROOT / "organs/D-Genesis/organs",
    BOS_ROOT / "organs/D-Immunity/organs",
]
for _p in _DEP_PATHS:
    _s = str(_p)
    if _s not in sys.path:
        sys.path.append(_s)

# Guarantee the particle-based CapabilityMatcher is loaded from organs/D-Execution/organs/,
# not from engine/ which has a different match(required_capability, available_workers) signature.
# Another test in the full suite may have already cached engine/capability_matcher under this name.
import importlib.util as _ilu

_cm_path = BOS_ROOT / "organs/D-Execution/organs/capability_matcher.py"
_cm_spec = _ilu.spec_from_file_location("capability_matcher", _cm_path)
_cm_mod = _ilu.module_from_spec(_cm_spec)
sys.modules["capability_matcher"] = _cm_mod
_cm_spec.loader.exec_module(_cm_mod)  # type: ignore[union-attr]

from capability_matcher import CapabilityMatcher
from intent_digestor import Digestor
from intent_particle import MetabolicStage
from metabolic_monitor import MetabolicMonitor
from phagocyte_core import PhagocyteCore


class TestLeviathanAwakening(unittest.TestCase):
    def setUp(self):
        """注入 mock 账本，避免空 DB 返回余额 0.0 导致能量审计 FATAL。"""
        self._mock_ledger = MagicMock()
        self._mock_ledger.get_balance.return_value = 1000.0
        Digestor.energy_ledger = self._mock_ledger

    def tearDown(self):
        Digestor.energy_ledger = None

    def test_full_metabolic_cycle(self):
        """测试全生命周期：摄入 -> 消化 -> 撮合 -> 结算 -> 吞噬"""
        print("\n🧪 [Integration] 启动利维坦全循环集成测试...")

        # 1. 摄入与消化
        intent = "重构系统的能量模块"
        root = Digestor.ingest(intent)
        sub_particles = Digestor.digest(root)
        self.assertTrue(len(sub_particles) > 0)
        print(f"✅ [1/4] 意图已消化，生成 {len(sub_particles)} 个粒子")

        # 2. 能力撮合 (使用 Mock RoleManager)
        mock_rm = MagicMock()
        mock_rm.list_roles.return_value = [
            MagicMock(
                role_id="arch-1", personality=MagicMock(expertise_areas=["infra.*", "hifi.*"])
            )
        ]
        matcher = CapabilityMatcher(mock_rm)
        match = matcher.match(sub_particles[0])  # 第一个是架构扫描
        self.assertIsNotNone(match)
        self.assertEqual(match.role_id, "arch-1")
        print(f"✅ [2/4] 能力撮合成功: {sub_particles[0].id} -> {match.role_id}")

        # 3. 能量结算
        mock_ledger = MagicMock()
        monitor = MetabolicMonitor(mock_ledger)
        sub_particles[0].assigned_role = match.role_id
        sub_particles[0].stage = MetabolicStage.SYNTHESIZED
        monitor.settle(sub_particles[0])
        mock_ledger.deduct_eu.assert_called()
        mock_ledger.credit_eu.assert_called()
        print("✅ [3/4] 能量结算回路已闭环")

        # 4. 吞噬与重构 (模拟)
        phagocyte = PhagocyteCore()
        # 模拟一个 legacy 文件
        legacy_path = BOS_ROOT / "tests/integration/legacy_test_asset.py"
        with open(legacy_path, "w") as f:
            f.write("def old_style(): pass")

        # 执行合成（包含重构与审计）
        success = phagocyte.synthesize(str(legacy_path), {"name": "SynthesizedOrgan"})
        self.assertTrue(success)
        print("✅ [4/4] 吞噬重构与免疫审计已闭环")

        # 清理
        os.remove(legacy_path)


if __name__ == "__main__":
    unittest.main()
