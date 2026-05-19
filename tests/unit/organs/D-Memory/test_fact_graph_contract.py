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
# Test Fact Graph Contract ≡ Test
# 内涵 ≝ {Test, Fact, Graph, Contract}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, TestFactGraphContract)}
# 功能 ⊢ {Test_Fact, Fact_Graph, Graph_Init}
# =============================================================================
import os
import tempfile
import unittest
from unittest.mock import MagicMock, patch

from organs.D_Execution.organs.worker_abstraction import WorkerAbstract, WorkerType
from organs.D_Memory.organs.fact_graph import FactGraph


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

    def test_fact_graph_facade_composes_store_query_and_crdt_boundaries(self):
        """FactGraph should stay a facade over store/query/crdt ownership seams."""
        import organs.D_Memory.organs.fact_graph as fact_graph_module

        constructed: dict[str, object] = {}

        class FakeStore:
            def __init__(self, storage, vc_cache, edge_cache, loop=None):
                constructed["store_args"] = (storage, vc_cache, edge_cache, loop)
                self.add_fact = MagicMock(return_value="FACT-123")
                self.fts_search = MagicMock(return_value=[{"content": "fts"}])

        class FakeQuery:
            def __init__(self, storage, edge_cache):
                constructed["query_args"] = (storage, edge_cache)
                self.query = MagicMock(return_value=[{"content": "query"}])

        class FakeCRDT:
            def __init__(self, storage, vc_cache, edge_cache):
                constructed["crdt_args"] = (storage, vc_cache, edge_cache)
                self.generate_sync_snapshot = MagicMock(return_value={"facts": []})

        with (
            patch.object(fact_graph_module, "TripleStore", FakeStore),
            patch.object(fact_graph_module, "FactQueryEngine", FakeQuery),
            patch.object(fact_graph_module, "CRDTEngine", FakeCRDT),
        ):
            graph = fact_graph_module.FactGraph(db_path=self.db_path)

        self.assertIs(constructed["store_args"][0], graph._storage)
        self.assertIs(constructed["store_args"][1], graph._vc_cache)
        self.assertIs(constructed["store_args"][2], graph._edge_cache)
        self.assertEqual(constructed["store_args"][3], graph._loop)
        self.assertEqual(constructed["query_args"], (graph._storage, graph._edge_cache))
        self.assertEqual(
            constructed["crdt_args"],
            (graph._storage, graph._vc_cache, graph._edge_cache),
        )

        self.assertEqual(graph.add_fact("A", "relates_to", "B"), "FACT-123")
        graph._store.add_fact.assert_called_once()

        self.assertEqual(graph.query(sub="A"), [{"content": "query"}])
        graph._query.query.assert_called_once_with("A", None, None)

        self.assertEqual(graph.generate_sync_snapshot(1.5), {"facts": []})
        graph._crdt.generate_sync_snapshot.assert_called_once_with(1.5)

    def test_fact_graph_metadata_enrichment_stays_in_single_facade_helper(self):
        """FactGraph should enrich agent metadata through one facade helper."""
        graph = FactGraph(db_path=self.db_path)

        with patch.object(graph, "_current_agent_id", return_value="agent-7"):
            self.assertEqual(
                graph._with_agent_metadata({"kind": "module"}),  # noqa: SLF001
                {"kind": "module", "agent_id": "agent-7"},
            )
            self.assertEqual(
                graph._with_agent_metadata({"agent_id": "explicit"}),  # noqa: SLF001
                {"agent_id": "explicit"},
            )
            self.assertEqual(
                graph._with_agent_metadata(None),  # noqa: SLF001
                {"agent_id": "agent-7"},
            )


if __name__ == "__main__":
    unittest.main()
