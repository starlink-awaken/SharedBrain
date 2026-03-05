import unittest
from unittest.mock import patch, MagicMock
from organs.D_Genesis.organs.autonomous_evolver import Evolver

class TestAutonomousEvolver(unittest.TestCase):
    
    @patch("organs.D_Genesis.organs.archetype_extractor.ArchetypeExtractor.generate_fix_patch")
    def test_evolver_auto_merge_success(self, mock_generate):
        # 模拟生成一个低风险的修复补丁
        mock_generate.return_value = {
            "status": "success",
            "modified_files": ["organs/D-Memory/organs/some_util.py"],
            "modified_functions": {"dummy": "pass"}
        }
        
        result = Evolver.process_failed_arena_case("test_bug_01", "ZeroDivisionError", "a/0")
        
        # 应该通过 Devil 的 TL2 检查并执行自动合并
        print(result); self.assertEqual(result["status"], "success")
        self.assertEqual(result["message"], "Evolution applied successfully.")

    @patch("organs.D_Genesis.organs.archetype_extractor.ArchetypeExtractor.generate_fix_patch")
    def test_evolver_manual_staging(self, mock_generate):
        # 模拟生成一个高风险（涉及内核）的补丁
        mock_generate.return_value = {
            "status": "success",
            "modified_files": ["nucleus/Z-Microkernel/engine/core.py"],
            "modified_functions": {"dummy": "pass"}
        }
        
        result = Evolver.process_failed_arena_case("test_bug_02", "FatalError", "os.exit(1)")
        
        # 应该被 Devil 拦截并要求 Manual review
        self.assertEqual(result["status"], "staging")
        self.assertIn("Manual review required", result["message"])

if __name__ == "__main__":
    unittest.main()
