"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: '@Builder'
Layer: L4
Summary: "Unit tests for GraphQueryEngine"
Tags:
- test
- nks
- query-engine
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""

from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Query Engine ≡ Test
# 内涵 ≝ {Test, Query, Engine}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, TestQueryEngine)}
# 功能 ⊢ {Test_Query, Query_Engine, Engine_Init}
# =============================================================================


import os
import sys
import tempfile
import unittest
from pathlib import Path

# Setup path
ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "organs" / "D-Memory" / "organs" / "nks"))

from graph_store import Entity, GraphStore, Relation
from query_engine import GraphQueryEngine


class TestGraphQueryEngine(unittest.TestCase):
    """Test suite for GraphQueryEngine."""

    def setUp(self):
        """Set up test database."""
        self.temp_dir = tempfile.mkdtemp()
        self.db_path = os.path.join(self.temp_dir, "test_graph.db")
        self.store = GraphStore(self.db_path)
        self.engine = GraphQueryEngine(self.store)

        # Create test graph: A -> B -> C -> D
        #                     |         ^
        #                     v         |
        #                     E ---------

        self.entities = {
            "func_a": Entity(
                entity_id="func_a",
                name="function_a",
                properties={"type": "function", "file": "test.py"},
                source_files=["test.py"],
            ),
            "func_b": Entity(
                entity_id="func_b",
                name="function_b",
                properties={"type": "function", "file": "test.py"},
                source_files=["test.py"],
            ),
            "func_c": Entity(
                entity_id="func_c",
                name="function_c",
                properties={"type": "function", "file": "test.py"},
                source_files=["test.py"],
            ),
            "func_d": Entity(
                entity_id="func_d",
                name="function_d",
                properties={"type": "function", "file": "test.py"},
                source_files=["test.py"],
            ),
            "func_e": Entity(
                entity_id="func_e",
                name="function_e",
                properties={"type": "function", "file": "test.py"},
                source_files=["test.py"],
            ),
            "orphan_func": Entity(
                entity_id="orphan_func",
                name="orphan_function",
                properties={"type": "function", "file": "orphan.py"},
                source_files=["orphan.py"],
            ),
        }

        # Add all entities
        for entity in self.entities.values():
            self.store.add_entity(entity)

        # Create relations
        self.relations = [
            Relation(
                relation_id="rel_ab",
                source_id="func_a",
                target_id="func_b",
                relation_type="calls",
                confidence=1.0,
            ),
            Relation(
                relation_id="rel_bc",
                source_id="func_b",
                target_id="func_c",
                relation_type="calls",
                confidence=1.0,
            ),
            Relation(
                relation_id="rel_cd",
                source_id="func_c",
                target_id="func_d",
                relation_type="calls",
                confidence=1.0,
            ),
            Relation(
                relation_id="rel_ae",
                source_id="func_a",
                target_id="func_e",
                relation_type="calls",
                confidence=0.9,
            ),
            Relation(
                relation_id="rel_ec",
                source_id="func_e",
                target_id="func_c",
                relation_type="calls",
                confidence=0.8,
            ),
        ]

        for rel in self.relations:
            self.store.add_relation(rel)

    def tearDown(self):
        """Clean up test database."""
        import shutil

        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_initialization(self):
        """Test GraphQueryEngine initialization."""
        self.assertIsNotNone(self.engine)
        self.assertTrue(self.engine.ping())

    def test_find_paths_basic(self):
        """Test basic path finding."""
        paths = self.engine.find_paths("func_a", "func_d", max_depth=5)

        self.assertGreater(len(paths), 0)

        # Should find: A -> B -> C -> D
        shortest = paths[0]
        self.assertEqual(shortest.path_length, 3)
        self.assertEqual(
            shortest.to_names(), ["function_a", "function_b", "function_c", "function_d"]
        )

    def test_find_paths_multiple(self):
        """Test finding multiple paths."""
        paths = self.engine.find_paths("func_a", "func_c", max_depth=5)

        # Should find two paths: A->B->C and A->E->C
        self.assertGreaterEqual(len(paths), 2)

        path_names = [p.to_names() for p in paths]
        self.assertIn(["function_a", "function_b", "function_c"], path_names)
        self.assertIn(["function_a", "function_e", "function_c"], path_names)

    def test_find_shortest_path(self):
        """Test shortest path finding."""
        path = self.engine.find_shortest_path("func_a", "func_d")

        self.assertIsNotNone(path)
        self.assertEqual(path.path_length, 3)

    def test_find_paths_invalid_entity(self):
        """Test path finding with invalid entities."""
        with self.assertRaises(ValueError):
            self.engine.find_paths("nonexistent", "func_b")

        with self.assertRaises(ValueError):
            self.engine.find_paths("func_a", "nonexistent")

    def test_get_call_graph(self):
        """Test call graph generation."""
        graph = self.engine.get_call_graph("func_a", depth=2, direction="both")

        self.assertIn("func_a", graph)
        self.assertIn("func_b", graph)
        self.assertIn("func_e", graph)

        node_a = graph["func_a"]
        self.assertIn("func_b", node_a.callees)
        self.assertIn("func_e", node_a.callees)

    def test_get_call_graph_outgoing(self):
        """Test call graph with outgoing direction."""
        graph = self.engine.get_call_graph("func_a", depth=2, direction="outgoing")

        self.assertIn("func_a", graph)
        self.assertIn("func_b", graph)
        self.assertIn("func_e", graph)

        # A should not have callers (it's an entry point)
        node_a = graph["func_a"]
        self.assertEqual(len(node_a.callers), 0)

    def test_find_orphans(self):
        """Test finding orphan entities."""
        orphans = self.engine.find_orphans()

        self.assertEqual(len(orphans), 1)
        self.assertEqual(orphans[0].entity_id, "orphan_func")

    def test_find_orphans_by_type(self):
        """Test finding orphans with type filter."""
        orphans = self.engine.find_orphans(entity_types=["class"])

        # No class entities in test data
        self.assertEqual(len(orphans), 0)

    def test_find_leaf_functions(self):
        """Test finding leaf functions."""
        leaves = self.engine.find_leaf_functions()

        # D is a leaf (calls nothing)
        leaf_ids = {e.entity_id for e in leaves}
        self.assertIn("func_d", leaf_ids)

    def test_find_entry_points(self):
        """Test finding entry points."""
        entries = self.engine.find_entry_points()

        # A is an entry point (nothing calls it)
        entry_ids = {e.entity_id for e in entries}
        self.assertIn("func_a", entry_ids)

    def test_get_centrality_scores(self):
        """Test centrality analysis."""
        scores = self.engine.get_centrality_scores(top_n=10)

        self.assertGreater(len(scores), 0)

        # C should be highly connected (B->C, E->C, C->D)
        c_score = next((s for s in scores if s.entity_id == "func_c"), None)
        self.assertIsNotNone(c_score)
        self.assertGreaterEqual(c_score.total_degree, 2)

    def test_get_most_connected(self):
        """Test getting most connected entities."""
        top = self.engine.get_most_connected(top_n=3)

        self.assertLessEqual(len(top), 3)
        # Results should be sorted by degree
        if len(top) >= 2:
            self.assertGreaterEqual(top[0].total_degree, top[1].total_degree)

    def test_find_cycles(self):
        """Test cycle detection."""
        # Our graph has no cycles, so create one
        cycle_rel = Relation(
            relation_id="rel_da",
            source_id="func_d",
            target_id="func_a",
            relation_type="calls",
            confidence=1.0,
        )
        self.store.add_relation(cycle_rel)

        cycles = self.engine.find_cycles("func_a", max_depth=5)

        self.assertGreater(len(cycles), 0)

    def test_get_neighbors(self):
        """Test getting neighbors."""
        neighbors = self.engine.get_neighbors("func_a", direction="outgoing")

        self.assertEqual(len(neighbors), 2)  # B and E

        neighbor_ids = {e.entity_id for e, _ in neighbors}
        self.assertIn("func_b", neighbor_ids)
        self.assertIn("func_e", neighbor_ids)

    def test_get_common_neighbors(self):
        """Test finding common neighbors."""
        # B and E both connect to C
        common = self.engine.get_common_neighbors("func_b", "func_e")

        common_ids = {e.entity_id for e in common}
        self.assertIn("func_c", common_ids)

    def test_export_subgraph(self):
        """Test subgraph export."""
        subgraph = self.engine.export_subgraph("func_a", depth=2)

        self.assertIn("nodes", subgraph)
        self.assertIn("edges", subgraph)

        self.assertGreaterEqual(len(subgraph["nodes"]), 4)  # A, B, C, E
        self.assertGreaterEqual(len(subgraph["edges"]), 3)

    def test_get_stats(self):
        """Test getting engine statistics."""
        stats = self.engine.get_stats()

        self.assertIn("canonical_entities", stats)
        self.assertIn("canonical_relations", stats)
        self.assertIn("orphan_count", stats)
        self.assertIn("top_connected", stats)

        self.assertEqual(stats["orphan_count"], 1)

    def test_path_result_helpers(self):
        """Test PathResult helper methods."""
        paths = self.engine.find_paths("func_a", "func_d")
        self.assertGreater(len(paths), 0)

        path = paths[0]
        entity_ids = path.to_entity_ids()
        names = path.to_names()

        self.assertEqual(len(entity_ids), len(names))
        self.assertEqual(entity_ids[0], "func_a")
        self.assertEqual(names[0], "function_a")


if __name__ == "__main__":
    unittest.main()
