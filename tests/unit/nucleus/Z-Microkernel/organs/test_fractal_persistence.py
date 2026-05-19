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
# Test Fractal Persistence ≡ Test
# 内涵 ≝ {Test, Fractal, Persistence}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestFractalPersistence)}
# 功能 ⊢ {Test_Fractal, Fractal_Persistence, Persistence_Init}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: test
# status: active
# ---

import tempfile
import unittest
from pathlib import Path

from nucleus.Z_Microkernel.organs.fractal_persistence import (
    FractalPersistence,
)


class TestFractalPersistenceInit(unittest.TestCase):
    """Initialization and schema creation."""

    def test_init_memory(self):
        fp = FractalPersistence()
        stats = fp.get_stats()
        self.assertEqual(stats["total_patterns"], 0)
        self.assertEqual(stats["total_instances"], 0)
        fp.close()

    def test_init_file_db(self):
        with tempfile.TemporaryDirectory() as d:
            db = Path(d) / "test.db"
            fp = FractalPersistence(db_path=db)
            self.assertTrue(db.exists())
            fp.close()


class TestPatternOperations(unittest.TestCase):
    """Pattern CRUD operations."""

    def setUp(self):
        self.fp = FractalPersistence()

    def tearDown(self):
        self.fp.close()

    def test_save_and_load_pattern(self):
        ok = self.fp.save_pattern("p1", "test", {"key": "val"}, "meso")
        self.assertTrue(ok)
        loaded = self.fp.load_pattern("p1")
        self.assertIsNotNone(loaded)
        self.assertEqual(loaded["pattern_id"], "p1")
        self.assertEqual(loaded["name"], "test")
        self.assertEqual(loaded["template"], {"key": "val"})
        self.assertEqual(loaded["scale"], "meso")

    def test_load_nonexistent(self):
        self.assertIsNone(self.fp.load_pattern("nope"))

    def test_delete_pattern(self):
        self.fp.save_pattern("p1", "test", {}, "micro")
        self.assertTrue(self.fp.delete_pattern("p1"))
        self.assertIsNone(self.fp.load_pattern("p1"))

    def test_delete_nonexistent(self):
        self.assertFalse(self.fp.delete_pattern("nope"))

    def test_list_patterns_all(self):
        self.fp.save_pattern("p1", "a", {}, "micro")
        self.fp.save_pattern("p2", "b", {}, "macro")
        patterns = self.fp.list_patterns()
        self.assertEqual(len(patterns), 2)

    def test_list_patterns_by_scale(self):
        self.fp.save_pattern("p1", "a", {}, "micro")
        self.fp.save_pattern("p2", "b", {}, "macro")
        micro = self.fp.list_patterns(scale="micro")
        self.assertEqual(len(micro), 1)
        self.assertEqual(micro[0]["pattern_id"], "p1")

    def test_save_pattern_with_parent_and_children(self):
        self.fp.save_pattern("p1", "parent", {}, "meso")
        self.fp.save_pattern("p2", "child", {}, "micro", depth=1, parent="p1", children=["p3"])
        loaded = self.fp.load_pattern("p2")
        self.assertEqual(loaded["parent_pattern"], "p1")
        self.assertEqual(loaded["children"], ["p3"])
        self.assertEqual(loaded["depth"], 1)

    def test_overwrite_pattern(self):
        self.fp.save_pattern("p1", "v1", {"a": 1}, "meso")
        self.fp.save_pattern("p1", "v2", {"b": 2}, "macro")
        loaded = self.fp.load_pattern("p1")
        self.assertEqual(loaded["name"], "v2")
        self.assertEqual(loaded["template"], {"b": 2})
        self.assertEqual(loaded["scale"], "macro")


class TestInstanceOperations(unittest.TestCase):
    """Instance CRUD operations."""

    def setUp(self):
        self.fp = FractalPersistence()

    def tearDown(self):
        self.fp.close()

    def test_save_and_load_instance(self):
        ok = self.fp.save_instance("i1", "exec", 0, "running", {"x": 1})
        self.assertTrue(ok)
        loaded = self.fp.load_instance("i1")
        self.assertIsNotNone(loaded)
        self.assertEqual(loaded["instance_id"], "i1")
        self.assertEqual(loaded["domain"], "exec")
        self.assertEqual(loaded["status"], "running")
        self.assertEqual(loaded["config"], {"x": 1})

    def test_delete_instance(self):
        self.fp.save_instance("i1", "exec", 0, "running", {})
        self.assertTrue(self.fp.delete_instance("i1"))
        self.assertIsNone(self.fp.load_instance("i1"))

    def test_list_instances_by_status(self):
        self.fp.save_instance("i1", "exec", 0, "running", {})
        self.fp.save_instance("i2", "exec", 0, "terminated", {})
        running = self.fp.list_instances(status="running")
        self.assertEqual(len(running), 1)

    def test_list_instances_by_domain(self):
        self.fp.save_instance("i1", "exec", 0, "running", {})
        self.fp.save_instance("i2", "memory", 0, "running", {})
        mem = self.fp.list_instances(domain="memory")
        self.assertEqual(len(mem), 1)
        self.assertEqual(mem[0]["instance_id"], "i2")


class TestRecoveryAndTree(unittest.TestCase):
    """Crash recovery and tree reconstruction."""

    def setUp(self):
        self.fp = FractalPersistence()

    def tearDown(self):
        self.fp.close()

    def test_get_interrupted(self):
        self.fp.save_instance("i1", "e", 0, "running", {})
        self.fp.save_instance("i2", "e", 0, "initializing", {})
        self.fp.save_instance("i3", "e", 0, "terminated", {})
        interrupted = self.fp.get_interrupted()
        ids = {i["instance_id"] for i in interrupted}
        self.assertEqual(ids, {"i1", "i2"})

    def test_rebuild_tree_single_root(self):
        self.fp.save_instance("root", "sys", 0, "running", {}, children=["c1", "c2"])
        self.fp.save_instance("c1", "exec", 1, "running", {}, parent_id="root")
        self.fp.save_instance("c2", "mem", 1, "running", {}, parent_id="root")
        tree = self.fp.rebuild_tree("root")
        self.assertEqual(tree["instance_id"], "root")
        self.assertEqual(len(tree["children"]), 2)

    def test_rebuild_tree_auto_root(self):
        self.fp.save_instance("root", "sys", 0, "running", {}, children=["c1"])
        self.fp.save_instance("c1", "exec", 1, "running", {}, parent_id="root")
        tree = self.fp.rebuild_tree()
        self.assertEqual(tree["instance_id"], "root")

    def test_rebuild_tree_nonexistent_root(self):
        tree = self.fp.rebuild_tree("nope")
        self.assertEqual(tree, {})


class TestExportImport(unittest.TestCase):
    """Export/import and stats."""

    def setUp(self):
        self.fp = FractalPersistence()

    def tearDown(self):
        self.fp.close()

    def test_export_all(self):
        self.fp.save_pattern("p1", "a", {"k": 1}, "meso")
        self.fp.save_instance("i1", "exec", 0, "running", {"c": 2})
        data = self.fp.export_all()
        self.assertEqual(len(data["patterns"]), 1)
        self.assertEqual(len(data["instances"]), 1)

    def test_import_data(self):
        data = {
            "patterns": [
                {"pattern_id": "p1", "name": "a", "template": {"k": 1}, "scale": "micro"},
                {"pattern_id": "p2", "name": "b", "template": {}, "scale": "macro"},
            ],
            "instances": [
                {
                    "instance_id": "i1",
                    "domain": "exec",
                    "depth": 0,
                    "status": "running",
                    "config": {},
                },
            ],
        }
        p, i = self.fp.import_data(data)
        self.assertEqual(p, 2)
        self.assertEqual(i, 1)
        self.assertEqual(self.fp.get_stats()["total_patterns"], 2)

    def test_round_trip(self):
        self.fp.save_pattern("p1", "x", {"a": 1}, "meso", depth=2, parent="p0", children=["p2"])
        self.fp.save_instance("i1", "exec", 1, "running", {"b": 2}, parent_id="i0", children=["i2"])
        data = self.fp.export_all()
        fp2 = FractalPersistence()
        p, i = fp2.import_data(data)
        self.assertEqual(p, 1)
        self.assertEqual(i, 1)
        loaded = fp2.load_pattern("p1")
        self.assertEqual(loaded["template"], {"a": 1})
        self.assertEqual(loaded["children"], ["p2"])
        fp2.close()

    def test_stats(self):
        self.fp.save_instance("i1", "e", 0, "running", {})
        self.fp.save_instance("i2", "e", 0, "terminated", {})
        stats = self.fp.get_stats()
        self.assertEqual(stats["total_instances"], 2)
        self.assertEqual(stats["instances_by_status"]["running"], 1)
        self.assertEqual(stats["instances_by_status"]["terminated"], 1)


if __name__ == "__main__":
    unittest.main()
