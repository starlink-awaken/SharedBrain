#!/usr/bin/env python3
"""
Link Fixer — Automated Broken Link Repair Tool

Fixes common broken links in SharedBrain documentation by applying
predefined mapping rules for renamed or moved files.

Usage:
    python link_fixer.py [--apply] [--path=PATH]

Options:
    --apply         Apply changes to files (default is dry-run)
    --path=PATH     Specific path to scan (default: current directory)

Authority: RFC-INTEGRATION-GOVERNANCE
Version: 1.1.0
Author: @Worker-OpenCode
"""

import os
import re
import sys
import argparse
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent.parent

SIMPLE_RENAMES = {
    "R-Research.md": "r-research.md",
    "A-DeepDive.md": "protocol-a.md",
    "B-Sprint.md": "protocol-b.md",
    "C-Review.md": "protocol-c.md",
    "D-Etch.md": "d-etch.md",
    "H-Heartbeat.md": "h-heartbeat.md",
    "rfc--task--dispatch--system-20260214.md": "rfc--task-dispatch--20260214.md",
    "rfc--layer-promotion-protocol-20260215.md": "rfc--layer-promotion--20260215.md",
    "rfc--vision-enhancement--20260211.md": "rfc-vision--enhancement-20260211-deprecated.md",
    "20260214_Research_Ralph_Loop.md": "Research/20260214-res--ralph--loop.md",
    # RFC review path fixes - matching wrong RFC names to correct ones
    "rfc--layer-thinking-protocol-20260215.md": "rfc--layer-thinking--20260215.md",
    "rfc--unified-constraint-framework-20260215.md": "rfc--unified-constraint--20260215.md",
    # FileRule.md location fix
    "FileRule.md": "05-fabrication/file-rule.md",
}

MOVED_TO_ORPHANS = [
    "rfc--post-change-closure-protocol--20260215.md",
    "rfc--governance-sync--20260215.md",
    "rfc--architecture-evolution-plan--20260215.md",
    "rfc--layer-thinking-protocol-20260215.md",
    "rfc--unified-constraint-framework--20260215.md",
    "rfc--synapse-v1--20260212.md",
    "rfc--synapse-v2--20260215.md",
    "RFC_Task_Dispatch_System_20260214/feedback--trae-20260214.md",
]

ARCHIVE_PATH_FIXES = {
    "../archive/rfc--synapse-v1--20260212.md": "09-output/02-archive/orphans/rfc--synapse-v1--20260212.md",
    "../../archive/rfc--synapse-v2--20260215.md": "09-output/02-archive/orphans/rfc--synapse-v1--20260212.md",
    "../archive/rfc--synapse-v2--20260215.md": "09-output/02-archive/orphans/rfc--synapse-v1--20260212.md",
}

LINK_REGEX = re.compile(r"\[([^\]]*)\]\(([^)]+)\)")


def compute_relative_path(source_file: Path, target_path: str) -> str:
    source_dir = source_file.parent
    full_target = ROOT_DIR / target_path
    try:
        return os.path.relpath(full_target, source_dir)
    except ValueError:
        return target_path


def fix_content(content, file_path):
    changed = False
    new_content = content

    def replace_link(match):
        nonlocal changed
        text = match.group(1)
        target = match.group(2)

        if target == "URL":
            changed = True
            return f"**{text}**"

        if target.startswith("file:///"):
            changed = True
            return f"**{text}**"

        for old, new in SIMPLE_RENAMES.items():
            if old in target and new not in target:
                new_target = target.replace(old, new)
                if new_target != target:
                    changed = True
                    return f"[{text}]({new_target})"

        for filename in MOVED_TO_ORPHANS:
            if filename in target and "09-output/02-archive/orphans" not in target:
                if target.endswith(filename) or "/" + filename in target:
                    new_target = compute_relative_path(
                        file_path, f"09-output/02-archive/orphans/{filename}"
                    )
                    changed = True
                    return f"[{text}]({new_target})"

        for old_path, new_path in ARCHIVE_PATH_FIXES.items():
            if old_path in target:
                new_target = compute_relative_path(file_path, new_path)
                changed = True
                return f"[{text}]({new_target})"

        if (
            file_path.name == "Bulletin.md"
            and "rfc--" in target
            and target.startswith("./")
        ):
            new_target = target.replace("./", "../../../06-context/30-areas/rfc/active/")
            changed = True
            return f"[{text}]({new_target})"

        if "09-output/01-09-output/01-reports/Architecture" in str(file_path):
            if target.startswith("../04-governance"):
                new_target = target.replace(
                    "../04-governance", "../../../04-governance"
                )
                changed = True
                return f"[{text}]({new_target})"
            if "README.md" in target and "04-governance" in target:
                new_target = target.replace("03-protocols/README.md", "README.md")
                changed = True
                return f"[{text}]({new_target})"

        if (
            file_path.name == "document-standard.md"
            and "file-rule.md" in target
            and not target.startswith("../")
        ):
            new_target = "../../" + target
            changed = True
            return f"[{text}]({new_target})"

        return match.group(0)

    new_content = LINK_REGEX.sub(replace_link, content)
    return new_content, changed


def process_file(file_path, apply=False):
    try:
        content = file_path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return False

    new_content, changed = fix_content(content, file_path)

    if changed:
        print(f"[{'FIX' if apply else 'DRY'}] {file_path.relative_to(ROOT_DIR)}")
        if apply:
            file_path.write_text(new_content, encoding="utf-8")
        return True

    return False


def main():
    parser = argparse.ArgumentParser(description="Link Fixer")
    parser.add_argument("--apply", action="store_true", help="Apply changes")
    parser.add_argument("--path", default=".", help="Path to scan")
    parser.add_argument(
        "--include-archive",
        action="store_true",
        help="Include archive directories (default: skip)",
    )
    args = parser.parse_args()

    scan_path = ROOT_DIR / args.path
    count = 0
    skipped = 0

    for file_path in scan_path.rglob("*.md"):
        rel_path = str(file_path.relative_to(ROOT_DIR))
        if not args.include_archive and "09-output/02-archive" in rel_path:
            skipped += 1
            continue
        if process_file(file_path, apply=args.apply):
            count += 1

    print(f"\nProcessed {count} files.")
    if skipped > 0:
        print(f"Skipped {skipped} archive files (use --include-archive to process).")
    if not args.apply:
        print("Run with --apply to execute changes.")


if __name__ == "__main__":
    main()
