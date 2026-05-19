from __future__ import annotations

#!/usr/bin/env python3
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
# Organs Metadata Scanner ≡ Scanner
# 内涵 ≝ {Organs, Metadata, Scanner}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, OrgansMetadataScanner)}
# 功能 ⊢ {Organs_Metadata, Metadata_Scanner, Scanner_Init}
# =============================================================================

"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: "@Builder"
Summary: Scan organs directory for YAML metadata issues
---

This script scans all .md files in organs/ directory and reports YAML metadata issues.
"""

import os
import re
import sys
from pathlib import Path

import click

# Required fields
REQUIRED_FIELDS = ["Type", "Status", "Version", "Owner", "Layer", "Constraint", "Summary", "Tags"]


def extract_yaml_block(content: str) -> dict[str, str] | None:
    """Extract YAML frontmatter block from content."""
    yaml_pattern = r"^---\n(.*?)\n---"
    match = re.search(yaml_pattern, content, re.DOTALL)
    if not match:
        return None

    yaml_text = match.group(1)
    metadata = {}
    current_key = None
    current_value = []

    for line in yaml_text.split("\n"):
        stripped = line.strip()
        if ":" in stripped and not stripped.startswith("-"):
            # Save previous key-value pair
            if current_key:
                metadata[current_key] = "\n".join(current_value) if current_value else ""

            # Start new key-value pair
            key, value = stripped.split(":", 1)
            current_key = key.strip()
            current_value = [value.strip()] if value.strip() else []
        elif stripped.startswith("-") and current_key:
            # List item for current key
            current_value.append(stripped)
        elif stripped and current_key:
            # Continuation of multi-line value
            current_value.append(stripped)

    # Save last key-value pair
    if current_key:
        metadata[current_key] = "\n".join(current_value) if current_value else ""

    return metadata


def has_formal_summary(content: str) -> bool:
    """Check if file has formal summary."""
    return bool(re.search(r"##.*形式化摘要.*≝", content))


def infer_layer_from_path(file_path: Path) -> str | None:
    """Infer Layer from file path."""
    path_str = str(file_path)
    if "D-Execution" in path_str:
        return "D-Execution"
    elif "D-Economy" in path_str:
        return "D-Economy"
    elif "D-Memory" in path_str:
        return "D-Memory"
    elif "D-Immunity" in path_str:
        return "D-Immunity"
    elif "D-Genesis" in path_str:
        return "D-Genesis"
    elif "D-Excretion" in path_str:
        return "D-Excretion"
    return None


def scan_file(file_path: Path) -> dict:
    """Scan a single file and return analysis."""
    content = file_path.read_text(encoding="utf-8")

    # Check YAML
    metadata = extract_yaml_block(content)
    has_yaml = metadata is not None

    # Check formal summary
    has_summary = has_formal_summary(content)

    # Analyze missing fields
    missing_fields: list[str] = []
    empty_fields: list[str] = []

    if has_yaml:
        for field in REQUIRED_FIELDS:
            if field not in metadata:
                missing_fields.append(field)
            elif not metadata[field] or metadata[field] == "":
                empty_fields.append(field)

    return {
        "path": file_path,
        "has_yaml": has_yaml,
        "has_formal_summary": has_summary,
        "metadata": metadata,
        "missing_fields": missing_fields,
        "empty_fields": empty_fields,
    }


def main(argv=None):
    """Main function."""
    import argparse

    parser = argparse.ArgumentParser(
        description="Scan organs/ directory for YAML metadata compliance issues.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python bin/devtools/scan_organs_metadata.py
  python bin/devtools/scan_organs_metadata.py --verbose
  python bin/devtools/scan_organs_metadata.py --fix
  python bin/devtools/scan_organs_metadata.py --organs-path /custom/organs
""",
    )
    parser.add_argument(
        "--verbose",
        "-v",
        action="store_true",
        help="Show detailed metadata for each file",
    )
    parser.add_argument(
        "--fix",
        action="store_true",
        help="Attempt to auto-fix missing fields using path inference (dry-run by default)",
    )
    parser.add_argument(
        "--organs-path",
        default=None,
        metavar="PATH",
        help="Override the organs/ directory path (default: $BOS_ROOT/organs or ./organs)",
    )
    args = parser.parse_args(argv)

    organs_path = (
        Path(args.organs_path)
        if args.organs_path
        else Path(os.environ.get("BOS_ROOT", os.getcwd())) / "organs"
    )

    if args.fix:
        click.echo("⚠️  --fix is not yet implemented; running in read-only scan mode.")

    if not organs_path.exists():
        click.echo(f"❌ Path not found: {organs_path}")
        sys.exit(1)

    click.echo(f"🔍 Scanning {organs_path}...")

    md_files = list(organs_path.rglob("*.md"))
    click.echo(f"📊 Found {len(md_files)} .md files\n")

    # Scan all files
    results = [scan_file(f) for f in sorted(md_files)]

    # Categorize
    fully_compliant: list[dict] = []
    partially_compliant: list[dict] = []
    non_compliant: list[dict] = []

    for result in results:
        if not result["has_yaml"]:
            non_compliant.append(result)
        elif result["missing_fields"] or result["empty_fields"]:
            partially_compliant.append(result)
        else:
            fully_compliant.append(result)

    # Print report
    click.echo("=" * 80)
    click.echo("✅ FULLY COMPLIANT FILES")
    click.echo("=" * 80)
    for r in fully_compliant:
        click.echo(f"  ✅ {r['path'].relative_to(organs_path)}")

    click.echo(f"\nTotal: {len(fully_compliant)}\n")

    click.echo("=" * 80)
    click.echo("⚠️  PARTIALLY COMPLIANT FILES (Have YAML but missing fields)")
    click.echo("=" * 80)
    for r in partially_compliant:
        click.echo(f"\n  ⚠️  {r['path'].relative_to(organs_path)}")
        if r["missing_fields"]:
            click.echo(f"      Missing: {', '.join(r['missing_fields'])}")
        if r["empty_fields"]:
            click.echo(f"      Empty: {', '.join(r['empty_fields'])}")

    click.echo(f"\nTotal: {len(partially_compliant)}\n")

    click.echo("=" * 80)
    click.echo("❌ NON-COMPLIANT FILES (No YAML metadata)")
    click.echo("=" * 80)
    for r in non_compliant:
        click.echo(f"  ❌ {r['path'].relative_to(organs_path)}")
        has_fs = "✅" if r["has_formal_summary"] else "❌"
        click.echo(f"      Formal Summary: {has_fs}")

    click.echo(f"\nTotal: {len(non_compliant)}\n")

    # Statistics
    click.echo("=" * 80)
    click.echo("📊 SUMMARY")
    click.echo("=" * 80)
    click.echo(f"Total files:          {len(results)}")
    click.echo(
        f"Fully compliant:      {len(fully_compliant)} ({len(fully_compliant) / len(results) * 100:.1f}%)"
    )
    click.echo(
        f"Partially compliant:  {len(partially_compliant)} ({len(partially_compliant) / len(results) * 100:.1f}%)"
    )
    click.echo(
        f"Non-compliant:        {len(non_compliant)} ({len(non_compliant) / len(results) * 100:.1f}%)"
    )

    # Field statistics
    all_missing: dict[str, int] = {}
    for r in partially_compliant:
        for field in r["missing_fields"]:
            all_missing[field] = all_missing.get(field, 0) + 1

    if all_missing:
        click.echo("\n📈 Missing Fields Statistics:")
        for field, count in sorted(all_missing.items(), key=lambda x: x[1], reverse=True):
            click.echo(f"  {field}: {count} ({count / len(partially_compliant) * 100:.1f}%)")


if __name__ == "__main__":
    main()
