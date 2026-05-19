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
# Test Fact Graph Comms ≡ Test
# 内涵 ≝ {Test, Fact, Graph, Comms}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, TestFactGraphComms)}
# 功能 ⊢ {Test_Fact, Fact_Graph, Graph_Init}
# =============================================================================
import os
import shutil
import unittest
from pathlib import Path

import organs.D_Memory.organs.fact_graph as fact_graph_module
from organs.D_Memory.organs.fact_graph import Graph, reset_graph


class TestFactGraphComms(unittest.TestCase):
    def setUp(self):
        self._orig_bos_root = os.environ.get("BOS_ROOT")
        self._orig_graph_db = Graph.db_path
        self.test_root = Path("tmp_graph_comms").absolute()
        if self.test_root.exists():
            shutil.rmtree(self.test_root)
        self.test_root.mkdir()
        os.environ["BOS_ROOT"] = str(self.test_root)
        # Ensure new DB for test
        Graph.db_path = str(self.test_root / "fact_graph.db")
        Graph._init_db()

    def tearDown(self):
        # Restore singleton and environment to avoid polluting other tests
        Graph.db_path = self._orig_graph_db
        reset_graph()
        if self._orig_bos_root is None:
            os.environ.pop("BOS_ROOT", None)
        else:
            os.environ["BOS_ROOT"] = self._orig_bos_root
        if self.test_root.exists():
            shutil.rmtree(self.test_root)

    def test_async_communication_contract(self):
        """验证 Worker 是否能通过图谱记录产物、经验和错误"""
        task_id = "TASK-001"
        worker_id = "W-CODER-01"

        # 1. 记录产物
        art_id = Graph.record_artifact(task_id, "main.py", "print('hello')", worker_id)
        self.assertTrue(art_id.startswith("ART-"))

        # 验证关联
        res = Graph.query(sub=task_id, pred="produces", obj=art_id)
        self.assertEqual(len(res), 1)

        # 2. 记录经验
        exp_id = Graph.record_experience(
            worker_id, task_id, "Learned to use subprocess", ["success", "optimization"]
        )
        self.assertTrue(exp_id.startswith("EXP-"))

        # 验证关联
        res_exp = Graph.query(sub=worker_id, pred="learned", obj=exp_id)
        self.assertEqual(len(res_exp), 1)

        # 3. 记录错误
        err_id = Graph.record_error(task_id, "Connection Timeout", worker_id)
        self.assertTrue(err_id.startswith("ERR-"))

        # 验证关联
        res_err = Graph.query(sub=task_id, pred="failed_with", obj=err_id)
        self.assertEqual(len(res_err), 1)

        print("✅ FactGraph async communication contract verified.")

    def test_reset_graph_clears_singleton_and_overrides_when_disconnect_raises(self):
        class _BrokenStorage:
            def disconnect(self):
                raise RuntimeError("disconnect failed")

        class _DummyGraph:
            _storage = _BrokenStorage()

        fact_graph_module._fact_graph_singleton = _DummyGraph()
        fact_graph_module._fact_graph_overrides["db_path"] = "override.db"

        reset_graph()

        self.assertIsNone(fact_graph_module._fact_graph_singleton)
        self.assertEqual(fact_graph_module._fact_graph_overrides, {})


if __name__ == "__main__":
    unittest.main()
