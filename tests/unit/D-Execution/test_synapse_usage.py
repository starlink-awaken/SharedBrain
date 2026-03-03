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
                "actions": {
                    "chat": {"command": "curl ... {{model}} {{prompt}}"}
                }
            }
        }

    @patch("subprocess.run")
    def test_usage_extraction_from_json(self, mock_run):
        """测试从 JSON 响应中提取 Usage 信息"""
        # 模拟 OpenAI 格式的返回
        mock_output = {
            "id": "chat-123",
            "choices": [{"message": {"content": "Hello"}}],
            "usage": {
                "prompt_tokens": 50,
                "completion_tokens": 20
            }
        }
        mock_run.return_value = MagicMock(returncode=0, stdout=str(mock_output).replace("'", '"'))

        res = self.hub.call("synapse-groq", "chat", {"model": "mixtral", "prompt": "hi"})

        self.assertEqual(res["status"], "success")
        self.assertIn("usage", res)
        self.assertEqual(res["usage"]["prompt_tokens"], 50)

if __name__ == "__main__":
    unittest.main()
