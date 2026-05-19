from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
Layer: L3
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Scan Naming Conventions ≡ Module
# 内涵 ≝ {Scan, Naming, Conventions}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, ScanNamingConventions)}
# 功能 ⊢ {Scan_Naming, Naming_Conventions, Conventions_Init}
# =============================================================================

"""
Naming Convention Scanner
=========================

Scans the project for file and directory naming violations based on
docs/50-reference/standards/01-naming-convention.md.

Rules:
- Directories: kebab-case (e.g., my-dir)
  - Exceptions: Z-Core, D-Execution, .hidden
- Python Files: snake_case (e.g., my_module.py)
- Other Files: kebab-case (e.g., my-file.md)
  - Exceptions: README.md, LICENSE, Makefile, Dockerfile
"""

import os
import re
import sys
from pathlib import Path

import click

# Patterns
KEBAB_CASE_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
SNAKE_CASE_RE = re.compile(r"^[a-z_][a-z0-9_]*$")
CORE_ORGAN_RE = re.compile(r"^[A-Z]-[A-Z][a-zA-Z0-9]+$")  # Z-Core, D-Memory

# Whitelists
ALLOWED_FILENAMES = {
    "README.md",
    "LICENSE",
    "Makefile",
    "Dockerfile",
    "CODEOWNERS",
    ".gitignore",
    ".dockerignore",
    ".env",
    ".env.example",
    "pyproject.toml",
    "requirements.txt",
    "setup.py",
    "AUTHORS",
    "CONTRIBUTING.md",
    "CHANGELOG.md",
    "SECURITY.md",
    "CODE_OF_CONDUCT.md",
}

IGNORED_DIRS = {
    ".git",
    ".github",
    ".vscode",
    ".idea",
    "__pycache__",
    "venv",
    ".venv",
    "node_modules",
    "dist",
    "build",
    "egg-info",
    ".sisyphus",
    "output",
    "refactor",
}

# Allow migration files like 001_init.py
MIGRATION_RE = re.compile(r"^\d+_[a-z0-9_]+$")

ROOT = Path(os.environ.get("BOS_ROOT", os.getcwd()))


def check_directory(path: Path) -> list[str]:
    violations = []
    name = path.name

    if name in IGNORED_DIRS:
        return []

    if name.startswith("."):
        return []  # Allow hidden dirs

    if KEBAB_CASE_RE.match(name):
        return []

    if CORE_ORGAN_RE.match(name):
        return []

    # Check for specific L0-Genome style (L0-Genome, R0-Rule)
    if re.match(r"^[LR]\d+-[A-Z][a-zA-Z0-9]+$", name):
        return []

    violations.append(
        f"[DIR] {path.relative_to(ROOT)}: '{name}' does not match kebab-case or core/organ patterns"
    )
    return violations


def check_file(path: Path) -> list[str]:
    violations = []
    name = path.name
    stem = path.stem
    ext = path.suffix

    if name in ALLOWED_FILENAMES:
        return []

    if name.startswith("."):
        return []

    if ext == ".py":
        if name in ["__init__.py", "__main__.py"]:
            return []
        if MIGRATION_RE.match(stem):
            return []
        if not SNAKE_CASE_RE.match(stem):
            violations.append(f"[PY]  {path.relative_to(ROOT)}: '{name}' should be snake_case")
    else:
        # Docs and others should be kebab-case
        # Note: Some existing docs use snake_case or mixed. We flag them.
        # Check if the stem (filename without extension) is kebab-case
        if not KEBAB_CASE_RE.match(stem):
            # Relaxed check for versioned files like 20260302-something.md
            # They match kebab-case if we treat numbers as words
            violations.append(f"[FILE] {path.relative_to(ROOT)}: '{name}' should be kebab-case")

    return violations


def main():
    click.echo(f"Scanning {ROOT} for naming violations...")
    all_violations = []

    for root, dirs, files in os.walk(ROOT):
        # Prune ignored dirs
        dirs[:] = [d for d in dirs if d not in IGNORED_DIRS]

        root_path = Path(root)

        # Check current directory name (skip root itself)
        if root_path != ROOT:
            all_violations.extend(check_directory(root_path))

        for file in files:
            file_path = root_path / file
            all_violations.extend(check_file(file_path))

    if all_violations:
        click.echo(f"\nFound {len(all_violations)} naming violations:")
        # Sort by type then path
        for v in sorted(all_violations):
            click.echo(v)
        sys.exit(1)
    else:
        click.echo("\nNo naming violations found. Great job!")
        sys.exit(0)


if __name__ == "__main__":
    main()
