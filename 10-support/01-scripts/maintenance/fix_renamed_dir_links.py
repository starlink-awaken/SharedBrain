#!/usr/bin/env python3
"""Fix broken markdown links caused by directory renames (Phase 1 arch standardization)."""

import os
import sys

# Old path -> New path mappings
RENAMES = [
    ("05-actors/HCI/", "05-actors/06-hci/"),
    ("07-memory/Log/", "07-memory/13-log/"),
    ("07-memory/Trials/", "07-memory/14-trials/"),
    ("08-infrastructure/Archive/", "08-infrastructure/05-archive/"),
    ("08-infrastructure/Messages/", "08-infrastructure/06-messages/"),
    ("04-governance/06-hive-org/", "04-governance/05-hive-org/"),
    ("09-output/visuals/", "09-output/04-visuals/"),
]

SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", ".sisyphus"}
SKIP_EXTENSIONS = {
    ".png",
    ".jpg",
    ".jpeg",
    ".gif",
    ".ico",
    ".svg",
    ".woff",
    ".woff2",
    ".ttf",
    ".eot",
    ".pyc",
    ".db",
    ".bak",
    ".pdf",
}


SELF_PATH = os.path.abspath(__file__)

def walk_files(root_dir):
    """Walk all text files, skipping binary and ignored dirs."""
    for dirpath, dirnames, filenames in os.walk(root_dir):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fname in filenames:
            ext = os.path.splitext(fname)[1].lower()
            if ext in SKIP_EXTENSIONS:
                continue
            full_path = os.path.join(dirpath, fname)
            if os.path.abspath(full_path) == SELF_PATH:
                continue
            yield os.path.join(dirpath, fname)


def fix_links(root_dir, dry_run=False):
    """Replace old directory paths with new ones in all text files."""
    total_files_changed = 0
    total_replacements = 0

    for filepath in walk_files(root_dir):
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read()
        except (UnicodeDecodeError, PermissionError):
            continue

        new_content = content
        file_replacements = 0

        for old_path, new_path in RENAMES:
            count = new_content.count(old_path)
            if count > 0:
                new_content = new_content.replace(old_path, new_path)
                file_replacements += count

        if file_replacements > 0:
            rel = os.path.relpath(filepath, root_dir)
            print(
                f"  {'[DRY] ' if dry_run else ''}Updated {rel} ({file_replacements} replacements)"
            )
            total_replacements += file_replacements
            total_files_changed += 1

            if not dry_run:
                with open(filepath, "w", encoding="utf-8") as f:
                    f.write(new_content)

    return total_files_changed, total_replacements


def main():
    root = os.path.dirname(
        os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    )
    dry_run = "--dry-run" in sys.argv

    mode = "DRY RUN" if dry_run else "LIVE"
    print(f"\n=== Fix Renamed Directory Links ({mode}) ===\n")
    print("Replacements:")
    for old, new in RENAMES:
        print(f"  {old} -> {new}")
    print()

    files_changed, replacements = fix_links(root, dry_run=dry_run)

    print(f"\n=== Summary ===")
    print(f"  Files changed: {files_changed}")
    print(f"  Total replacements: {replacements}")

    if dry_run:
        print("\n  (No files were modified. Remove --dry-run to apply.)")


if __name__ == "__main__":
    main()
