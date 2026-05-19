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
# Test Metabolic Starvation ≡ Test
# 内涵 ≝ {Test, Metabolic, Starvation}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestMetabolicStarvation)}
# 功能 ⊢ {Test_Metabolic, Metabolic_Starvation, Starvation_Init}
# =============================================================================
# test_metabolic_starvation.py
import os
import unittest

from nucleus.Z_Microkernel.organs.paths import ProjectPaths
from organs.D_Economy.organs.energy_ledger import EnergyLedger, MetabolicMode


class TestMetabolicStarvation(unittest.TestCase):
    """代谢熔断测试：验证 EU 耗尽时的系统行为"""

    DB_PATH = str(ProjectPaths.get_db_path("economy", "starvation_test.db"))

    def setUp(self):
        from nucleus.Z_Microkernel.infrastructure.storage.persistence_provider import (
            PersistenceProvider,
        )

        if os.path.exists(self.DB_PATH):
            os.remove(self.DB_PATH)
        # 初始化一个余额极小的账本 (10 EU)
        self.ledger = EnergyLedger(db_path=self.DB_PATH)
        # 清空并注入小额
        with PersistenceProvider.get_connection(self.DB_PATH) as conn:
            conn.execute("DELETE FROM eu_ledger")
            conn.execute(
                "INSERT INTO eu_ledger (agent_id, operation, amount, balance_after) VALUES ('@Prime', 'INIT', 10.0, 10.0)"
            )

    def test_strict_starvation(self):
        """测试 Strict 模式下的强制熔断"""
        self.ledger.mode = MetabolicMode.STRICT

        # 尝试扣除 50 EU (超过 10 EU 余额)
        result = self.ledger.call("consume", {"amount": 50.0, "reason": "Big Task"})

        self.assertEqual(result["status"], "error")
        self.assertEqual(result["error_type"], "STARVATION")
        self.assertIn("Metabolic starvation triggered", result["message"])
        print(f"✅ Strict 模式成功拦截过量消耗: {result['message']}")

    def test_advisory_debt(self):
        """测试 Advisory 模式下的负债运行"""
        self.ledger.mode = MetabolicMode.ADVISORY

        # 尝试扣除 50 EU
        result = self.ledger.call("consume", {"amount": 50.0, "reason": "Big Task"})

        self.assertEqual(result["status"], "success")
        self.assertLess(result["balance"], 0)
        self.assertEqual(result["balance"], -40.0)
        print(f"✅ Advisory 模式允许负债: Balance={result['balance']}")


if __name__ == "__main__":
    unittest.main()
