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
# Test Fact Graph ≡ Test
# 内涵 ≝ {Test, Fact, Graph}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestFactGraph)}
# 功能 ⊢ {Test_Fact, Fact_Graph, Graph_Init}
# =============================================================================
import os
import shutil
import unittest
from pathlib import Path

from organs.D_Memory.organs.fact_graph import FactGraph


class TestFactGraph(unittest.TestCase):
    def setUp(self):
        self.test_root = Path("tmp_graph_test").absolute()
        if self.test_root.exists():
            shutil.rmtree(self.test_root)
        self.test_root.mkdir()
        os.environ["BOS_ROOT"] = str(self.test_root)

        self.graph = FactGraph()

    def tearDown(self):
        if self.test_root.exists():
            shutil.rmtree(self.test_root)

    def test_fact_insertion_and_basic_query(self):
        self.graph.add_fact("Agent_A", "depends_on", "Tool_B")
        self.graph.add_fact("Tool_B", "requires", "Lib_C")

        res = self.graph.query(sub="Agent_A")
        self.assertEqual(len(res), 1)
        self.assertEqual(res[0]["obj"], "Tool_B")

    def test_recursive_query(self):
        # 构建一个深度依赖链: A -> B -> C -> D
        self.graph.add_fact("A", "calls", "B")
        self.graph.add_fact("B", "calls", "C")
        self.graph.add_fact("C", "calls", "D")

        # 1. Forward query from A
        fwd_res = self.graph.recursive_query("A", max_depth=3, direction="forward")
        self.assertEqual(len(fwd_res), 3)  # Should find B (depth 1), C (depth 2), D (depth 3)
        paths = [r["path"] for r in fwd_res]
        self.assertIn("A->B", paths)
        self.assertIn("A->B->C", paths)
        self.assertIn("A->B->C->D", paths)

        # 2. Backward query from D
        bwd_res = self.graph.recursive_query("D", max_depth=3, direction="backward")
        self.assertEqual(len(bwd_res), 3)
        paths_bwd = [r["path"] for r in bwd_res]
        self.assertIn("D<-C", paths_bwd)
        self.assertIn("D<-C<-B", paths_bwd)
        self.assertIn("D<-C<-B<-A", paths_bwd)


if __name__ == "__main__":
    unittest.main()
