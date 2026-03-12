#!/usr/bin/env python3
"""
check_import_topology.py — B-OS Layer Topology Checker (TD-023)

Scans nucleus/ files for reverse-layer imports:
  - `from organs.` or `import organs.` inside nucleus/ files

Architecture contract (single direction):
  organs/D-* → nucleus/Z-Microkernel → nucleus/Z-Core → nucleus/Z-Spore

Any import of the `organs` package from within `nucleus` is a layer violation.

Usage:
    python3 bin/check_import_topology.py           # nucleus→organs check only
    python3 bin/check_import_topology.py --full    # all checks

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

# Intra-nucleus layer ordering rules:
#   Z-Spore must not import Z-Microkernel
#   Z-Microkernel must not import Z-Core directly
INTRA_NUCLEUS_RULES: list[tuple[str, tuple[str, ...]]] = [
    (
        "Z-Spore",
        ("nucleus.Z_Microkernel", "nucleus.Z-Microkernel"),
    ),
    (
        "Z-Microkernel",
        ("nucleus.Z_Core", "nucleus.Z-Core"),
    ),
]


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


def check_intra_nucleus_layer_ordering(violations: list[str]) -> None:
    """Check intra-nucleus layer ordering.

    Z-Spore must not import Z-Microkernel.
    Z-Microkernel must not import Z-Core directly.
    """
    for layer_name, forbidden_modules in INTRA_NUCLEUS_RULES:
        layer_dir = NUCLEUS_DIR / layer_name
        if not layer_dir.is_dir():
            continue
        for py_file in layer_dir.rglob("*.py"):
            if "__pycache__" in str(py_file):
                continue
            try:
                tree = ast.parse(py_file.read_text(encoding="utf-8", errors="replace"))
            except (SyntaxError, OSError):
                continue
            rel = py_file.relative_to(REPO_ROOT)
            for node in ast.walk(tree):
                if isinstance(node, (ast.Import, ast.ImportFrom)):
                    module = getattr(node, "module", "") or ""
                    for alias in getattr(node, "names", []):
                        full = module or alias.name
                        if any(full == m or full.startswith(m + ".") for m in forbidden_modules):
                            violations.append(
                                f"INTRA-NUCLEUS VIOLATION  {rel}:{node.lineno}"
                                f"  {layer_name} imports forbidden layer: {full}"
                            )


def check_organ_cross_imports(violations: list[str]) -> None:
    """Check that organs do not import from other organs directly.

    Every organ/D-* must route cross-organ communication via bos:// or
    nucleus routing — never via direct Python imports of a sibling organ.
    """
    organs_dir = REPO_ROOT / "organs"
    if not organs_dir.is_dir():
        return

    organ_dirs = [d for d in organs_dir.iterdir() if d.is_dir() and d.name.startswith("D-")]
    for organ in organ_dirs:
        organ_name = organ.name.replace("-", "_")
        for py_file in organ.rglob("*.py"):
            if "__pycache__" in str(py_file):
                continue
            try:
                tree = ast.parse(py_file.read_text(encoding="utf-8", errors="replace"))
            except (SyntaxError, OSError):
                continue
            rel = py_file.relative_to(REPO_ROOT)
            for node in ast.walk(tree):
                if isinstance(node, (ast.Import, ast.ImportFrom)):
                    module = getattr(node, "module", "") or ""
                    for alias in getattr(node, "names", []):
                        full = module or alias.name
                        if full.startswith("organs.") and f"organs.{organ_name}" not in full:
                            violations.append(
                                f"CROSS-ORGAN VIOLATION  {rel}:{node.lineno}"
                                f"  cross-organ import: {full}"
                            )


def main() -> int:
    full = "--full" in sys.argv

    total_violations = 0
    scanned = 0

    # ── Core check: nucleus must not import organs ────────────────────────────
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
    else:
        click.echo("No reverse-layer import violations found. ✅")

    if not full:
        return 1 if total_violations else 0

    # ── Extended checks (--full) ───────────────────────────────────────────────
    extended_violations: list[str] = []

    check_intra_nucleus_layer_ordering(extended_violations)
    check_organ_cross_imports(extended_violations)

    click.echo(f"\n{'─' * 60}")
    click.echo("Extended topology checks (--full):")

    if extended_violations:
        for v in extended_violations:
            click.echo(v)
        click.echo(f"\nFound {len(extended_violations)} extended violation(s). ❌")
        return 1

    click.echo("No intra-nucleus layer violations found. ✅")
    click.echo("No cross-organ import violations found. ✅")
    return 1 if total_violations else 0


if __name__ == "__main__":
    sys.exit(main())
