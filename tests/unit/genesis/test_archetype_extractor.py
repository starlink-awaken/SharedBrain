import unittest
from unittest.mock import MagicMock, patch
import sys
import os
from pathlib import Path

# --- 🚀 B-OS 环境神经接驳 ---
BOS_ROOT = Path(os.getcwd())
sys.path.insert(0, str(BOS_ROOT / "nucleus/Z-Microkernel/organs"))
sys.path.insert(0, str(BOS_ROOT / "organs/D-Genesis/organs"))

from archetype_extractor import ArchetypeExtractor

class TestArchetypeExtractor(unittest.TestCase):
    def setUp(self):
        self.extractor = ArchetypeExtractor()

    @patch("cognitive_gateway.Gateway.call")
    def test_extract_pattern(self, mock_gateway):
        """测试模式提取逻辑"""
        mock_gateway.return_value = {
            "status": "success",
            "content": "class CommonPattern: pass"
        }
        
        sample_code_list = [
            "def a(): pass # common logic",
            "def b(): pass # common logic"
        ]
        
        archetype_code = self.extractor.distill_archetype(sample_code_list, "CommonComponent")
        
        self.assertIn("class CommonPattern", archetype_code)
        mock_gateway.assert_called()

if __name__ == "__main__":
    unittest.main()
