#!/usr/bin/env python3
"""
check_import_topology.py — B-OS Layer Topology Checker (TD-023)

Scans nucleus/ files for reverse-layer imports:
  - `from organs.` or `import organs.` inside nucleus/ files

Architecture contract (single direction):
  organs/D-* → nucleus/Z-Microkernel → nucleus/Z-Core → nucleus/Z-Spore

Any import of the `organs` package from within `nucleus` is a layer violation.

Usage:
    python3 bin/check_import_topology.py

Exit code:
    0  — no violations found
    1  — one or more violations detected
"""
from __future__ import annotations

import ast
import sys
from pathlib import Path

import click

# ── Configuration ─────────────────────────────────────────────────────────────

REPO_ROOT = Path(__file__).parent.parent
NUCLEUS_DIR = REPO_ROOT / "nucleus"

# Patterns that indicate a reverse-layer import
FORBIDDEN_PREFIXES = (
    "organs.",   # from organs.D_Execution.organs.xxx import ...
    "organs",    # import organs (bare)
)


def _is_reverse_import(node: ast.stmt) -> tuple[bool, str]:
    """Return (is_violation, import_spec) for an AST import node."""
    if isinstance(node, ast.ImportFrom):
        module = node.module or ""
        if module == "organs" or module.startswith("organs."):
            names = ", ".join(a.name for a in node.names)
            return True, f"from {module} import {names}"
    elif isinstance(node, ast.Import):
        for alias in node.names:
            if alias.name == "organs" or alias.name.startswith("organs."):
                return True, f"import {alias.name}"
    return False, ""


def scan_file(path: Path) -> list[tuple[int, str]]:
    """Return list of (lineno, import_spec) for all reverse-layer imports."""
    violations: list[tuple[int, str]] = []
    try:
        source = path.read_text(encoding="utf-8", errors="replace")
        tree = ast.parse(source, filename=str(path))
    except (SyntaxError, OSError, FileNotFoundError):
        # Skip files that can't be parsed or are broken symlinks
        return violations

    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            is_viol, spec = _is_reverse_import(node)
            if is_viol:
                violations.append((node.lineno, spec))

    return violations


def main() -> int:
    total_violations = 0
    scanned = 0

    for py_file in sorted(NUCLEUS_DIR.rglob("*.py")):
        # Skip test files, cache, and backup files
        parts = py_file.parts
        if any(p in ("__pycache__", ".git") for p in parts):
            continue
        if py_file.suffix == ".bak":
            continue

        rel = py_file.relative_to(REPO_ROOT)
        violations = scan_file(py_file)
        scanned += 1

        if violations:
            for lineno, spec in violations:
                click.echo(f"VIOLATION  {rel}:{lineno}  {spec}")
                total_violations += 1

    click.echo(f"\n{'─' * 60}")
    click.echo(f"Scanned {scanned} nucleus/ files.")

    if total_violations:
        click.echo(f"Found {total_violations} reverse-layer import violation(s). ❌")
        click.echo("Fix: move shared interfaces to nucleus/ or use dependency injection.")
        return 1
    else:
        click.echo("No reverse-layer import violations found. ✅")
        return 0


if __name__ == "__main__":
    sys.exit(main())
