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
import unittest

from organs.D_Genesis.organs.refactoring_engine import RefactoringEngine


class TestRefactoringEngine(unittest.TestCase):
    def setUp(self):
        self.engine = RefactoringEngine()

    def test_apply_l3_organ_template(self):
        """测试 L3 器官模板应用"""
        legacy_code = "def my_func(): pass"
        metadata = {"name": "Test Organ", "owner": "@Tester", "summary": "Testing refactor"}

        refactored = self.engine.apply_template("l3_organ", legacy_code, metadata)

        self.assertIn("Type: Organ", refactored)
        self.assertIn("@Tester", refactored)
        self.assertIn("BaseMembrane", refactored)
        self.assertIn("def my_func(): pass", refactored)

    def test_apply_unknown_template(self):
        """测试未知模板的处理"""
        with self.assertRaises(ValueError):
            self.engine.apply_template("unknown", "code", {})


if __name__ == "__main__":
    unittest.main()
