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
# Component ≡ System_Module
# 内涵 ≝ {Function, Interface, State}
# 外延 ≝ {c | c ∈ System ∧ provides(c, Functionality)}
# 功能 ⊢ {ProvideFunction, MaintainState, ExposeInterface}
# =============================================================================
import os
import shutil
import tempfile
import unittest

from organs.D_Memory.organs.role_memory_manager import RoleMemoryManager


class TestRoleMemoryManager(unittest.TestCase):
    def setUp(self):
        self.test_dir = tempfile.mkdtemp()
        self.db_path = os.path.join(self.test_dir, "test_role_mem.db")
        self.manager = RoleMemoryManager(self.db_path)

        self.role_id = "role-test-1"

    def tearDown(self):
        shutil.rmtree(self.test_dir)

    def test_add_and_retrieve_working_memory(self):
        content = {"thought": "Processing request", "step": 1}
        self.manager.add_working_memory(self.role_id, content)

        # Verify
        context = self.manager.load_context(self.role_id)
        self.assertEqual(len(context.working_memory), 1)
        self.assertEqual(context.working_memory[0].content["thought"], "Processing request")

    def test_add_episodic_memory(self):
        content = {"event": "User login", "details": "Success"}
        self.manager.add_episodic_memory(self.role_id, content)

        context = self.manager.load_context(self.role_id)
        self.assertEqual(len(context.recent_episodic), 1)

    def test_clear_working_memory(self):
        self.manager.add_working_memory(self.role_id, "temp1")
        self.manager.add_working_memory(self.role_id, "temp2")

        context = self.manager.load_context(self.role_id)
        self.assertEqual(len(context.working_memory), 2)

        self.manager.clear_working_memory(self.role_id)

        context = self.manager.load_context(self.role_id)
        self.assertEqual(len(context.working_memory), 0)

    def test_add_working_memory_preserves_structured_metadata(self):
        metadata = {"scope": "runtime", "flags": {"safe": True}, "tags": ["a", "b"]}
        self.manager.add_working_memory(self.role_id, {"step": 1}, metadata=metadata)

        context = self.manager.load_context(self.role_id)
        self.assertEqual(context.working_memory[0].metadata["scope"], "runtime")
        self.assertEqual(context.working_memory[0].metadata["flags"]["safe"], True)
        self.assertEqual(context.working_memory[0].metadata["tags"], ["a", "b"])


if __name__ == "__main__":
    unittest.main()
