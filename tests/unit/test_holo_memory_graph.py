import os
import shutil
import unittest
from pathlib import Path

from organs.D_Memory.organs.holo_memory import HoloMemory


class TestHoloMemoryGraph(unittest.TestCase):
    def setUp(self):
        self._orig_bos_root = os.environ.get("BOS_ROOT")
        self.test_root = Path("tmp_holo_graph_test").absolute()
        if self.test_root.exists():
            shutil.rmtree(self.test_root)
        self.test_root.mkdir()
        os.environ["BOS_ROOT"] = str(self.test_root)

        self.memory = HoloMemory()

    def tearDown(self):
        # Restore BOS_ROOT to avoid polluting subsequent tests
        if self._orig_bos_root is None:
            os.environ.pop("BOS_ROOT", None)
        else:
            os.environ["BOS_ROOT"] = self._orig_bos_root
        if self.test_root.exists():
            shutil.rmtree(self.test_root)

    def test_extract_and_query(self):
        json_facts = '[{"sub": "B-OS", "pred": "has_organ", "obj": "D-Memory"}, {"sub": "D-Memory", "pred": "has_component", "obj": "FactGraph"}]'

        added = self.memory.extract_and_store_facts(json_facts, "bos://test/doc1")
        self.assertEqual(added, 2)

        res = self.memory.query_graph("B-OS", max_depth=2)
        paths = [r["path"] for r in res]
        self.assertIn("B-OS->D-Memory", paths)
        self.assertIn("B-OS->D-Memory->FactGraph", paths)


if __name__ == "__main__":
    unittest.main()
