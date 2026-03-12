#!/usr/bin/env python3
"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for code_quality_hook.py'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Code Quality Hook ≡ Module
# 内涵 ≝ {Code, Quality, Hook}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, CodeQualityHook)}
# 功能 ⊢ {Code_Quality, Quality_Hook, Hook_Init}
# =============================================================================


"""
Pre-commit hook for basic code quality checks.
Ensures files don't have basic issues.
"""

import re
import sys
from pathlib import Path

import click


def check_file(file_path: Path) -> list[str]:
    """Check a Python file for quality issues."""
    try:
        content = file_path.read_text(encoding="utf-8")
    except Exception:  # noqa: BLE001
        return []

    issues = []

    # Check 1: No TODO comments in committed code (warning only)
    todo_matches = re.finditer(r"TODO|FIXME|XXX", content, re.IGNORECASE)
    for match in todo_matches:
        lineno = content[: match.start()].count("\n") + 1
        issues.append(f"Line {lineno}: Found TODO/FIXME comment (warning only)")

    # Check 2: No print() statements (except in test files and __main__)
    if "test" not in file_path.name and "tests" not in str(file_path.parent):
        print_matches = re.finditer(r"\bprint\s*\(", content)
        for match in print_matches:
            lineno = content[: match.start()].count("\n") + 1
            # Allow print in __main__ blocks
            if not re.search(r'if __name__\s*==\s*["\']__main__["\']', content[: match.start()]):
                issues.append(f"Line {lineno}: Found print() statement (use logging instead)")

    # Check 3: File has newline at end
    if content and not content.endswith("\n"):
        issues.append("File missing newline at end")

    return issues


def main():
    """Run pre-commit check."""
    click.echo("🔍 Checking code quality...")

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
        for issue in issues:
            all_issues.append((str(py_file.relative_to(root)), issue))

    # Only warn, don't fail (since these are just warnings)
    if all_issues:
        click.echo(f"\n⚠️  Found {len(all_issues)} code quality warnings:")
        for file_path, issue in all_issues[:20]:  # Show first 20
            click.echo(f"  • {file_path}")
            click.echo(f"    {issue}")
        if len(all_issues) > 20:
            click.echo(f"  ... and {len(all_issues) - 20} more")
        click.echo("\n💡 Tip: Use ruff and mypy for more comprehensive checks")
        click.echo("ℹ️  These are warnings only, commit will proceed")
        sys.exit(0)
    else:
        click.echo(f"✅ All {len(py_files)} Python files pass quality checks")
        sys.exit(0)


if __name__ == "__main__":
    main()
