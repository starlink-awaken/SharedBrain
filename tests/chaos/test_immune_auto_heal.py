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
# Test Immune Auto Heal ≡ Test
# 内涵 ≝ {Test, Immune, Auto, Heal}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestImmuneAutoHeal)}
# 功能 ⊢ {Test_Immune, Immune_Auto, Auto_Init}
# =============================================================================
# test_immune_auto_heal.py
import os
import shutil
import unittest
from unittest.mock import patch

from organs.D_Immunity.organs.immunity_guard import ImmunityGuard


class TestImmuneAutoHeal(unittest.TestCase):
    """测试免疫系统的自愈与惩罚回路"""

    def setUp(self):
        self.test_root = "tmp_immune_test"
        os.makedirs(self.test_root, exist_ok=True)
        os.environ["BOS_ROOT"] = os.path.abspath(self.test_root)

        self.db_path = os.path.join(self.test_root, "audit.db")
        self.frozen_db = os.path.join(self.test_root, "data/db/organs/immunity/frozen_agents.db")

        self.guard = ImmunityGuard(db_path=self.db_path)
        # 调低阈值以便测试
        self.guard._freeze_threshold = 2
        self.guard._auto_heal_threshold = 3

    def tearDown(self):
        if os.path.exists(self.test_root):
            shutil.rmtree(self.test_root)

    @patch("organs.D_Execution.organs.execution_coordinator.Coordinator.call")
    def test_violation_thresholds(self, mock_call):
        agent_id = "test-rogue-agent"
        mock_call.return_value = {"status": "success"}

        # 1. 第一次违规 (TL3)
        self.guard.log_threat(agent_id, "open", ("/secret/dna", "w"), threat_level=3)

        # 2. 第二次违规 -> 触发冻结
        print("⚡ 模拟第二次违规...")
        self.guard.log_threat(agent_id, "open", ("/secret/dna", "w"), threat_level=3)

        # 验证冻结库
        from nucleus.Z_Microkernel.infrastructure.storage.persistence_provider import (
            PersistenceProvider,
        )

        with PersistenceProvider.get_connection(self.frozen_db) as conn:
            row = conn.execute(
                "SELECT * FROM frozen_agents WHERE agent_id = ?", (agent_id,)
            ).fetchone()
            self.assertIsNotNone(row)
            self.assertIn("High violation frequency", row["reason"])
            print(f"✅ 成功验证 Agent 冻结: {row['reason']}")

        # 3. 第三次违规 -> 触发自愈 (向 Genesis 发起调用)
        print("⚡ 模拟第三次违规...")
        self.guard.log_threat(agent_id, "write", ("dna_data",), threat_level=3)

        # 验证是否调用了 Genesis 接口
        called_uris = [call.args[0] for call in mock_call.call_args_list]
        self.assertIn("bos://genesis/archetype/distill", called_uris)
        print("✅ 成功验证自愈回路触发。")


if __name__ == "__main__":
    unittest.main()
