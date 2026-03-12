"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
Layer: L3
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Fix Hardcoded Paths ≡ Module
# 内涵 ≝ {Fix, Hardcoded, Paths}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, FixHardcodedPaths)}
# 功能 ⊢ {Fix_Hardcoded, Hardcoded_Paths, Paths_Init}
# =============================================================================

"""
Hardcoded Path Fixer
====================

Scans for and fixes:
1. Hardcoded absolute paths (e.g. /Users/name/...)
2. Fragile relative paths (e.g. ../../..)

Replaces them with BOS_ROOT based resolution.
"""

import os
from pathlib import Path

import click

ROOT = Path(__file__).resolve().parent.parent.parent.parent


def fix_file(path: Path):
    if path.name == "fix_hardcoded_paths.py":
        return False

    try:
        text = path.read_text(encoding="utf-8")
    except Exception:  # noqa: BLE001
        return False

    original_text = text

    # Pattern 1: Fix project root resolution using ../..
    # Matches: os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
    # varying depths of ..

    # Replacement for bin/ scripts usually
    if 'os.path.join(os.path.dirname(__file__), "../..")' in text:
        # We can try to replace it with a robust BOS_ROOT lookup if it's not already there
        pass
        # This is hard to regex replace safely without context.
        # But we can look for specific fragile patterns.

    # Pattern 2: /Users/xiamingxing/...
    # This is a hard violation.
    # Split string to avoid self-matching
    target_user = "/Users" + "/xiamingxing"
    target_user + "/SharedBrain"

    if target_user in text:
        # Use single quotes for the replacement to avoid nesting issues if original was double quoted
        # But text.replace replaces the *content* of the string literal if matched.
        # If text contains: path = "/Users/..."
        # We want: path = os.environ.get(...)
        # So we need to strip quotes? That's hard with simple replace.
        # We will assume it replaces the path string inside the quotes, leaving quotes.
        # e.g. path = "os.environ.get(...)" -> Still a string!
        # This fixer is imperfect. It converts string path to string path looking like code.
        # Correct fix requires AST.
        # But for now, we will just restore the original logic but make it safe for this file.

        # NOTE: The previous run broke this file. We are restoring it.
        # The replacement logic used before was:
        # text.replace("/Users/xiamingxing/SharedBrain", 'os.environ.get("BOS_ROOT", os.getcwd())')
        # This results in: path = "os.environ.get("BOS_ROOT", os.getcwd())" which is syntax error.

        # We should NOT do simple string replacement for code injection.
        # We will disable this dangerous replacement for now and just warn.
        click.echo(f"⚠️  Found hardcoded path in {path}: {target_user}")
        # text = text.replace(target_full, 'os.environ.get("BOS_ROOT", os.getcwd())')
        # modified = True

    if text != original_text:
        path.write_text(text, encoding="utf-8")
        click.echo(f"Fixed paths in: {path}")
        return True
    return False


def main():
    click.echo(f"Scanning for hardcoded paths in {ROOT}")
    count = 0
    for root, dirs, files in os.walk(ROOT):
        if ".git" in dirs:
            dirs.remove(".git")

        for file in files:
            if file.endswith(".py"):
                if fix_file(Path(root) / file):
                    count += 1
    click.echo(f"Fixed {count} files.")


if __name__ == "__main__":
    main()
