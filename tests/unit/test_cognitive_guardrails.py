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
# Test Cognitive Guardrails ≡ Test
# 内涵 ≝ {Test, Cognitive, Guardrails}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestCognitiveGuardrails)}
# 功能 ⊢ {Test_Cognitive, Cognitive_Guardrails, Guardrails_Init}
# =============================================================================
# test_cognitive_guardrails.py
import unittest

import pytest

pytest.skip("output_reshaper not yet implemented (D-Extension Phase 3)", allow_module_level=True)

from organs.D_Execution.organs.output_reshaper import Reshaper


class TestCognitiveGuardrails(unittest.TestCase):
    def test_truncation(self):
        # 模拟超长输出
        long_output = "A" * 10000
        response = {"status": "success", "data": long_output, "stderr": ""}

        reshaped = Reshaper.reshape(response, "echo long")

        self.assertTrue("[COGNITIVE GUARDRAIL: Output truncated" in reshaped["data"])
        self.assertLess(len(reshaped["data"]), 10000)
        self.assertTrue(reshaped["data"].startswith("A" * int(Reshaper.max_chars * 0.15)))
        self.assertTrue(reshaped["data"].endswith("A" * int(Reshaper.max_chars * 0.25)))

    def test_git_affordance(self):
        response = {
            "status": "error",
            "data": "",
            "stderr": "fatal: not a git repository (or any of the parent directories): .git",
        }
        reshaped = Reshaper.reshape(response, "git status")
        self.assertIn("Do you need to run 'git init'", reshaped["affordance"])

    def test_python_affordance(self):
        response = {
            "status": "error",
            "data": "",
            "stderr": "ModuleNotFoundError: No module named 'numpy'",
        }
        reshaped = Reshaper.reshape(response, "python script.py")
        self.assertIn("Missing Python module: numpy", reshaped["affordance"])

    def test_general_error_affordance(self):
        response = {"status": "error", "data": "", "stderr": "Unknown weird error"}
        reshaped = Reshaper.reshape(response, "some_weird_tool")
        self.assertIn("Read the stderr carefully", reshaped["affordance"])

    def test_success_affordance(self):
        response = {"status": "success", "data": "Hello World", "stderr": ""}
        reshaped = Reshaper.reshape(response, "echo 'Hello World'")
        self.assertEqual(
            "Action completed successfully. Please proceed with your plan.", reshaped["affordance"]
        )


if __name__ == "__main__":
    unittest.main()
