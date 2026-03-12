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
# Component ≡ System_Module
# 内涵 ≝ {Function, Interface, State}
# 外延 ≝ {c | c ∈ System ∧ provides(c, Functionality)}
# 功能 ⊢ {ProvideFunction, MaintainState, ExposeInterface}
# =============================================================================

"""
语法审计器单元测试
覆盖 SyntaxAuditor 和 AuditResult
目标覆盖率: > 90%
"""

import json
import sys
from pathlib import Path

import pytest

# ── 标准导入 ─────────────────────────────────────────────────

try:
    from audit_result import AuditResult
    from syntax_auditor import SyntaxAuditor
except ImportError:
    # 兼容性回退
    root_path = Path(__file__).parent.parent.parent.parent

    # organs/D-Immunity/organs
    immunity_path = root_path / "organs/D-Immunity/organs"
    if str(immunity_path) not in sys.path:
        sys.path.insert(0, str(immunity_path))

    from audit_result import AuditResult
    from syntax_auditor import SyntaxAuditor

# ════════════════════════════════════════════════════════════════
# AuditResult 测试
# ════════════════════════════════════════════════════════════════


class TestAuditResult:
    """测试 AuditResult 数据类"""

    def test_creation_valid(self):
        """测试有效结果的创建"""
        result = AuditResult(is_valid=True, error_msg="", layer="syntax")
        assert result.is_valid is True
        assert result.error_msg == ""
        assert result.layer == "syntax"

    def test_creation_invalid(self):
        """测试无效结果的创建"""
        result = AuditResult(is_valid=False, error_msg="Syntax error", layer="syntax")
        assert result.is_valid is False
        assert result.error_msg == "Syntax error"
        assert result.layer == "syntax"

    def test_str_valid(self):
        """测试有效结果的字符串表示"""
        result = AuditResult(is_valid=True, error_msg="", layer="syntax")
        str_repr = str(result)
        assert "✅" in str_repr
        assert "syntax" in str_repr

    def test_str_invalid(self):
        """测试无效结果的字符串表示"""
        result = AuditResult(is_valid=False, error_msg="Missing parenthesis", layer="syntax")
        str_repr = str(result)
        assert "❌" in str_repr
        assert "Missing parenthesis" in str_repr
        assert "syntax" in str_repr


# ════════════════════════════════════════════════════════════════
# SyntaxAuditor 测试
# ════════════════════════════════════════════════════════════════


class TestSyntaxAuditor:
    """测试 SyntaxAuditor 功能"""

    @pytest.fixture
    def auditor(self):
        """提供 SyntaxAuditor 实例"""
        return SyntaxAuditor()

    # Python 语法检查测试
    def test_python_valid_payload(self, auditor):
        """测试有效的 Python 代码"""
        code = "def foo():\n    return 42"
        result = auditor.audit(payload=code)
        assert result.is_valid is True
        assert result.layer == "syntax"

    def test_python_invalid_payload(self, auditor):
        """测试无效的 Python 代码"""
        code = "def foo(:\n    pass"
        result = auditor.audit(payload=code)
        assert result.is_valid is False
        assert "python语法错误" in result.error_msg.lower() or "syntax" in result.error_msg.lower()

    def test_python_file_valid(self, auditor, tmp_path):
        """测试有效的 Python 文件"""
        file_path = tmp_path / "test.py"
        file_path.write_text("print('hello')")
        result = auditor.audit(file_path=str(file_path))
        assert result.is_valid is True

    def test_python_file_invalid(self, auditor, tmp_path):
        """测试无效的 Python 文件"""
        file_path = tmp_path / "bad.py"
        file_path.write_text("print('hello'")
        result = auditor.audit(file_path=str(file_path))
        assert result.is_valid is False

    # JSON 语法检查测试
    def test_json_valid_payload(self, auditor):
        """测试有效的 JSON 字符串"""
        data = '{"key": "value", "number": 123}'
        result = auditor.audit(payload=data)
        assert result.is_valid is True

    def test_json_invalid_payload(self, auditor):
        """测试无效的 JSON 字符串"""
        data = '{"key": "value", "number": 123'
        result = auditor.audit(payload=data)
        assert result.is_valid is False
        assert "json语法错误" in result.error_msg.lower()

    def test_json_file_valid(self, auditor, tmp_path):
        """测试有效的 JSON 文件"""
        file_path = tmp_path / "data.json"
        file_path.write_text('{"test": 456}')
        result = auditor.audit(file_path=str(file_path))
        assert result.is_valid is True

    def test_json_file_invalid(self, auditor, tmp_path):
        """测试无效的 JSON 文件"""
        file_path = tmp_path / "bad.json"
        file_path.write_text('{"test": 456')
        result = auditor.audit(file_path=str(file_path))
        assert result.is_valid is False

    # YAML 语法检查测试
    def test_yaml_valid_payload(self, auditor):
        """测试有效的 YAML 字符串"""
        data = "key: value\nlist:\n  - item1\n  - item2"
        result = auditor.audit(payload=data)
        assert result.is_valid is True

    def test_yaml_invalid_payload(self, auditor):
        """测试无效的 YAML 字符串"""
        data = ": invalid"
        result = auditor.audit(payload=data)
        assert result.is_valid is False
        assert "yaml语法错误" in result.error_msg.lower()

    def test_yaml_file_valid(self, auditor, tmp_path):
        """测试有效的 YAML 文件"""
        file_path = tmp_path / "config.yaml"
        file_path.write_text("name: test\nvalue: 123")
        result = auditor.audit(file_path=str(file_path))
        assert result.is_valid is True

    def test_yaml_file_yml_extension(self, auditor, tmp_path):
        """测试 .yml 扩展名的 YAML 文件"""
        file_path = tmp_path / "config.yml"
        file_path.write_text("key: value")
        result = auditor.audit(file_path=str(file_path))
        assert result.is_valid is True

    # 语言检测测试
    def test_language_detection_json(self, auditor):
        """测试自动检测 JSON 语言"""
        data = "[1, 2, 3]"
        result = auditor.audit(payload=data)
        assert result.is_valid is True

    def test_language_detection_python(self, auditor):
        """测试自动检测 Python 语言"""
        data = "import sys\nprint(sys.version)"
        result = auditor.audit(payload=data)
        assert result.is_valid is True

    def test_language_detection_yaml(self, auditor):
        """测试自动检测 YAML 语言"""
        data = "---\nkey: value\n..."
        result = auditor.audit(payload=data)
        assert result.is_valid is True

    # 边界情况测试
    def test_empty_payload(self, auditor):
        """测试空 payload"""
        result = auditor.audit(payload="")
        # 空字符串可能被检测为未知语言，但检查应该返回无效
        # 实际上，我们的检测会返回None，然后尝试所有语言，都会失败
        assert result.is_valid is False

    def test_no_payload_no_file(self, auditor):
        """测试未提供 payload 和 file_path"""
        result = auditor.audit()
        assert result.is_valid is False
        assert "未提供payload或file_path" in result.error_msg

    def test_file_not_found(self, auditor):
        """测试文件不存在"""
        result = auditor.audit(file_path="/nonexistent/file.py")
        assert result.is_valid is False
        assert "无法读取文件" in result.error_msg

    def test_unsupported_extension(self, auditor, tmp_path):
        """测试不支持的文件扩展名"""
        file_path = tmp_path / "test.txt"
        file_path.write_text("some text")
        result = auditor.audit(file_path=str(file_path))
        # 扩展名未知，会尝试所有语言，可能失败
        assert result.is_valid is False

    def test_payload_overrides_file(self, auditor, tmp_path):
        """测试同时提供 payload 和 file_path 时，file_path 优先"""
        # 创建一个无效的 Python 文件
        file_path = tmp_path / "test.py"
        file_path.write_text("invalid python (")
        # 提供一个有效的 JSON payload
        payload = '{"valid": true}'
        result = auditor.audit(payload=payload, file_path=str(file_path))
        # 应该使用文件内容（无效），而不是 payload
        assert result.is_valid is False  # 因为文件是无效的 Python

    def test_validate_internal_state(self, auditor):
        """测试内部状态验证"""
        assert auditor.validate_internal_state() is True

    # 性能测试（简单）
    def test_large_json(self, auditor):
        """测试大型 JSON 的语法检查"""
        large_data = json.dumps({"array": list(range(1000))})
        result = auditor.audit(payload=large_data)
        assert result.is_valid is True

    def test_large_yaml(self, auditor):
        """测试大型 YAML 的语法检查"""
        large_data = "items:\n" + "\n".join(f"  - item{i}" for i in range(1000))
        result = auditor.audit(payload=large_data)
        assert result.is_valid is True


if __name__ == "__main__":
    # 简单运行测试
    import sys

    sys.exit(pytest.main([__file__, "-v"]))
