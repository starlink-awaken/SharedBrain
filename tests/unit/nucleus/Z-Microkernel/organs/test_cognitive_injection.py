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
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

# --- 🚀 B-OS 环境神经接驳 ---
BOS_ROOT = Path(os.getcwd())
sys.path.insert(0, str(BOS_ROOT / "nucleus/Z-Microkernel/organs"))
sys.path.insert(0, str(BOS_ROOT / "nucleus/Z-Spore/engine"))

from cognitive_gateway import CognitiveGateway


class TestCognitiveInjection(unittest.TestCase):
    def setUp(self):
        # 使用临时数据库文件，避免相对路径目录不存在的问题
        self.db_path = tempfile.mktemp(suffix=".db", prefix="test_cognitive_")
        if os.path.exists(self.db_path):
            os.remove(self.db_path)

        self.gateway = CognitiveGateway(db_path=self.db_path)

        # 注入一个 mock 节点
        with self.gateway._get_connection() as conn:
            conn.execute(
                """
            INSERT INTO cognitive_pools (model_id, synapse_id, provider_id, iq_level, cost_per_1k, specialties, last_update)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
                ("gpt-4o", "synapse-openai", "openai", 9.0, 0.03, "general", 0),
            )
            conn.commit()

    def tearDown(self):
        if os.path.exists(self.db_path):
            os.remove(self.db_path)

    @patch("cognitive_gateway.Hub.call")
    @patch("context_compressor.ContextCompressor.compress")
    def test_injection_logic(self, mock_compress, mock_hub_call):
        """测试上下文注入逻辑"""
        mock_compress.return_value = "COMPRESSED_CONTEXT"
        mock_hub_call.return_value = {"status": "success", "data": "Reply"}

        # Disable semantic indexer to isolate seed-based injection
        with patch.object(self.gateway, "_indexer", None):
            res = self.gateway.call(prompt="Tell me about the project", seed_node_ids=["node1"])

        self.assertEqual(res["status"], "success")

        # 验证 compress 被调用
        mock_compress.assert_called_with(["node1"], depth=1)

        # 验证 Hub.call 收到的 prompt 包含注入的内容
        args, _ = mock_hub_call.call_args
        actual_prompt = args[2]["prompt"]
        self.assertIn("COMPRESSED_CONTEXT", actual_prompt)
        self.assertIn("Tell me about the project", actual_prompt)

    @patch("cognitive_gateway.Hub.call")
    def test_no_injection_if_no_seeds(self, mock_hub_call):
        """测试无种子节点时不注入"""
        mock_hub_call.return_value = {"status": "success", "data": "Reply"}

        # Disable indexer to isolate seed-injection behavior
        with patch.object(self.gateway, "_indexer", None):
            self.gateway.call(prompt="Hello")

        args, _ = mock_hub_call.call_args
        actual_prompt = args[2]["prompt"]
        self.assertEqual(actual_prompt, "Hello")


if __name__ == "__main__":
    unittest.main()
