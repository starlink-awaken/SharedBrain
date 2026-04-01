"""
---
Type: Module
Status: ACTIVE
Layer: L3
---
"""

from __future__ import annotations

import ast
import importlib.util
import json
import logging
import os
import sys
from pathlib import Path

import yaml

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Immunity_Organ ≡ Security_System
# 内涵 ≝ {Scan, Detect, Heal, Protect}
# 外延 ≝ {i | i ∈ D-Immunity ∧ protects(i, System)}
# 功能 ⊢ {ScanThreats, DetectViolations, HealSystem}
# =============================================================================

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: organs/D-Immunity/AGENTS.md
Layer: L3
Constraint: "[!!] STATIC_SYNTAX_AUDIT_ONLY"
Summary: '语法审计器 - 对Python、JSON、YAML进行静态语法分析，不执行任何代码。'
---
"""

_log = logging.getLogger(__name__)


def _resolve_project_root() -> Path:
    """Return repository root without depending on the current working directory."""
    configured_root = os.environ.get("BOS_ROOT")
    if configured_root:
        candidate = Path(configured_root)
        if (candidate / "nucleus" / "Z-Spore" / "init" / "base_membrane.py").exists():
            return candidate
    return Path(__file__).resolve().parents[3]


def _load_base_membrane() -> type[object]:
    root = _resolve_project_root()
    bm_path = Path(root) / "nucleus" / "Z-Spore" / "init" / "base_membrane.py"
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
    新增文件命名约定审计（基于R0-ACT-SYS-ST01-07_naming_convention.md）。
    """

    def __init__(self) -> None:
        super().__init__(metadata_path="organs/D-Immunity/organs/syntax_auditor.py")
        self.layer = "syntax"
        # 项目根目录：SharedBrain 目录
        import os
        from pathlib import Path

        current_dir = os.path.dirname(os.path.abspath(__file__))
        self.project_root = Path(current_dir).parent.parent.parent

    def audit_python_syntax(self, code: str) -> AuditResult:
        """
        审计Python语法。

        Args:
            code: Python源代码字符串

        Returns:
            AuditResult对象，is_valid表示语法是否正确。
        """
        try:
            ast.parse(code)
            return AuditResult(is_valid=True, error_msg="", layer=self.layer)
        except SyntaxError as e:
            error_msg = f"Python语法错误: {e.msg}"
            return AuditResult(is_valid=False, error_msg=error_msg, layer=self.layer)
        except (ValueError, UnicodeDecodeError) as e:
            error_msg = f"Python解析异常: {e}"
            return AuditResult(is_valid=False, error_msg=error_msg, layer=self.layer)

    def audit_file_naming(self, filepath: str) -> AuditResult:
        """
        审计文件命名约定。

        规则1: 目录名或markdown文件中不能使用下划线。
        规则2: 根目录下的文件如README.md应大写。任务/文档目录应小写并使用连字符。
        简化版: 首先执行'.md文件和目录中不能使用下划线'的规则。

        Args:
            filepath: 文件路径（绝对或相对）

        Returns:
            AuditResult对象，is_valid表示命名是否符合规范。
        """
        # 标准化路径
        path = Path(filepath)
        # 转换为绝对路径
        if not path.is_absolute():
            # 相对于当前工作目录
            path = Path.cwd() / path
        # 如果路径不在项目根目录下，跳过命名审计
        try:
            if not path.is_relative_to(self.project_root):
                return AuditResult(is_valid=True, error_msg="", layer=self.layer)
        except (AttributeError, ValueError):
            # self.project_root 可能未设置，或路径无法比较
            pass
        # 计算相对于项目根目录的路径
        rel_path = path.relative_to(self.project_root)
        # 检查路径中的每个目录组件（相对路径）
        for part in rel_path.parts:
            if "_" in part:
                # 检查是否为文件扩展名部分（忽略）
                # 如果是文件，且扩展名为.md，则下划线不允许
                if part.endswith(".md"):
                    # 这是文件，不是目录
                    # 我们会在文件检查中处理
                    continue
                # 目录名包含下划线
                error_msg = f"目录名包含下划线: {part}"
                return AuditResult(is_valid=False, error_msg=error_msg, layer=self.layer)
        # 检查文件是否为.md文件
        if path.suffix.lower() == ".md":
            stem = path.stem
            # 判断是否在项目根目录下且没有子目录
            is_root_md = len(rel_path.parts) == 1
            # 规则2: 根目录下的文件应大写
            if is_root_md:
                if not stem.isupper():
                    error_msg = f"根目录下的Markdown文件应全大写: {stem}"
                    return AuditResult(is_valid=False, error_msg=error_msg, layer=self.layer)
                # 根目录全大写文件允许下划线（如 IMPLEMENTATION_PLAN.md）
                # 跳过下划线检查
            else:
                # 非根目录 .md 文件禁止下划线
                if "_" in stem:
                    error_msg = f"Markdown文件名包含下划线: {stem}"
                    return AuditResult(is_valid=False, error_msg=error_msg, layer=self.layer)
        # 其他检查（未来可扩展）
        return AuditResult(is_valid=True, error_msg="", layer=self.layer)

    def audit(self, payload: str | None = None, file_path: str | None = None) -> AuditResult:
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
            # 首先进行文件命名审计
            naming_result = self.audit_file_naming(file_path)
            if not naming_result.is_valid:
                return naming_result
            try:
                with open(file_path, encoding="utf-8") as f:
                    content = f.read()
                # 根据文件扩展名推断语言
                language = self._infer_language_from_extension(file_path)
                if language is None:
                    return AuditResult(
                        is_valid=False,
                        error_msg=f"不支持的文件扩展名: {os.path.splitext(file_path)[1].lower()}",
                        layer=self.layer,
                    )
            except OSError as e:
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

    def _infer_language_from_extension(self, file_path: str) -> str | None:
        """根据文件扩展名推断语言"""
        ext = os.path.splitext(file_path)[1].lower()
        mapping = {
            ".py": "python",
            ".json": "json",
            ".yaml": "yaml",
            ".yml": "yaml",
        }
        return mapping.get(ext)

    def _detect_language(self, content: str) -> str | None:
        """尝试通过启发式方法检测语言"""
        content = content.strip()
        if not content:
            return None

        if content.startswith("{") or content.startswith("["):
            return "json"

        # 尝试Python：检查常见关键字
        python_keywords = ["def ", "class ", "import ", "from ", "_log.info(", "if __name__"]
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
        except (SyntaxError, json.JSONDecodeError, yaml.YAMLError, ValueError) as e:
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
        # 测试文件命名审计
        test_paths = [
            "README.md",  # 应该通过（大写）
            "docs/guide.md",  # 应该通过（无下划线）
        ]
        for test_path in test_paths:
            result = self.audit_file_naming(test_path)
            if not result.is_valid:
                return False
        return True


# 全局单例实例
Auditor = SyntaxAuditor()

if __name__ == "__main__":
    # 事前自审：是否遵守了静态分析原则？是的，没有使用exec/eval。
    _log.info("🧪 语法审计器自测开始...")

    auditor = SyntaxAuditor()

    # 测试有效用例
    valid_python = "_log.info('hello')"
    result = auditor.audit(payload=valid_python)
    _log.info("Python有效测试: {result}")

    valid_json = '{"key": "value"}'
    result = auditor.audit(payload=valid_json)
    _log.info("JSON有效测试: {result}")

    valid_yaml = "key: value"
    result = auditor.audit(payload=valid_yaml)
    _log.info("YAML有效测试: {result}")

    # 测试无效用例
    invalid_python = "_log.info('hello'"
    result = auditor.audit(payload=invalid_python)
    _log.info("Python无效测试: {result}")

    invalid_json = '{"key": "value"}'
    result = auditor.audit(payload=invalid_json)
    _log.info("JSON无效测试: {result}")

    invalid_yaml = ": invalid"
    result = auditor.audit(payload=invalid_yaml)
    _log.info("YAML无效测试: {result}")

    # 测试文件路径
    import tempfile

    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
        f.write('{"test": 123}')
        f.flush()
        result = auditor.audit(file_path=f.name)
        _log.info("文件路径测试: {result}")
        os.unlink(f.name)

    # 测试文件命名审计
    _log.info("\n📁 文件命名审计测试:")
    test_cases = [
        ("README.md", True),
        ("readme.md", False),  # 小写
        ("IMPLEMENTATION_PLAN.md", True),  # 允许下划线？根据规范，根系骨架文档允许下划线
        ("docs/guide.md", True),
        ("docs/guide_with_underscore.md", False),
        ("task/20260302-architecture-evolution.md", True),
        ("task/20260302_architecture_evolution.md", False),  # 下划线
        ("directory_with_underscore/file.md", False),  # 目录包含下划线
    ]
    for path, expected in test_cases:
        result = auditor.audit_file_naming(path)
        status = "✅" if result.is_valid == expected else "❌"
        _log.info("{status} {path}: valid={result.is_valid}, expected={expected}")

    _log.info("✅ 语法审计器自测完成。")
