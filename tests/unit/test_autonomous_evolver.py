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
# Test Autonomous Evolver ≡ Test
# 内涵 ≝ {Test, Autonomous, Evolver}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestAutonomousEvolver)}
# 功能 ⊢ {Test_Autonomous, Autonomous_Evolver, Evolver_Init}
# =============================================================================
import unittest
from unittest.mock import patch

from organs.D_Genesis.organs.autonomous_evolver import Evolver


class TestAutonomousEvolver(unittest.TestCase):
    @patch("organs.D_Genesis.organs.archetype_extractor.ArchetypeExtractor.generate_fix_patch")
    def test_evolver_auto_merge_success(self, mock_generate):
        # 模拟生成一个低风险的修复补丁
        mock_generate.return_value = {
            "status": "success",
            "modified_files": ["organs/D-Memory/organs/some_util.py"],
            "modified_functions": {"dummy": "pass"},
        }

        result = Evolver.process_failed_arena_case("test_bug_01", "ZeroDivisionError", "a/0")

        # 应该通过 Devil 的 TL2 检查并执行自动合并
        print(result)
        self.assertEqual(result["status"], "success")
        self.assertEqual(result["message"], "Evolution applied successfully.")

    @patch("organs.D_Genesis.organs.archetype_extractor.ArchetypeExtractor.generate_fix_patch")
    def test_evolver_manual_staging(self, mock_generate):
        # 模拟生成一个高风险（涉及内核）的补丁
        mock_generate.return_value = {
            "status": "success",
            "modified_files": ["nucleus/Z-Microkernel/engine/core.py"],
            "modified_functions": {"dummy": "pass"},
        }

        result = Evolver.process_failed_arena_case("test_bug_02", "FatalError", "os.exit(1)")

        # 应该被 Devil 拦截并要求 Manual review
        self.assertEqual(result["status"], "staging")
        self.assertIn("Manual review required", result["message"])


if __name__ == "__main__":
    unittest.main()
