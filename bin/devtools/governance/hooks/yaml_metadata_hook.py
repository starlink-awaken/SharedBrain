from __future__ import annotations

#!/usr/bin/env python3
"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for yaml_metadata_hook.py'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Yaml Metadata Hook ≡ Module
# 内涵 ≝ {Yaml, Metadata, Hook}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, YamlMetadataHook)}
# 功能 ⊢ {Yaml_Metadata, Metadata_Hook, Hook_Init}
# =============================================================================


"""
Pre-commit hook for YAML metadata validation.
Checks all .md files for complete YAML frontmatter.
"""

import re
import sys
from pathlib import Path

import click

# Required fields for different file types
REQUIRED_FIELDS = {
    "organs": ["Type", "Status", "Version", "Owner", "Layer", "Constraint", "Summary", "Tags"],
    "zcore": ["Type", "Status", "Version", "Owner", "Layer", "Constraint", "Summary", "Tags"],
    "docs": ["Type", "Status"],
}


def check_yaml_frontmatter(file_path: Path) -> tuple[bool, list[str]]:
    """Check if file has valid YAML frontmatter."""
    try:
        content = file_path.read_text(encoding="utf-8")
    except OSError as e:
        return False, [f"Failed to read: {e}"]

    # Check for YAML frontmatter
    frontmatter_match = re.match(r"^---\n(.*?)\n---", content, re.DOTALL)
    if not frontmatter_match:
        return False, ["Missing YAML frontmatter"]

    # Parse fields
    frontmatter = frontmatter_match.group(1)
    fields = re.findall(r"^(\w+):", frontmatter, re.MULTILINE)

    # Determine required fields based on path
    path_str = str(file_path)
    if "/organs/" in path_str:
        required = REQUIRED_FIELDS.get("organs", REQUIRED_FIELDS["docs"])
    elif "/Z-Core/" in path_str:
        required = REQUIRED_FIELDS.get("zcore", REQUIRED_FIELDS["docs"])
    else:
        required = REQUIRED_FIELDS.get("docs", REQUIRED_FIELDS["docs"])

    # Check for missing fields
    missing = [f for f in required if f not in fields]
    if missing:
        return False, [f"Missing fields: {', '.join(missing)}"]

    return True, []


def should_check_file(file_path: Path) -> bool:
    """Determine if a file should be checked for YAML metadata."""
    path_str = str(file_path)

    # Only check files in organs/ and Z-Core/
    if "/organs/" not in path_str and "/Z-Core/" not in path_str:
        return False

    # Skip README.md files at the top level of directories
    # (they typically don't need YAML frontmatter)
    if file_path.name == "README.md":
        # But check if parent is not a rule directory
        parent = str(file_path.parent)
        if not any(x in parent for x in ["rules/", "archetypes/", "cells/"]):
            return False

    return True


def main():
    """Run pre-commit check."""
    click.echo("🔍 Checking YAML metadata...")

    # Find all markdown files
    root = Path(".")
    md_files = list(root.rglob("*.md"))
    md_files = [f for f in md_files if not any(p.startswith(".") for p in f.parts)]

    # Filter to only files that should be checked
    md_files = [f for f in md_files if should_check_file(f)]

    issues = []
    for md_file in md_files:
        is_valid, errors = check_yaml_frontmatter(md_file)
        if not is_valid:
            issues.append((str(md_file.relative_to(root)), errors))

    # Report results
    if issues:
        click.echo(f"\n❌ Found {len(issues)} files with YAML metadata issues:")
        for file_path, errors in issues[:10]:  # Show first 10
            click.echo(f"  • {file_path}")
            for error in errors:
                click.echo(f"    - {error}")
        if len(issues) > 10:
            click.echo(f"  ... and {len(issues) - 10} more")
        click.echo(
            "\n💡 Tip: Run 'python3 bin/devtools/fix_organs_metadata.py' for organs/ or 'python3 bin/devtools/fix_zcore_metadata.py' for Z-Core/"
        )
        sys.exit(1)
    else:
        click.echo(f"✅ All {len(md_files)} markdown files have valid YAML metadata")
        sys.exit(0)


if __name__ == "__main__":
    main()
