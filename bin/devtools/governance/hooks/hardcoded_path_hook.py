#!/usr/bin/env python3
"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for hardcoded_path_hook.py'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Hardcoded Path Hook ≡ Module
# 内涵 ≝ {Hardcoded, Path, Hook}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, HardcodedPathHook)}
# 功能 ⊢ {Hardcoded_Path, Path_Hook, Hook_Init}
# =============================================================================


"""
Pre-commit hook for hardcoded path detection.
Scans Python files for absolute paths.
"""

import ast
import re
import sys
from pathlib import Path

import click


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


def check_file(file_path: Path) -> list[tuple[int, str]]:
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


def main():
    """Run pre-commit check."""
    click.echo("🔍 Checking for hardcoded paths...")

    # Find all Python files
    root = Path(".")
    py_files = list(root.rglob("*.py"))
    py_files = [f for f in py_files if not any(p.startswith(".") for p in f.parts)]

    all_issues = []
    for py_file in py_files:
        # Skip test files and hook files
        if "test" in py_file.name or py_file.parent.name == "tests":
            continue
        if "hooks" in str(py_file):
            continue

        issues = check_file(py_file)
        for lineno, path in issues:
            all_issues.append((str(py_file.relative_to(root)), lineno, path))

    # Report results
    if all_issues:
        click.echo(f"\n❌ Found {len(all_issues)} hardcoded paths:")
        for file_path, lineno, path in all_issues[:10]:  # Show first 10
            click.echo(f"  • {file_path}:{lineno}")
            click.echo(f"    {path}")
        if len(all_issues) > 10:
            click.echo(f"  ... and {len(all_issues) - 10} more")
        click.echo("\n💡 Tip: Use environment variables instead of hardcoded paths")
        sys.exit(1)
    else:
        click.echo(f"✅ No hardcoded paths found in {len(py_files)} Python files")
        sys.exit(0)


if __name__ == "__main__":
    main()
