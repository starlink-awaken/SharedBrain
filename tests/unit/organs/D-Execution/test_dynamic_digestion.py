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
# 内涵: 动态消化机制单元测试套件
# 外延: 测试IntentDigestor的LLM驱动任务分解、DAG构建、依赖解析功能
# 功能: 验证动态意图拆解、子任务依赖关系、能力需求映射的正确性
# =============================================================================

import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

# --- 🚀 B-OS 环境神经接驳 ---
BOS_ROOT = Path(os.getcwd())
sys.path.insert(0, str(BOS_ROOT / "nucleus/Z-Microkernel/organs"))
sys.path.insert(0, str(BOS_ROOT / "organs/D-Execution/organs"))

from intent_digestor import IntentDigestor


class TestDynamicDigestion(unittest.TestCase):
    def setUp(self):
        self.test_db = "tests/unit/D-Execution/test_dynamic_tasks.db"
        if os.path.exists(self.test_db):
            os.remove(self.test_db)
        self.digestor = IntentDigestor(db_path=self.test_db)
        # Disable MetabolicLock for unit tests
        self.digestor.lock = None

    @patch("cognitive_gateway.Gateway.call")
    def test_dynamic_decomposition(self, mock_gateway_call):
        """测试动态 LLM 拆解逻辑"""
        # 1. 模拟 LLM 返回的结构化 DAG
        mock_gateway_call.return_value = {
            "status": "success",
            "content": """
            [
                {"intent": "扫描内存泄漏", "caps": ["infra.scan"], "eu": 0.5, "deps": []},
                {"intent": "重写内存管理逻辑", "caps": ["code.python"], "eu": 2.0, "deps": [0]}
            ]
            """,
        }

        # 2. 摄入
        root = self.digestor.ingest("修复核心系统的内存泄漏")

        # 3. 动态消化
        sub_particles = self.digestor.digest(root, use_llm=True)

        # 4. 验证物理落地
        self.assertEqual(len(sub_particles), 2)
        self.assertEqual(sub_particles[1].dependencies[0], sub_particles[0].id)
        self.assertIn("infra.scan", sub_particles[0].required_capabilities)


if __name__ == "__main__":
    unittest.main()
