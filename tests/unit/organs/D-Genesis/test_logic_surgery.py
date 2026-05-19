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
# Test Logic Surgery ≡ Test
# 内涵 ≝ {Test, Logic, Surgery}
# 外延 ≝ {e | e ∈ D-Genesis ∧ implements(e, TestLogicSurgery)}
# 功能 ⊢ {Test_Logic, Logic_Surgery, Surgery_Init}
# =============================================================================
import unittest
from unittest.mock import MagicMock

from organs.D_Genesis.organs.refactoring_engine import RefactoringEngine


class TestLogicSurgery(unittest.TestCase):
    def setUp(self):
        self.engine = RefactoringEngine()
        self.mock_gateway = MagicMock()

    def test_perform_surgery_logic_compression(self):
        """测试逻辑手术：深度压缩与重构"""
        self.mock_gateway.call.return_value = {
            "status": "success",
            "content": "class CleanOrgan: pass",
        }

        legacy_code = "class MessyOrgan: def old(self): pass; def old2(self): pass"
        result = self.engine.perform_surgery(legacy_code, gateway=self.mock_gateway)

        self.assertIn("class CleanOrgan", result)
        self.mock_gateway.call.assert_called()
        # 验证 prompt 中包含了手术公理
        args, _ = self.mock_gateway.call.call_args
        self.assertIn("LOGIC_SURGERY_AXIOM", args[0])


if __name__ == "__main__":
    unittest.main()
