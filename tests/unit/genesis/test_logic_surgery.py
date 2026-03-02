import unittest
from unittest.mock import MagicMock, patch
import sys
import os
from pathlib import Path

# --- 🚀 B-OS 环境神经接驳 ---
BOS_ROOT = Path(os.getcwd())
sys.path.insert(0, str(BOS_ROOT / "nucleus/Z-Microkernel/organs"))
sys.path.insert(0, str(BOS_ROOT / "organs/D-Genesis/organs"))

from refactoring_engine import RefactoringEngine

class TestLogicSurgery(unittest.TestCase):
    def setUp(self):
        self.engine = RefactoringEngine()
        self.mock_gateway = MagicMock()

    @patch("cognitive_gateway.Gateway")
    def test_perform_surgery_logic_compression(self, mock_gateway):
        """测试逻辑手术：深度压缩与重构"""
        mock_gateway.call.return_value = {
            "status": "success",
            "content": "class CleanOrgan: pass"
        }
        
        legacy_code = "class MessyOrgan: def old(self): pass; def old2(self): pass"
        result = self.engine.perform_surgery(legacy_code, gateway=mock_gateway)
        
        self.assertIn("class CleanOrgan", result)
        mock_gateway.call.assert_called()
        # 验证 prompt 中包含了手术公理
        args, _ = mock_gateway.call.call_args
        self.assertIn("LOGIC_SURGERY_AXIOM", args[0])

if __name__ == "__main__":
    unittest.main()
