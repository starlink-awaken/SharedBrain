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
# Test Skill Feedback Loop ≡ Test
# 内涵 ≝ {Test, Skill, Feedback, Loop}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestSkillFeedbackLoop)}
# 功能 ⊢ {Test_Skill, Skill_Feedback, Feedback_Init}
# =============================================================================
# test_skill_feedback_loop.py
import os
import unittest
from unittest.mock import patch

from organs.D_Execution.organs.skill_extractor import SkillExtractor
from organs.D_Genesis.organs.evolution_forge import global_forge


class TestSkillFeedbackLoop(unittest.TestCase):
    """测试技能提取与 DNA 回馈闭环"""

    def setUp(self):
        # 模拟 Coordinator.call - 使用正确的导入路径
        self.patcher = patch("organs.D_Execution.organs.execution_coordinator.Coordinator.call")
        self.mock_coordinator_call = self.patcher.start()

        # 模拟 ArchetypeExtractor.distill_archetype
        self.distill_patcher = patch(
            "organs.D_Genesis.organs.archetype_extractor.ArchetypeExtractor.distill_archetype"
        )
        self.mock_distill = self.distill_patcher.start()
        self.mock_distill.return_value = "def generic_skill(): pass"

    def tearDown(self):
        self.patcher.stop()
        self.distill_patcher.stop()
        # 清理生成的模拟 DNA 文件
        dna_path = "nucleus/Z-Spore/archetypes/cells/law_test_skill.py"
        if os.path.exists(dna_path):
            os.remove(dna_path)

    def test_feedback_loop_trigger(self):
        """测试从 Execution 触发反馈到 Genesis 的全流程"""

        # 1. 配置 Mock：当 Coordinator 被调用时，如果是发往 genesis，则直接路由到本地 forge
        def side_effect(uri, params):
            if uri == "bos://genesis/archetype/distill":
                return global_forge._handle_archetype_distill(params)
            return {"status": "mocked"}

        self.mock_coordinator_call.side_effect = side_effect

        # 2. 模拟一个高价值任务完成
        task_params = {
            "task_id": "T-999",
            "content": "class AdvancedOptimizer: pass",
            "type": "test_skill",
        }

        # 3. 触发提取器
        # 3. 触发提取器（创建实例）
        extractor = SkillExtractor()
        result = extractor._handle_extract_from_task(task_params)

        # 4. 验证
        self.assertEqual(result["status"], "success")
        self.assertEqual(result["genesis_receipt"]["status"], "success")

        # 5. 验证物理文件是否生成 (Z-Spore 沉淀)
        archetype_name = result["genesis_receipt"]["archetype_name"]
        dna_rel_path = f"nucleus/Z-Spore/archetypes/cells/law_{archetype_name.lower()}.py"
        bos_root = os.environ.get("BOS_ROOT", ".")
        dna_path = os.path.join(bos_root, dna_rel_path)
        self.assertTrue(os.path.exists(dna_path))
        print(f"✅ 技能反馈闭环验证成功。DNA 已沉淀至: {dna_path}")

        # 清理
        if os.path.exists(dna_path):
            os.remove(dna_path)


if __name__ == "__main__":
    unittest.main()
