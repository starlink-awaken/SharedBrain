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
# Test Grand Symphony Convergence ≡ Test
# 内涵 ≝ {Test, Grand, Symphony, Convergence}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestGrandSymphonyConvergence)}
# 功能 ⊢ {Test_Grand, Grand_Symphony, Symphony_Init}
# =============================================================================
# test_grand_symphony_convergence.py
import json
import shutil
import unittest
from pathlib import Path

from organs.D_Execution.organs.structural_merger import StructuralMerger


class TestGrandSymphonyConvergence(unittest.TestCase):
    """
    交响乐大合奏验证：模拟多 Agent 并发修改同一文件并自动合并。
    验证 AST 级合并器 (v2.0) 的有效性。
    """

    def setUp(self):
        self.test_root = Path("tmp_symphony_test")
        self.master_root = self.test_root / "master"
        self.staging_root = self.test_root / "staging"

        # 清理并创建测试环境
        if self.test_root.exists():
            shutil.rmtree(self.test_root)
        self.master_root.mkdir(parents=True)
        self.staging_root.mkdir(parents=True)

        # 1. 准备 Base 文件
        self.base_file = self.master_root / "core_logic.py"
        self.base_file.write_text(
            "import os\n\ndef main_logic():\n    print('Base logic running')\n", encoding="utf-8"
        )

        self.merger = StructuralMerger(master_root=self.master_root)

    def tearDown(self):
        if self.test_root.exists():
            shutil.rmtree(self.test_root)

    def test_triple_agent_convergence(self):
        """
        测试三个 Agent 的变更合并：
        Agent A: 添加 add_user
        Agent B: 添加 delete_user
        Agent C: 修改 main_logic
        """
        # 模拟 3 个沙盒 Staging 目录
        sandboxes = ["A", "B", "C"]
        contents = {
            "A": "import os\n\ndef main_logic():\n    print('Base logic running')\n\ndef add_user():\n    return 'User Added'\n",
            "B": "import os\n\ndef main_logic():\n    print('Base logic running')\n\ndef delete_user():\n    return 'User Deleted'\n",
            "C": "import os\n\ndef main_logic():\n    print('Base logic running')\n    print('Modified by Agent C')\n",
        }

        for sid in sandboxes:
            staging_path = self.staging_root / f"task_{sid}"
            staging_path.mkdir(parents=True)

            # 写入变更后的文件
            file_in_staging = staging_path / "core_logic.py"
            file_in_staging.write_text(contents[sid], encoding="utf-8")

            # 写入元数据
            meta = {
                "task_id": f"TASK-{sid}",
                "modified_files": ["core_logic.py"],
                "added_files": [],
            }
            (staging_path / ".diff_meta.json").write_text(json.dumps(meta))

            # 执行合并
            print(f"🎵 [Symphony] Merging changes from Agent {sid}...")
            res = self.merger.merge_staging(staging_path)
            self.assertEqual(res["status"], "success")

        # 验证最终合并结果
        final_content = self.base_file.read_text(encoding="utf-8")
        print("\n--- Final Merged Content ---")
        print(final_content)
        print("----------------------------\n")

        # 断言
        self.assertIn("def add_user():", final_content)
        self.assertIn("def delete_user():", final_content)
        self.assertIn("print('Modified by Agent C')", final_content)
        self.assertIn("import os", final_content)

        print("✅ 大合奏协同验证成功：多 Agent 变更已无损收敛。")


if __name__ == "__main__":
    unittest.main()
