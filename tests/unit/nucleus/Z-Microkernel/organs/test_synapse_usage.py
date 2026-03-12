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
# Test Synapse Usage ≡ Test
# 内涵 ≝ {Test, Synapse, Usage}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestSynapseUsage)}
# 功能 ⊢ {Test_Synapse, Synapse_Usage, Usage_Init}
# =============================================================================
import os
import sys
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

# --- 🚀 B-OS 环境神经接驳 ---
BOS_ROOT = Path(os.getcwd())
sys.path.insert(0, str(BOS_ROOT / "nucleus/Z-Microkernel/organs"))
sys.path.insert(0, str(BOS_ROOT / "organs/D-Execution/organs/engine"))

from synapse_hub import SynapseHub


class TestSynapseUsage(unittest.TestCase):
    def setUp(self):
        self.hub = SynapseHub()
        self.hub.drivers = {
            "synapse-groq": {
                "tool_id": "synapse-groq",
                "actions": {"chat": {"command": "curl ... {{model}} {{prompt}}"}},
            }
        }

    @patch("subprocess.run")
    def test_usage_extraction_from_json(self, mock_run):
        """测试从 JSON 响应中提取 Usage 信息"""
        # 模拟 OpenAI 格式的返回
        mock_output = {
            "id": "chat-123",
            "choices": [{"message": {"content": "Hello"}}],
            "usage": {"prompt_tokens": 50, "completion_tokens": 20},
        }
        mock_run.return_value = MagicMock(returncode=0, stdout=str(mock_output).replace("'", '"'))

        res = self.hub.call("synapse-groq", "chat", {"model": "mixtral", "prompt": "hi"})

        self.assertEqual(res["status"], "success")
        self.assertIn("usage", res)
        self.assertEqual(res["usage"]["prompt_tokens"], 50)


if __name__ == "__main__":
    unittest.main()
