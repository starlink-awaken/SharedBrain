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
# Test Immunity Performance ≡ Test
# 内涵 ≝ {Test, Immunity, Performance}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestImmunityPerformance)}
# 功能 ⊢ {Test_Immunity, Immunity_Performance, Performance_Init}
# =============================================================================
# test_immunity_performance.py
import os
import time
import unittest

from organs.D_Immunity.organs.immunity_guard import ImmunityGuard


class TestImmunityPerformance(unittest.TestCase):
    """测试 ImmunityGuard 的高性能内存窗口逻辑"""

    def setUp(self):
        import tempfile

        self.tmp_db = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
        self.db_path = self.tmp_db.name
        self.tmp_db.close()

        self.guard = ImmunityGuard(db_path=self.db_path)
        # 调低自愈阈值
        self.guard._auto_heal_threshold = 10
        self.guard._freeze_threshold = 5
        self.guard._violation_window_s = 5.0  # 加大窗口以防止并发漂移

    def tearDown(self):
        if os.path.exists(self.db_path):
            os.unlink(self.db_path)

    def test_memory_window_counting(self):
        agent_id = "fast-rogue"

        # 1. 快速模拟 4 次违规
        print("⚡ 发起 4 次违规记录...")
        for _ in range(4):
            self.guard.log_threat(agent_id, "open", ("/secret", "w"), threat_level=3)

        count = self.guard._get_agent_violation_count(agent_id, 2.0)
        self.assertEqual(count, 4)
        print(f"✅ 内存窗口计数正确: {count}")

        # 2. 第 5 次违规 -> 应该触发冻结逻辑 (由于异步 DB，我们主要测内存逻辑)
        self.guard.log_threat(agent_id, "open", ("/secret", "w"), threat_level=3)

        # 3. 验证过期逻辑
        print("⏳ 等待窗口过期 (2.5s)...")
        time.sleep(2.5)

        count_after = self.guard._get_agent_violation_count(agent_id, 2.0)
        self.assertEqual(count_after, 0)
        print("✅ 内存窗口自动过期清理成功。")


if __name__ == "__main__":
    unittest.main()
