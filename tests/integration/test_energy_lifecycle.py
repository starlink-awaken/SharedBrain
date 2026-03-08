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
# Integration_Test ≡ System_Lifecycle_Check
# 内涵 ≝ {Digestion, Redistribution, Consistency}
# 外延 ≝ {t | t ∈ Tests ∧ validates(t, EnergyLifecycle)}
# 功能 ⊢ {ValidateEndToEndEnergyFlow}
# =============================================================================

import os
import sys
import unittest
from pathlib import Path

# --- 🚀 B-OS 环境神经接驳 ---
BOS_ROOT = Path(os.getcwd())
sys.path.insert(0, str(BOS_ROOT / "nucleus/Z-Microkernel/organs"))
sys.path.insert(0, str(BOS_ROOT / "organs/D-Execution/organs"))
sys.path.insert(0, str(BOS_ROOT / "organs/D-Economy/organs"))

from energy_distributor import EnergyDistributor
from intent_digestor import IntentDigestor


class TestEnergyLifecycle(unittest.TestCase):
    def setUp(self):
        self.db_path = "/tmp/test_tasks_energy.db"
        if os.path.exists(self.db_path):
            os.remove(self.db_path)

        self.digestor = IntentDigestor(db_path=self.db_path)
        # 注入真实的分配器（但可以使用 mock ledger）
        from unittest.mock import MagicMock

        self.mock_ledger = MagicMock()
        self.mock_ledger.get_balance.return_value = 1000.0
        self.distributor = EnergyDistributor(ledger=self.mock_ledger)
        self.digestor.energy_distributor = self.distributor
        # 注入 mock 账本，让能量审计使用充足余额而非空 DB 返回的 0.0
        self.digestor.energy_ledger = self.mock_ledger

    def test_digestion_with_pooling(self):
        """测试使用 POOLING 策略进行消化"""
        root = self.digestor.ingest(
            "Test pooling strategy", context={"metabolic_strategy": "POOLING"}
        )
        root.estimated_eu = 20.0  # 强制设置一个预算

        # 执行消化 (静态模式)
        sub_particles = self.digestor.digest(root, use_llm=False)

        self.assertTrue(len(sub_particles) > 0)
        # 验证总预算是否被平分
        expected_share = 20.0 / len(sub_particles)
        for p in sub_particles:
            self.assertEqual(p.estimated_eu, expected_share)

    def test_digestion_with_fixed(self):
        """测试使用 FIXED 策略进行消化"""
        # 预先定义分配方案
        # 注意：静态分解生成的 ID 是随机的，所以 FIXED 在静态模式下较难测试特定 ID
        # 我们测试其退化模式（均分）或者修改 digestor 以支持 explicit_shares
        root = self.digestor.ingest("Test fixed strategy", context={"metabolic_strategy": "FIXED"})
        root.estimated_eu = 10.0

        sub_particles = self.digestor.digest(root, use_llm=False)
        # 由于没有提供 explicit_shares，应退化为均分
        expected_share = 10.0 / len(sub_particles)
        self.assertEqual(sub_particles[0].estimated_eu, expected_share)


if __name__ == "__main__":
    unittest.main()
