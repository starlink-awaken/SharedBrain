#!/usr/bin/env python3
"""Metadata audit — checks YAML frontmatter presence on B-OS Python modules.

Usage:
    python3 bin/metadata_audit.py              # scan all, report
    python3 bin/metadata_audit.py --fix        # add skeleton frontmatter to files missing it
    python3 bin/metadata_audit.py --strict     # exit 1 if any violations
"""
from __future__ import annotations

import argparse
from pathlib import Path

import click

SCAN_DIRS = ["organs", "nucleus", "bin/bos_cli"]
REQUIRED_FIELDS = ["Type", "Status"]
SKELETON = """\
\"\"\"
---
Type: Module
Status: ACTIVE
Layer: L3
---
\"\"\"
"""


def has_frontmatter(path: Path) -> bool:
    """Return True if file starts with YAML frontmatter (--- block)."""
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
        # Check if the block is within a docstring or just raw
        return "---" in text[:500]
    except Exception:  # noqa: BLE001
        return True  # skip unreadable files


def scan_files(dirs: list[str]) -> tuple[list[Path], list[Path]]:
    """Return (files_with_frontmatter, files_missing_frontmatter)."""
    ok: list[Path] = []
    missing: list[Path] = []
    for d in dirs:
        base = Path(d)
        if not base.exists():
            continue
        for f in base.rglob("*.py"):
            if f.name.startswith("_") or f.name.startswith("test_"):
                continue
            (ok if has_frontmatter(f) else missing).append(f)
    return ok, missing


def add_skeleton(path: Path) -> None:
    """Prepend skeleton frontmatter to a file."""
    content = path.read_text(encoding="utf-8")
    path.write_text(SKELETON + "\n" + content, encoding="utf-8")


def scan_root() -> list[Path]:
    """Scan project root for unauthorized .py files."""
    unauthorized = []
    root = Path(".")
    # Allowed .py files at root
    allowed = set()
    for f in root.glob("*.py"):
        if f.name not in allowed:
            unauthorized.append(f)
    return unauthorized


def main() -> None:
    parser = argparse.ArgumentParser(description="B-OS metadata audit")
    parser.add_argument("--fix", action="store_true", help="Add skeleton frontmatter to files missing it")
    parser.add_argument("--strict", action="store_true", help="Exit 1 if any violations found")
    args = parser.parse_args()

    ok, missing = scan_files(SCAN_DIRS)
    unauthorized_root = scan_root()
    total = len(ok) + len(missing)

    click.echo(f"Metadata Audit: {total} files scanned")
    click.echo(f"  ✅ Has frontmatter: {len(ok)}")
    click.echo(f"  ❌ Missing frontmatter: {len(missing)}")

    if unauthorized_root:
        click.echo(f"  ❌ Unauthorized root-level modules: {len(unauthorized_root)}")
        for f in unauthorized_root:
            click.echo(f"    - {f}")

    if missing:
        click.echo("\nMissing frontmatter:")
        for f in missing[:20]:
            click.echo(f"  {f}")
        if len(missing) > 20:
            click.echo(f"  ... and {len(missing) - 20} more")

        if args.fix:
            for f in missing:
                add_skeleton(f)
            click.echo(f"\n✅ Added skeleton frontmatter to {len(missing)} files")

    if args.strict and (missing or unauthorized_root):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
