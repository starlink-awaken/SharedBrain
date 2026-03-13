from __future__ import annotations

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
import unittest
from pathlib import Path

# Set BOS_ROOT before importing any modules
ROOT = Path.cwd()
os.environ["BOS_ROOT"] = str(ROOT)

# --- 🚀 B-OS 环境神经接驳 ---
sys.path.insert(0, str(ROOT / "nucleus/Z-Microkernel/organs"))
sys.path.insert(0, str(ROOT / "organs/D-Immunity/organs"))

from syntax_auditor import SyntaxAuditor


class TestPhagocyteAudit(unittest.TestCase):
    def setUp(self):
        self.auditor = SyntaxAuditor()

    def test_audit_valid_refactored_code(self):
        """测试合法的重构代码审计"""
        valid_code = '''
"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
class TestOrgan(BaseMembrane):
    def validate_internal_state(self): return True
'''
        result = self.auditor.audit(payload=valid_code)
        self.assertTrue(result.is_valid)

    def test_audit_invalid_python_syntax(self):
        """测试非法 Python 语法的拦截"""
        invalid_code = "class TestOrgan: def invalid syntax"
        result = self.auditor.audit(payload=invalid_code)
        self.assertFalse(result.is_valid)
        self.assertIn("语法错误", result.error_msg)

    def test_audit_invalid_naming(self):
        """测试命名规范审计"""
        # 非根目录 .md 文件包含下划线
        invalid_path = "docs/invalid_naming.md"
        result = self.auditor.audit_file_naming(invalid_path)
        self.assertFalse(result.is_valid)
        self.assertIn("包含下划线", result.error_msg)


if __name__ == "__main__":
    unittest.main()
