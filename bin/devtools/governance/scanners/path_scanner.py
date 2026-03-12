#!/usr/bin/env python3
"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Builder'
Layer: L2-Immunity
Constraint: "[!!] Path scanner - modification requires architecture review"
Summary: Scanner for hardcoded paths in Python files
Tags:
- governance
- scanner
- path
- security
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Path Scanner ≡ Scanner
# 内涵 ≝ {Path, Scanner}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, PathScanner)}
# 功能 ⊢ {Path_Scanner, Init_Path, Validate_Scanner}
# =============================================================================


from __future__ import annotations

import ast
import re
import uuid
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from . import ScanContext

from . import BaseScanner, Issue


class HardcodedPathChecker(ast.NodeVisitor):
    """AST visitor to detect hardcoded paths."""

    def __init__(self):
        self.issues = []
        # Patterns for hardcoded paths
        self.patterns = [
            r'^(["\'])(/Users/|/home/|/Volumes/|/tmp/|/var/)',
            r'^(["\'])([A-Za-z]:\\)',
            r'^(["\'])(\.\./|\./)',
        ]
        self.compiled_patterns = [re.compile(p) for p in self.patterns]

    def check_string(self, s: str, lineno: int):
        """Check if string is a hardcoded path."""
        for pattern in self.compiled_patterns:
            if pattern.match(s):
                # Filter out false positives
                if not any(
                    excluded in s
                    for excluded in [
                        "file://",
                        "http://",
                        "https://",
                        "__pycache__",
                        ".venv",
                        "virtualenv",
                        ".tox",
                        ".mypy_cache",
                    ]
                ):
                    self.issues.append((lineno, s))

    def visit_Str(self, node):
        """Visit string nodes."""
        self.check_string(node.s, node.lineno)
        self.generic_visit(node)

    def visit_Constant(self, node):
        """Visit constant nodes (Python 3.8+)."""
        if isinstance(node.value, str):
            self.check_string(node.value, node.lineno)
        self.generic_visit(node)


class PathScanner(BaseScanner):
    """Scanner for hardcoded paths in Python files."""

    def __init__(self):
        super().__init__(name="path_scanner")

    def _do_scan(self, context: ScanContext) -> list[Issue]:
        """Scan for hardcoded paths."""
        issues = []

        # Determine files to scan
        files = self._get_files_to_scan(context)

        if not files:
            return issues

        # Check each file
        for py_file in files:
            file_path = Path(py_file)
            file_issues = self._check_file(file_path)

            for lineno, path in file_issues:
                issues.append(
                    Issue(
                        id=str(uuid.uuid4()),
                        scanner="",
                        type="hardcoded_path",
                        severity=self._determine_severity(path),
                        file_path=str(file_path.relative_to(Path.cwd())),
                        line_number=lineno,
                        description=f"Hardcoded path detected: {path[:100]}",
                        suggestion="Use environment variables or configuration files instead of hardcoded paths",
                        context={"path": path},
                    )
                )

        return issues

    def _get_files_to_scan(self, context: ScanContext) -> list[Path]:
        """Get list of files to scan."""
        if context.changed_files:
            # Only scan changed files that are Python files
            return [Path(f) for f in context.changed_files if f.endswith(".py")]

        # Scan all Python files
        root = Path.cwd()
        py_files = list(root.rglob("*.py"))
        py_files = [f for f in py_files if not any(p.startswith(".") for p in f.parts)]

        # Skip test files and hook files
        py_files = [
            f
            for f in py_files
            if "test" not in f.name and f.parent.name != "tests" and "hooks" not in str(f)
        ]

        return py_files

    def _check_file(self, file_path: Path) -> list[tuple[int, str]]:
        """Check a Python file for hardcoded paths."""
        try:
            content = file_path.read_text(encoding="utf-8")
        except Exception:  # noqa: BLE001
            return []

        try:
            tree = ast.parse(content)
        except SyntaxError:
            return []

        checker = HardcodedPathChecker()
        checker.visit(tree)
        return checker.issues

    def _determine_severity(self, path: str) -> str:
        """Determine severity based on path type."""
        # System paths are high severity
        if any(prefix in path for prefix in ["/Users/", "/home/", "/Volumes/", "/tmp/", "/var/"]):
            return "high"
        # Windows paths are medium severity
        if re.match(r'^(["\'])([A-Za-z]:\\)', path):
            return "medium"
        # Relative paths are low severity
        if any(prefix in path for prefix in ["../", "./"]):
            return "low"
        return "medium"
