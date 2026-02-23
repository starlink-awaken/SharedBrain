#!/usr/bin/env python3
"""Fix broken markdown links caused by Phase 2 file/directory moves.

Moves handled:
  03-vision/epoch-beta-blueprint.md        -> 03-vision/02-strategy/epoch-beta-blueprint.md
  03-vision/phase1-acceptance-metrics.md   -> 03-vision/02-strategy/phase1-acceptance-metrics.md
  03-vision/phase3-symbiosis-blueprint.md  -> 03-vision/02-strategy/phase3-symbiosis-blueprint.md
  03-vision/roadmap-2026-2030.md           -> 03-vision/03-roadmap/roadmap-2026-2030.md
  03-vision/total-unification-strategy.md  -> 03-vision/02-strategy/total-unification-strategy.md
  _brain/                                  -> 10-support/01-scripts/_brain/
"""

import os
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]

VISION_REPLACEMENTS = [
    ("03-vision/epoch-beta-blueprint.md", "03-vision/02-strategy/epoch-beta-blueprint.md"),
    (
        "03-vision/phase1-acceptance-metrics.md",
        "03-vision/02-strategy/phase1-acceptance-metrics.md",
    ),
    (
        "03-vision/phase3-symbiosis-blueprint.md",
        "03-vision/02-strategy/phase3-symbiosis-blueprint.md",
    ),
    ("03-vision/roadmap-2026-2030.md", "03-vision/03-roadmap/roadmap-2026-2030.md"),
    (
        "03-vision/total-unification-strategy.md",
        "03-vision/02-strategy/total-unification-strategy.md",
    ),
]

# Negative lookbehind: skip _brain/ already prefixed with 01-scripts/
BRAIN_PATTERN = re.compile(r"(?<!01-scripts/)_brain/")
BRAIN_REPLACEMENT = "10-support/01-scripts/_brain/"

SKIP_DIRS = {".git", ".sisyphus", "node_modules", "__pycache__", ".obsidian"}
SKIP_PATH_PARTS = {"07-memory/11-backups/vaults"}


def should_skip(filepath: Path) -> bool:
    rel_str = str(filepath.relative_to(REPO_ROOT))
    return any(skip in rel_str for skip in SKIP_PATH_PARTS)


def fix_file(filepath: Path, dry_run: bool = False) -> list[str]:
    changes = []
    try:
        content = filepath.read_text(encoding="utf-8")
    except (UnicodeDecodeError, PermissionError):
        return changes

    original = content

    for old, new in VISION_REPLACEMENTS:
        if old in content:
            count = content.count(old)
            content = content.replace(old, new)
            if count > 0:
                changes.append(f"  {old} -> {new} ({count}x)")

    pre_brain = content
    content = BRAIN_PATTERN.sub(BRAIN_REPLACEMENT, content)
    if content != pre_brain:
        count = len(BRAIN_PATTERN.findall(pre_brain))
        changes.append(f"  _brain/ -> 10-support/01-scripts/_brain/ ({count}x)")

    if content != original:
        if not dry_run:
            filepath.write_text(content, encoding="utf-8")
        return changes

    return []


def main():
    dry_run = "--dry-run" in sys.argv
    verbose = "--verbose" in sys.argv or "-v" in sys.argv

    if dry_run:
        print("🔍 DRY RUN MODE - no files will be modified\n")
    else:
        print("🔧 FIXING BROKEN LINKS from Phase 2 moves\n")

    total_files = 0
    total_changes = 0
    modified_files = []

    for root, dirs, files in os.walk(REPO_ROOT):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]

        for fname in files:
            if not fname.endswith(".md"):
                continue

            filepath = Path(root) / fname
            if should_skip(filepath):
                continue

            changes = fix_file(filepath, dry_run=dry_run)
            total_files += 1

            if changes:
                rel = filepath.relative_to(REPO_ROOT)
                modified_files.append(str(rel))
                total_changes += len(changes)
                print(f"{'[DRY]' if dry_run else '[FIX]'} {rel}")
                if verbose:
                    for c in changes:
                        print(c)

    print(f"\n{'─' * 50}")
    print(f"Scanned: {total_files} .md files")
    print(f"Modified: {len(modified_files)} files")
    print(f"Total replacements: {total_changes}")

    if modified_files and verbose:
        print("\nModified files:")
        for f in sorted(modified_files):
            print(f"  {f}")

    return 0


if __name__ == "__main__":
    main()
