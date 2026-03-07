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
# Test Fact Graph Contract ≡ Test
# 内涵 ≝ {Test, Fact, Graph, Contract}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, TestFactGraphContract)}
# 功能 ⊢ {Test_Fact, Fact_Graph, Graph_Init}
# =============================================================================

import os
import sys
import tempfile
import unittest
from pathlib import Path

# --- 🚀 B-OS 环境神经接驳 ---
BOS_ROOT = Path(os.getcwd())
sys.path.insert(0, str(BOS_ROOT))
sys.path.insert(0, str(BOS_ROOT / "nucleus/Z-Microkernel/organs"))
sys.path.insert(0, str(BOS_ROOT / "organs/D-Memory/organs"))
sys.path.insert(0, str(BOS_ROOT / "organs/D-Execution/organs"))

from fact_graph import FactGraph
from worker_abstraction import WorkerAbstract, WorkerType


class TestFactGraphContract(unittest.TestCase):
    def setUp(self):
        self.test_dir = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.test_dir.name, "fact_graph.db")
        self.graph = FactGraph(db_path=self.db_path)

        # Concrete implementation of WorkerAbstract for testing
        class TestWorker(WorkerAbstract):
            def initialize(self):
                return True

            def shutdown(self):
                return True

            def health_check(self):
                return True

            def get_metrics(self):
                return None

            def can_accept_role(self, rp):
                return True

            def _get_fact_graph(self):
                return self.graph  # Override to use test graph

        self.worker = TestWorker("W-TEST-001", WorkerType.LOCAL)
        self.worker.graph = self.graph

    def tearDown(self):
        self.test_dir.cleanup()

    def test_artifact_commitment(self):
        """测试 Worker 强制将产物写入图谱"""
        task_id = "TASK-001"
        artifact_name = "Codebase_Report"
        artifact_content = "Summary: All systems green."

        art_id = self.worker.commit_artifact(task_id, artifact_name, artifact_content)
        self.assertTrue(art_id.startswith("ART-"))

        # 验证图谱中是否存在该事实
        facts = self.graph.query(sub=task_id, pred="produces", obj=art_id)
        self.assertEqual(len(facts), 1)
        self.assertIn("Codebase_Report", facts[0]["metadata"])

        # 验证产物详情
        content_facts = self.graph.query(sub=art_id, pred="is")
        self.assertEqual(len(content_facts), 1)
        self.assertEqual(content_facts[0]["obj"], artifact_content)

    def test_experience_commitment(self):
        """测试 Worker 强制将经验写入图谱"""
        task_id = "TASK-002"
        exp_text = "Learned that rsync is faster than cp for large directories."

        exp_id = self.worker.commit_experience(task_id, exp_text, tags=["optimization", "fs"])
        self.assertTrue(exp_id.startswith("EXP-"))

        # 验证学习关联
        facts = self.graph.query(sub=self.worker.worker_id, pred="learned", obj=exp_id)
        self.assertEqual(len(facts), 1)
        self.assertIn("optimization", facts[0]["metadata"])

        # 验证内容
        desc_facts = self.graph.query(sub=exp_id, pred="description")
        self.assertEqual(len(desc_facts), 1)
        self.assertEqual(desc_facts[0]["obj"], exp_text)


if __name__ == "__main__":
    unittest.main()
