from __future__ import annotations

"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: Z-Microkernel
Summary: 'SecuritySanitizer: AST-based static analysis to prevent ACE during hot-reloads.'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Security Sanitizer ≡ Module
# 内涵 ≝ {Security, Sanitizer}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, SecuritySanitizer)}
# 功能 ⊢ {Security_Sanitizer, Init_Security, Validate_Sanitizer}
# =============================================================================



import ast
import logging
from typing import Any

_log = logging.getLogger(__name__)

class SecuritySanitizer(ast.NodeVisitor):
    """
    [TRK-032] 安全消毒器 (SecuritySanitizer)
    利用 AST 静态分析，在热加载前拦截危险代码。
    """

    FORBIDDEN_CALLS = {"eval", "exec", "compile", "breakpoint"}
    FORBIDDEN_MODULES = {"subprocess", "shutil", "socket", "pty", "bdb"}
    FORBIDDEN_ATTRIBUTES = {"os.system", "os.popen", "os.spawn", "os.fork"}

    def __init__(self):
        self.errors: list[str] = []

    def visit_Call(self, node: ast.Call) -> Any:
        """检查函数调用。"""
        # 1. 检查直接调用 (如 eval())
        if isinstance(node.func, ast.Name):
            if node.func.id in self.FORBIDDEN_CALLS:
                self.errors.append(f"Forbidden function call: {node.func.id}")

        # 2. 检查属性调用 (如 os.system())
        elif isinstance(node.func, ast.Attribute):
            full_attr = self._get_attribute_name(node.func)
            # 检查是否以任何禁用项结尾，处理 os.path.os.system 等情况
            if any(full_attr.endswith(forbidden) for forbidden in self.FORBIDDEN_ATTRIBUTES):
                self.errors.append(f"Forbidden attribute call: {full_attr}")

        self.generic_visit(node)

    def visit_Import(self, node: ast.Import) -> Any:
        """检查 import 语句。"""
        for alias in node.names:
            if alias.name in self.FORBIDDEN_MODULES:
                self.errors.append(f"Forbidden module import: {alias.name}")
        self.generic_visit(node)

    def visit_ImportFrom(self, node: ast.ImportFrom) -> Any:
        """检查 from ... import ... 语句。"""
        if node.module in self.FORBIDDEN_MODULES:
            self.errors.append(f"Forbidden module import: {node.module}")
        self.generic_visit(node)

    def _get_attribute_name(self, node: ast.Attribute) -> str:
        """递归获取完整的属性路径。"""
        if isinstance(node.value, ast.Name):
            return f"{node.value.id}.{node.attr}"
        elif isinstance(node.value, ast.Attribute):
            return f"{self._get_attribute_name(node.value)}.{node.attr}"
        return node.attr

    def analyze(self, source_code: str) -> bool:
        """快速布尔分析。"""
        res, _ = self.analyze_with_reason(source_code)
        return res

    def analyze_with_reason(self, source_code: str) -> tuple[bool, str]:
        """深度分析并返回原因。"""
        self.errors = []
        try:
            tree = ast.parse(source_code)
            self.visit(tree)

            if self.errors:
                reason = "; ".join(self.errors)
                _log.warning("🛑 [SecuritySanitizer] Violation found: %s", reason)
                return False, reason

            return True, ""
        except SyntaxError as e:
            return False, f"Syntax Error: {e}"
        except Exception as e:  # noqa: BLE001
            return False, f"Analysis Error: {e}"
