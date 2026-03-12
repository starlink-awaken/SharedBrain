"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Hybrid Retrieval ≡ Test
# 内涵 ≝ {Test, Hybrid, Retrieval}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestHybridRetrieval)}
# 功能 ⊢ {Test_Hybrid, Hybrid_Retrieval, Retrieval_Init}
# =============================================================================
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

# --- 🚀 B-OS 环境神经接驳 ---
BOS_ROOT = Path(os.getcwd())
sys.path.insert(0, str(BOS_ROOT / "nucleus/Z-Microkernel/organs"))
sys.path.insert(0, str(BOS_ROOT / "nucleus/Z-Spore/engine"))

from cognitive_gateway import CognitiveGateway


class TestHybridRetrieval(unittest.TestCase):
    def setUp(self):
        self.db_path = tempfile.mktemp(suffix=".db", prefix="test_hybrid_")
        if os.path.exists(self.db_path):
            os.remove(self.db_path)

        self.gateway = CognitiveGateway(db_path=self.db_path)
        self.gateway._compressor = MagicMock()
        self.gateway._indexer = MagicMock()

        # 注入一个 mock 节点以便通过 arbitrage_match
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
    def test_hybrid_injection(self, mock_hub_call):
        """测试混合注入逻辑 (拓扑 + 向量)"""
        mock_hub_call.return_value = {"status": "success", "data": "Reply"}
        self.gateway._compressor.compress.return_value = "TOPOLOGY_CONTEXT"
        # 假设向量搜索返回了相关的节点 ID
        self.gateway._indexer.search.return_value = [("node_v1", 0.9, "summary v1")]
        # 针对向量搜索出的节点再次进行压缩扩展
        self.gateway._compressor.compress.side_effect = ["TOPOLOGY_CONTEXT", "VECTOR_CONTEXT"]

        self.gateway.call(prompt="Tell me about metabolism", seed_node_ids=["node_t1"])

        # 验证 Hub.call 收到的 prompt 包含两者
        args, _ = mock_hub_call.call_args
        actual_prompt = args[2]["prompt"]
        self.assertIn("TOPOLOGY_CONTEXT", actual_prompt)
        self.assertIn("VECTOR_CONTEXT", actual_prompt)
        self.assertIn("Tell me about metabolism", actual_prompt)


if __name__ == "__main__":
    unittest.main()
