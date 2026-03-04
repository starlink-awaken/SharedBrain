# test_devil_audit.py
import unittest
from organs.D_Immunity.organs.devil_audit_gate import Devil

class TestDevilAudit(unittest.TestCase):
    """测试 @Devil 审计网关的拦截逻辑"""

    def test_reject_hardcoded_path(self):
        """测试拦截硬编码路径"""
        diff = {
            "added_files": ["new_file.py"],
            "patch_content": "path = '/Users/admin/data.txt'\nprint(path)"
        }
        result = Devil.audit_change("agent-001", diff)
        
        self.assertFalse(result["approved"])
        self.assertIn("发现硬编码路径", result["reason"])
        print(f"✅ 成功拦截硬编码路径: {result['reason']}")

    def test_approve_clean_code(self):
        """测试批准合规代码"""
        diff = {
            "added_files": ["clean_file.py"],
            "patch_content": "import os\npath = os.environ.get('DATA_PATH')\nprint(path)"
        }
        result = Devil.audit_change("agent-002", diff)
        
        self.assertTrue(result["approved"])
        self.assertEqual(result["suggested_action"], "APPROVE")
        print(f"✅ 成功批准合规代码: {result['reason']}")

if __name__ == "__main__":
    unittest.main()
