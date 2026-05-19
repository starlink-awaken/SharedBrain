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
# Test True Genesis Loop ≡ Test
# 内涵 ≝ {Test, True, Genesis, Loop}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestTrueGenesisLoop)}
# 功能 ⊢ {Test_True, True_Genesis, Genesis_Init}
# =============================================================================
# test_true_genesis_loop.py
import unittest
from unittest.mock import MagicMock

from organs.D_Genesis.organs.archetype_extractor import ArchetypeExtractor
from organs.D_Immunity.organs.devil_audit_gate import Devil


class TestTrueGenesisLoop(unittest.TestCase):
    """测试真实的大模型演化闭环（逻辑验证）"""

    def setUp(self):
        self.extractor = ArchetypeExtractor()

    def test_generate_fix_and_evaluate(self):
        # 1. 模拟 LLM 网关
        mock_gateway = MagicMock()
        mock_gateway.call.return_value = {
            "status": "success",
            "content": '{"modified_functions": {"calculate_tax": "return amount * 0.2"}, "modified_files": ["organs/D-Economy/logic.py"]}',
        }

        # 2. 调用补丁生成 (依赖注入)
        patch_data = self.extractor.generate_fix_patch(
            "ZeroDivisionError in calculate_tax",
            "def calculate_tax(amount): return amount / 0",
            gateway=mock_gateway,
        )

        self.assertIn("modified_functions", patch_data)
        self.assertEqual(patch_data["modified_functions"]["calculate_tax"], "return amount * 0.2")
        print("✅ 成功模拟 LLM 生成修复补丁。")

        # 3. 模拟 @Devil 执行风险评估 (低风险但缺测试 -> WARN)
        decision = Devil.evaluate_auto_convergence(patch_data, context_threat_level=2)
        self.assertEqual(decision["strategy"], "WARN")
        self.assertIn("missing_tests", decision)
        print(f"✅ @Devil 发出缺测试告警: {decision['reason']}")

        # 4. 模拟 @Devil 执行风险评估 (涉及核心层，高风险)
        patch_data_core = {"modified_files": ["nucleus/Z-Microkernel/core.py"]}
        decision_core = Devil.evaluate_auto_convergence(patch_data_core, context_threat_level=2)
        self.assertEqual(decision_core["strategy"], "MANUAL")
        print(f"✅ @Devil 拦截核心层变更并要求人工 Review: {decision_core['reason']}")


if __name__ == "__main__":
    unittest.main()
