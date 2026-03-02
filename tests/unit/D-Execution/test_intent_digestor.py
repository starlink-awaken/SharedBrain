
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Component ≡ System_Module
# 内涵 ≝ {Function, Interface, State}
# 外延 ≝ {c | c ∈ System ∧ provides(c, Functionality)}
# 功能 ⊢ {ProvideFunction, MaintainState, ExposeInterface}
# =============================================================================

import os
import sqlite3
import sys
import unittest
from pathlib import Path

# --- 🚀 B-OS 环境神经接驳 ---
BOS_ROOT = Path(os.getcwd())
sys.path.insert(0, str(BOS_ROOT / "nucleus/Z-Microkernel/organs"))
sys.path.insert(0, str(BOS_ROOT / "organs/D-Execution/organs"))

from intent_particle import MetabolicStage


class TestIntentDigestor(unittest.TestCase):
    def setUp(self):
        # 使用内存数据库进行测试以保证严谨性与隔离性
        self.test_db = "tests/unit/execution/metabolism/test_tasks.db"
        os.makedirs(os.path.dirname(self.test_db), exist_ok=True)
        if os.path.exists(self.test_db):
            os.remove(self.test_db)

        from intent_digestor import IntentDigestor
        self.digestor = IntentDigestor(db_path=self.test_db)

    def tearDown(self):
        if os.path.exists(self.test_db):
            os.remove(self.test_db)

    def test_ingest_process(self):
        """测试意图摄入物理过程"""
        intent_text = "Fix the memory leak in the cortex"
        particle = self.digestor.ingest(intent_text)

        self.assertEqual(particle.intent, intent_text)
        self.assertEqual(particle.stage, MetabolicStage.INGESTED)

        # 验证物理落盘
        conn = sqlite3.connect(self.test_db)
        row = conn.execute("SELECT intent, stage FROM metabolic_particles WHERE id = ?", (particle.id,)).fetchone()
        conn.close()
        self.assertIsNotNone(row)
        self.assertEqual(row[0], intent_text)
        self.assertEqual(row[1], "ingested")

    def test_digest_lifecycle_transition(self):
        """测试消化过程中的生命周期状态转移"""
        root = self.digestor.ingest("Sample intent")
        sub_particles = self.digestor.digest(root)

        # 验证根节点状态更新为 digesting
        conn = sqlite3.connect(self.test_db)
        row = conn.execute("SELECT stage FROM metabolic_particles WHERE id = ?", (root.id,)).fetchone()
        conn.close()
        self.assertEqual(row[0], "digesting")

        # 验证至少生成了子粒子
        self.assertTrue(len(sub_particles) > 0)
        for p in sub_particles:
            self.assertEqual(p.parent_id, root.id)

    def test_heuristic_decomposition_architecture(self):
        """测试架构重构意图的启发式拆解"""
        root = self.digestor.ingest("对系统进行架构重构")
        sub_particles = self.digestor.digest(root)

        # 架构模式应该生成 3 个粒子
        self.assertEqual(len(sub_particles), 3)
        self.assertIn("全息图谱扫描", sub_particles[0].intent)
        self.assertIn("逻辑实现", sub_particles[1].intent)
        self.assertIn("打磨与文档", sub_particles[2].intent)

        # 验证依赖
        self.assertIn(sub_particles[0].id, sub_particles[1].dependencies)
        self.assertIn(sub_particles[1].id, sub_particles[2].dependencies)

if __name__ == "__main__":
    unittest.main()
