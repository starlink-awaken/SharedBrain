from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Component ≡ System_Module
# 内涵 ≝ {Function, Interface, State}
# 外延 ≝ {c | c ∈ System ∧ provides(c, Functionality)}
# 功能 ⊢ {ProvideFunction, MaintainState, ExposeInterface}
# =============================================================================
import unittest
from importlib import import_module

if __package__ in {None, ""}:
    from bootstrap import ensure_project_root_on_sys_path
else:
    ensure_project_root_on_sys_path = import_module(
        f"{__package__}.bootstrap"
    ).ensure_project_root_on_sys_path

ensure_project_root_on_sys_path()

from organs.D_Immunity.organs.syntax_auditor import SyntaxAuditor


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
