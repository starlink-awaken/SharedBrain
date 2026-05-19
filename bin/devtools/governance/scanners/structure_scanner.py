from __future__ import annotations

"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for structure_scanner.py'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Structure Scanner ≡ Scanner
# 内涵 ≝ {Structure, Scanner}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, StructureScanner)}
# 功能 ⊢ {Structure_Scanner, Init_Structure, Validate_Scanner}
# =============================================================================


"""
Structure Scanner
----------------
Enforces Z-Spore directory structure and naming conventions.

Rules:
1. Root Directory Sanctity: No forbidden directories in root.
2. Naming Convention: kebab-case for directories and non-python files in docs/.
3. No Lonely Nesting: Warns about deep nesting with single files.

Author: Old Wang
"""

import os
import re
import sys
from pathlib import Path

import click

# Configuration
ROOT_ALLOWLIST = {
    "nucleus",
    "bin",
    "docs",
    "tests",
    "conductor",
    "demos",
    "organs",
    ".git",
    ".github",
    ".idea",
    ".vscode",
    "__pycache__",
    ".ai",
    "venv",
    ".venv",
}

ROOT_BLOCKLIST = {"scripts", "configs", "bos", "MEMORY", "tmp", "temp", "build", "dist"}

# Regex for kebab-case (allows lowercase, numbers, hyphens)
# Also allow standard files like README.md, LICENSE, Makefile
KEBAB_CASE_REGEX = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*(\.[a-z0-9]+)*$")
STANDARD_EXCEPTIONS = {
    "README.md",
    "LICENSE",
    "Makefile",
    "Dockerfile",
    "CONTRIBUTING.md",
    "CODE_OF_CONDUCT.md",
    "SECURITY.md",
    "pyproject.toml",
    "requirements.txt",
    "requirements-dev.txt",
    ".gitignore",
    ".dockerignore",
    ".pre-commit-config.yaml",
}


def scan_root_sanctity(root_path: Path) -> list[str]:
    """Check for forbidden directories in root."""
    violations = []
    for item in root_path.iterdir():
        if item.is_dir():
            if item.name in ROOT_BLOCKLIST:
                violations.append(f"[ROOT_POLLUTION] Forbidden directory found: {item.name}")
            elif item.name not in ROOT_ALLOWLIST and not item.name.startswith("."):
                # Warning for unknown directories, but not strict error unless in blocklist
                # We interpret strictness as "Blocklist is fatal, others are suspicious"
                pass
    return violations


def scan_naming_conventions(root_path: Path) -> list[str]:
    """Check naming conventions in docs/ and other key areas."""
    violations = []
    docs_path = root_path / "docs"

    if not docs_path.exists():
        return []

    for root, dirs, files in os.walk(docs_path):
        rel_root = Path(root).relative_to(root_path)

        # Check directory names
        for d in dirs:
            if d.startswith("."):
                continue
            if not KEBAB_CASE_REGEX.match(d):
                violations.append(
                    f"[NAMING] Invalid directory name: {rel_root / d} (Use kebab-case)"
                )

        # Check file names
        for f in files:
            if f.startswith("."):
                continue
            if f in STANDARD_EXCEPTIONS:
                continue

            # Allow image assets to have underscores if needed, but prefer kebab
            if f.endswith((".png", ".jpg", ".jpeg", ".gif")):
                continue

            if not KEBAB_CASE_REGEX.match(f):
                violations.append(f"[NAMING] Invalid file name: {rel_root / f} (Use kebab-case)")

    return violations


def scan_lonely_nesting(root_path: Path) -> list[str]:
    """Check for directories that contain only 1 directory (useless nesting)."""
    violations = []
    # Only scan docs for now
    start_path = root_path / "docs"

    if not start_path.exists():
        return []

    for root, dirs, files in os.walk(start_path):
        if len(dirs) == 1 and len(files) == 0:
            # Check if the child directory is also a singleton?
            # Simple heuristic: Folder with 0 files and 1 folder is suspicious
            child = dirs[0]
            rel_path = Path(root).relative_to(root_path)
            violations.append(f"[NESTING] Useless nesting detected: {rel_path} -> {child}")

    return violations


def main():
    root_path = Path(os.getcwd())
    click.echo(f"🔍 Scanning structure in: {root_path}")

    errors = []
    errors.extend(scan_root_sanctity(root_path))
    errors.extend(scan_naming_conventions(root_path))
    # Nesting is a warning for now
    warnings = scan_lonely_nesting(root_path)

    click.echo("\n📋 Scan Results:")

    if warnings:
        click.echo("\n⚠️  Warnings (Clean these up later):")
        for w in warnings:
            click.echo(f"  {w}")

    if errors:
        click.echo("\n❌ Errors (MUST FIX):")
        for e in errors:
            click.echo(f"  {e}")
        click.echo(f"\nFAILURE: Found {len(errors)} structural violations.")
        sys.exit(1)

    click.echo("\n✅ Structure Clean. Z-Spore Approved.")
    sys.exit(0)


if __name__ == "__main__":
    main()
