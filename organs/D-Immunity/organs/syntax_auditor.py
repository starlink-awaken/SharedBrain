"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: D-Immunity/rules/system_integrity.md
Layer: L3
Constraint: "[!!] STATIC_SYNTAX_AUDIT_ONLY"
Summary: '语法审计器 - 对Python、JSON、YAML进行静态语法分析，不执行任何代码。'
---
"""

import ast
import json
import yaml
import os
import sys
from typing import Optional, Union
from dataclasses import dataclass

import importlib.util
from pathlib import Path


def _load_base_membrane():
    root = os.environ.get("BOS_ROOT", os.getcwd())
    bm_path = Path(root) / "nucleus" / "Z-Microkernel" / "organs" / "base_membrane.py"
    spec = importlib.util.spec_from_file_location("_bos_base_membrane", str(bm_path))
    if spec is None or spec.loader is None:
        raise ImportError("failed_to_load_base_membrane")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    if not hasattr(mod, "BaseMembrane"):
        raise ImportError("base_membrane_missing_BaseMembrane")
    return mod.BaseMembrane


BaseMembrane = _load_base_membrane()

current_dir = os.path.dirname(os.path.abspath(__file__))
ar_path = os.path.join(current_dir, "audit_result.py")
spec = importlib.util.spec_from_file_location("audit_result", ar_path)
if spec is None or spec.loader is None:
    raise ImportError("failed_to_load_audit_result")
ar_mod = importlib.util.module_from_spec(spec)
sys.modules["audit_result"] = ar_mod
spec.loader.exec_module(ar_mod)
AuditResult = ar_mod.AuditResult


class SyntaxAuditor(BaseMembrane):
    """
    语法审计器（静态分析层）。

    支持Python（ast.parse）、JSON和YAML的语法检查。
    仅进行语法分析，不执行任何代码。
    """

    def __init__(self):
        super().__init__(metadata_path="organs/D-Immunity/organs/syntax_auditor.py")
        self.layer = "syntax"

    def audit(self, payload: Optional[str] = None, file_path: Optional[str] = None) -> AuditResult:
        """
        审计语法。

        参数：
            payload: 原始字符串内容
            file_path: 文件路径（如果提供，将读取文件内容并忽略payload）

        返回：
            AuditResult对象，指示语法是否有效以及错误信息。

        注意：
            如果同时提供了payload和file_path，将使用file_path。
            如果没有提供任何内容，返回无效结果。
        """
        content = None
        language = None

        # 确定内容来源
        if file_path is not None:
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()
                # 根据文件扩展名推断语言
                language = self._infer_language_from_extension(file_path)
                if language is None:
                    return AuditResult(
                        is_valid=False,
                        error_msg=f"不支持的文件扩展名: {os.path.splitext(file_path)[1].lower()}",
                        layer=self.layer,
                    )
            except Exception as e:
                return AuditResult(
                    is_valid=False, error_msg=f"无法读取文件 {file_path}: {e}", layer=self.layer
                )
        elif payload is not None:
            if payload.strip() == "":
                return AuditResult(
                    is_valid=False,
                    error_msg="空 payload",
                    layer=self.layer,
                )
            content = payload
            # 如果没有文件路径，尝试自动检测语言
            language = self._detect_language(content)
        else:
            return AuditResult(
                is_valid=False, error_msg="未提供payload或file_path", layer=self.layer
            )

        # 如果语言未知，尝试所有支持的语法
        if language is None:
            # 尝试Python、JSON、YAML
            for lang in ["python", "json", "yaml"]:
                result = self._check_syntax(content, lang)
                if result.is_valid:
                    return result
            # 如果都失败，返回第一个错误
            return self._check_syntax(content, "python")

        # 已知语言，直接检查
        return self._check_syntax(content, language)

    def _infer_language_from_extension(self, file_path: str) -> Optional[str]:
        """根据文件扩展名推断语言"""
        ext = os.path.splitext(file_path)[1].lower()
        mapping = {
            ".py": "python",
            ".json": "json",
            ".yaml": "yaml",
            ".yml": "yaml",
        }
        return mapping.get(ext)

    def _detect_language(self, content: str) -> Optional[str]:
        """尝试通过启发式方法检测语言"""
        content = content.strip()
        if not content:
            return None

        if content.startswith("{") or content.startswith("["):
            return "json"

        # 尝试Python：检查常见关键字
        python_keywords = ["def ", "class ", "import ", "from ", "print(", "if __name__"]
        for keyword in python_keywords:
            if keyword in content:
                return "python"

        # 尝试YAML：检查常见模式
        yaml_patterns = [": ", "- ", "---", "..."]
        for pattern in yaml_patterns:
            if pattern in content:
                return "yaml"

        return None

    def _check_syntax(self, content: str, language: str) -> AuditResult:
        """执行具体的语法检查"""
        try:
            if language == "python":
                ast.parse(content)
                return AuditResult(is_valid=True, error_msg="", layer=self.layer)
            elif language == "json":
                json.loads(content)
                return AuditResult(is_valid=True, error_msg="", layer=self.layer)
            elif language == "yaml":
                yaml.safe_load(content)
                return AuditResult(is_valid=True, error_msg="", layer=self.layer)
            else:
                return AuditResult(
                    is_valid=False, error_msg=f"不支持的语言: {language}", layer=self.layer
                )
        except Exception as e:
            return AuditResult(
                is_valid=False, error_msg=f"{language}语法错误: {e}", layer=self.layer
            )

    def validate_internal_state(self) -> bool:
        """BaseMembrane要求的内部状态验证"""
        # 简单的自我检查：确保可以解析简单的示例
        test_cases = [
            ('{"test": 1}', "json"),
            ("def foo(): pass", "python"),
            ("key: value", "yaml"),
        ]
        for content, lang in test_cases:
            result = self._check_syntax(content, lang)
            if not result.is_valid:
                return False
        return True


# 全局单例实例
Auditor = SyntaxAuditor()

if __name__ == "__main__":
    # 事前自审：是否遵守了静态分析原则？是的，没有使用exec/eval。
    print("🧪 语法审计器自测开始...")

    auditor = SyntaxAuditor()

    # 测试有效用例
    valid_python = "print('hello')"
    result = auditor.audit(payload=valid_python)
    print(f"Python有效测试: {result}")

    valid_json = '{"key": "value"}'
    result = auditor.audit(payload=valid_json)
    print(f"JSON有效测试: {result}")

    valid_yaml = "key: value"
    result = auditor.audit(payload=valid_yaml)
    print(f"YAML有效测试: {result}")

    # 测试无效用例
    invalid_python = "print('hello'"
    result = auditor.audit(payload=invalid_python)
    print(f"Python无效测试: {result}")

    invalid_json = '{"key": "value"'
    result = auditor.audit(payload=invalid_json)
    print(f"JSON无效测试: {result}")

    invalid_yaml = ": invalid"
    result = auditor.audit(payload=invalid_yaml)
    print(f"YAML无效测试: {result}")

    # 测试文件路径
    import tempfile

    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
        f.write('{"test": 123}')
        f.flush()
        result = auditor.audit(file_path=f.name)
        print(f"文件路径测试: {result}")
        os.unlink(f.name)

    print("✅ 语法审计器自测完成。")
