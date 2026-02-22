#!/usr/bin/env python3
"""
SharedBrain Phase 0-C Cleanup Script (G-9: Entropy Reduction)
Scans for broken links and orphan files, then APPLIES fixes.

Usage:
  python temp_cleanup.py --dry-run    # Report only, no changes
  python temp_cleanup.py --fix        # Fix broken links + archive orphans
"""

import os
import re
import sys
import json
import shutil
import subprocess
from datetime import datetime
from pathlib import Path
from urllib.parse import unquote

# Project root
ROOT = Path(__file__).resolve().parent.parent.parent
os.chdir(ROOT)

# Directories to skip
SKIP_DIRS = {
    ".git",
    ".obsidian",
    ".ruff_cache",
    "node_modules",
    "__pycache__",
    ".serena",
}

# Sealed - report but do not modify
SEALED_DIRS = {"02-heaven"}

# Archive excluded from orphan detection (they're already archived)
ARCHIVE_DIRS = {"09-output/02-archive"}

# Link pattern: [text](path) - captures both text and path
LINK_PATTERN = re.compile(r"\[([^\]]*)\]\(([^)]+)\)")


def should_skip_dir(dirpath: str) -> bool:
    """Check if directory should be skipped entirely."""
    parts = Path(dirpath).parts
    return any(p in SKIP_DIRS for p in parts)


def is_sealed(filepath: str) -> bool:
    """Check if file is in a sealed directory."""
    return any(filepath.startswith(d) for d in SEALED_DIRS)


def is_archive(filepath: str) -> bool:
    """Check if file is in archive."""
    return any(filepath.startswith(d) for d in ARCHIVE_DIRS)


def collect_all_md_files() -> set:
    """Collect all markdown files in the project."""
    files = set()
    for root, dirs, filenames in os.walk("."):
        # Filter out skip dirs
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for f in filenames:
            if f.endswith(".md"):
                path = os.path.normpath(os.path.join(root, f))
                if path.startswith("./"):
                    path = path[2:]
                files.add(path)
    return files


def is_internal_link(href: str) -> bool:
    """Check if a link is internal (file path) vs external (URL/anchor)."""
    if not href:
        return False
    # Skip URLs
    if href.startswith(("http://", "https://", "ftp://", "mailto:", "#")):
        return False
    # Skip image data URLs
    if href.startswith("data:"):
        return False
    return True


def resolve_link(source_file: str, href: str) -> str:
    """Resolve a relative link path from a source file."""
    # Remove anchor fragments
    href = href.split("#")[0]
    if not href:
        return ""
    # URL decode
    href = unquote(href)
    # Resolve relative to source file's directory
    source_dir = os.path.dirname(source_file)
    resolved = os.path.normpath(os.path.join(source_dir, href))
    if resolved.startswith("./"):
        resolved = resolved[2:]
    return resolved


def scan_broken_links(all_files: set) -> list:
    """Scan all markdown files for broken internal links."""
    broken = []

    for filepath in sorted(all_files):
        try:
            with open(filepath, "r", encoding="utf-8", errors="replace") as f:
                content = f.read()
        except Exception as e:
            print(f"  WARN: Cannot read {filepath}: {e}")
            continue

        for line_num, line in enumerate(content.split("\n"), 1):
            for match in LINK_PATTERN.finditer(line):
                text = match.group(1)
                href = match.group(2)

                if not is_internal_link(href):
                    continue

                resolved = resolve_link(filepath, href)
                if not resolved:
                    continue

                # Check if target exists (as file or directory)
                if not os.path.exists(resolved):
                    # Also check with .md extension
                    if not os.path.exists(resolved + ".md"):
                        broken.append(
                            {
                                "source": filepath,
                                "line": line_num,
                                "text": text,
                                "href": href,
                                "resolved": resolved,
                                "sealed": is_sealed(filepath),
                            }
                        )

    return broken


def find_orphan_files(all_files: set) -> set:
    """Find files that are not linked from anywhere."""
    # Collect all link targets
    linked_targets = set()

    never_orphan = {
        "SOUL.md",
        "README.md",
        "CLAUDE.md",
        "METAX.md",
        "AGENTS.md",
        "CONTRIBUTING.md",
        "INDEX.md",
    }
    # Prefixes for structural layers — files here are never orphans
    never_orphan_prefixes = [
        "00-origin/",
        "01-philosophy/",
        "02-heaven/",
        "03-vision/",
        "04-governance/",
        "05-actors/",
        "06-context/30-areas/rfc/active/",
        "08-infrastructure/01-hive/",
    ]
    # Filename patterns that are never orphans regardless of location
    never_orphan_names = {"AGENTS.md", "INDEX.md", "README.md", "profile.md"}

    for filepath in all_files:
        try:
            with open(filepath, "r", encoding="utf-8", errors="replace") as f:
                content = f.read()
        except Exception:
            continue

        for match in LINK_PATTERN.finditer(content):
            href = match.group(2)
            if not is_internal_link(href):
                continue

            resolved = resolve_link(filepath, href)
            if resolved:
                linked_targets.add(resolved)
                # Also add with .md extension
                if not resolved.endswith(".md"):
                    linked_targets.add(resolved + ".md")

    # Find orphans
    orphans = set()
    for filepath in all_files:
        filename = os.path.basename(filepath)

        # Skip system files
        if filename in never_orphan:
            continue

        # Skip files matching never-orphan patterns
        if any(filepath.endswith(p) for p in never_orphan_patterns):
            continue

        # Skip archive files (already archived)
        if is_archive(filepath):
            continue

        # Skip sealed files (cannot move)
        if is_sealed(filepath):
            continue

        # Skip dot-directories (internal tooling)
        if filepath.startswith("."):
            continue

        # Check if this file is linked from anywhere
        if filepath not in linked_targets:
            orphans.add(filepath)

    return orphans


def try_fix_link(broken_link: dict, all_files: set) -> str | None:
    """Try to find the correct target for a broken link."""
    href = broken_link["href"]
    resolved = broken_link["resolved"]
    target_name = os.path.basename(resolved)

    # Strategy 1: Check if file exists with different casing
    parent = os.path.dirname(resolved)
    if os.path.isdir(parent):
        for f in os.listdir(parent):
            if f.lower() == target_name.lower():
                return os.path.join(parent, f)

    # Strategy 2: Search for file by name in the project
    candidates = []
    for filepath in all_files:
        if os.path.basename(filepath) == target_name:
            candidates.append(filepath)
        elif os.path.basename(filepath).lower() == target_name.lower():
            candidates.append(filepath)

    if len(candidates) == 1:
        return candidates[0]

    # Strategy 2b: If multiple, prefer non-archive, non-backup
    if len(candidates) > 1:
        active_candidates = [
            c for c in candidates if "09-output/02-archive" not in c and "backup" not in c.lower()
        ]
        if len(active_candidates) == 1:
            return active_candidates[0]

        heaven_candidates = [c for c in active_candidates if "02-heaven" in c]
        if len(heaven_candidates) == 1:
            return heaven_candidates[0]

    # Strategy 3: Look for file with .md extension
    if not target_name.endswith(".md"):
        target_with_md = target_name + ".md"
        for filepath in all_files:
            if os.path.basename(filepath) == target_with_md:
                candidates.append(filepath)
        if len(candidates) == 1:
            return candidates[0]

    return None


def make_relative_path(from_file: str, to_file: str) -> str:
    """Make a relative path from one file to another."""
    from_dir = os.path.dirname(os.path.abspath(from_file))
    to_abs = os.path.abspath(to_file)
    return os.path.relpath(to_abs, from_dir)


def apply_fix_link(broken_link: dict, fix_path: str):
    """Apply fix to a broken link in a file."""
    source = broken_link["source"]
    old_href = broken_link["href"]

    new_href = make_relative_path(source, fix_path)

    print(f"  FIXING: {source}")
    print(f"    {old_href} -> {new_href}")

    try:
        with open(source, "r", encoding="utf-8") as f:
            content = f.read()

        escaped_href = re.escape(old_href)
        pattern = re.compile(r"(\[[^\]]*\])\(" + escaped_href + r"\)")

        def replacer(match):
            return f"{match.group(1)}({new_href})"

        new_content = pattern.sub(replacer, content)

        if new_content != content:
            with open(source, "w", encoding="utf-8") as f:
                f.write(new_content)
            print("    SUCCESS")
        else:
            print("    WARN: Could not find link to replace (maybe already fixed?)")

    except Exception as e:
        print(f"    ERROR: {e}")


def archive_orphan(orphan_path: str) -> dict | None:
    """Move orphan file to archive. Returns action record or None on failure."""
    archive_dir = "09-output/02-archive/orphans"
    os.makedirs(archive_dir, exist_ok=True)

    filename = os.path.basename(orphan_path)
    dest_path = os.path.join(archive_dir, filename)

    # Handle name collision
    if os.path.exists(dest_path):
        base, ext = os.path.splitext(filename)
        timestamp = int(datetime.now().timestamp())
        dest_path = os.path.join(archive_dir, f"{base}_{timestamp}{ext}")

    print(f"  ARCHIVING: {orphan_path} -> {dest_path}")

    try:
        # Use git mv if possible, else shutil.move
        if os.path.exists(".git"):
            os.makedirs(os.path.dirname(dest_path), exist_ok=True)
            result = subprocess.run(
                ["git", "mv", orphan_path, dest_path],
                capture_output=True,
                text=True,
            )
            if result.returncode != 0:
                # Fallback to shutil if git mv fails (e.g. file not tracked)
                shutil.move(orphan_path, dest_path)
        else:
            shutil.move(orphan_path, dest_path)
        print("    SUCCESS")
        return {"source": orphan_path, "dest": dest_path, "status": "archived"}
    except Exception as e:
        print(f"    ERROR: {e}")
        return {"source": orphan_path, "dest": dest_path, "status": f"error: {e}"}


def apply_fixes(broken_links: list, all_files: set) -> list[dict]:
    """Apply fixes to all broken links that have a resolution. Returns action log."""
    actions = []
    for bl in broken_links:
        if bl["sealed"]:
            actions.append(
                {
                    "source": bl["source"],
                    "line": bl["line"],
                    "old_href": bl["href"],
                    "status": "skipped-sealed",
                }
            )
            continue

        fix = try_fix_link(bl, all_files)
        if fix:
            new_href = make_relative_path(bl["source"], fix)
            apply_fix_link(bl, fix)
            actions.append(
                {
                    "source": bl["source"],
                    "line": bl["line"],
                    "old_href": bl["href"],
                    "new_href": new_href,
                    "status": "fixed",
                }
            )
        else:
            actions.append(
                {
                    "source": bl["source"],
                    "line": bl["line"],
                    "old_href": bl["href"],
                    "status": "no-fix-found",
                }
            )
    return actions


def archive_orphans(orphan_files: set) -> list[dict]:
    """Archive all orphan files. Returns action log."""
    actions = []
    for orphan in sorted(orphan_files):
        if not os.path.exists(orphan):
            actions.append({"source": orphan, "dest": "", "status": "already-gone"})
            continue
        record = archive_orphan(orphan)
        if record:
            actions.append(record)
    return actions


def generate_manifest(
    total_files: int,
    broken_links: list,
    orphan_files: set,
    fix_actions: list[dict],
    archive_actions: list[dict],
    dry_run: bool,
) -> str:
    """Generate cleanup manifest markdown and write to .sisyphus/logs/."""
    today = datetime.now().strftime("%Y-%m-%d")
    datestamp = datetime.now().strftime("%Y%m%d")

    fixed_count = sum(1 for a in fix_actions if a["status"] == "fixed")
    skipped_sealed = sum(1 for a in fix_actions if a["status"] == "skipped-sealed")
    no_fix = sum(1 for a in fix_actions if a["status"] == "no-fix-found")
    archived_count = sum(1 for a in archive_actions if a["status"] == "archived")
    archive_errors = sum(1 for a in archive_actions if a["status"].startswith("error"))

    lines = [
        "---",
        "Type: Log",
        "Status: ACTIVE",
        "Owner: '@Worker-Claude'",
        f"Created: {today}",
        "Target: G-9 Cleanup Manifest",
        "---",
        "",
        "# Cleanup Manifest: Phase 0-C (Entropy Reduction)",
        "",
        f"**Date**: {today}",
        f"**Mode**: {'DRY RUN' if dry_run else 'FIX (applied)'}",
        f"**Executor**: temp_cleanup.py",
        "",
        "## 1. Summary",
        "",
        f"| Metric | Count |",
        f"|:---|---:|",
        f"| Total files scanned | {total_files} |",
        f"| Broken links found | {len(broken_links)} |",
        f"| Links fixed | {fixed_count} |",
        f"| Links skipped (sealed) | {skipped_sealed} |",
        f"| Links unresolvable | {no_fix} |",
        f"| Orphan files found | {len(orphan_files)} |",
        f"| Orphans archived | {archived_count} |",
        f"| Archive errors | {archive_errors} |",
        "",
    ]

    if fix_actions:
        lines.append("## 2. Link Fixes")
        lines.append("")
        lines.append("| Source | Old Href | New Href | Status |")
        lines.append("|:---|:---|:---|:---|")
        for a in fix_actions:
            new = a.get("new_href", "—")
            lines.append(
                f"| `{a['source']}:{a['line']}` | `{a['old_href']}` | `{new}` | {a['status']} |"
            )
        lines.append("")

    if archive_actions:
        lines.append("## 3. Orphan Archival")
        lines.append("")
        lines.append("| Source | Destination | Status |")
        lines.append("|:---|:---|:---|")
        for a in archive_actions:
            lines.append(f"| `{a['source']}` | `{a.get('dest', '—')}` | {a['status']} |")
        lines.append("")

    lines.append("---")
    lines.append("*Generated by temp_cleanup.py*")
    lines.append("")

    manifest_content = "\n".join(lines)

    manifest_dir = os.path.join(ROOT, ".sisyphus", "logs")
    os.makedirs(manifest_dir, exist_ok=True)
    manifest_path = os.path.join(manifest_dir, f"cleanup_manifest_{datestamp}.md")

    with open(manifest_path, "w", encoding="utf-8") as f:
        f.write(manifest_content)

    print(f"\nManifest written to: {manifest_path}")
    return manifest_path


def main():
    mode = "--dry-run"
    if len(sys.argv) > 1:
        mode = sys.argv[1]

    dry_run = mode == "--dry-run"

    print("=" * 70)
    print("SharedBrain Phase 0-C Cleanup (G-9: Entropy Reduction)")
    print(f"Mode: {'DRY RUN' if dry_run else 'FIX'}")
    print("=" * 70)

    # Step 1: Collect all files
    print("\n[1/4] Collecting all markdown files...")
    all_files = collect_all_md_files()
    print(f"  Found {len(all_files)} markdown files")

    # Step 2: Scan for broken links
    print("\n[2/4] Scanning for broken links...")
    broken_links = scan_broken_links(all_files)
    print(f"  Found {len(broken_links)} broken links")

    # Step 3: Find orphan files
    print("\n[3/4] Finding orphan files...")
    orphan_files = find_orphan_files(all_files)
    print(f"  Found {len(orphan_files)} orphan files")

    # Step 4: Apply fixes or just report
    fix_actions = []
    archive_actions = []

    if broken_links:
        print("\n" + "=" * 70)
        print("BROKEN LINKS:")
        print("=" * 70)
        for bl in broken_links:
            seal_marker = " [SEALED]" if bl["sealed"] else ""
            print(f"  {bl['source']}:{bl['line']}")
            print(f"    [{bl['text']}]({bl['href']}){seal_marker}")

            fix = try_fix_link(bl, all_files)
            if fix:
                rel = make_relative_path(bl["source"], fix)
                print(f"    -> FIX: {rel}")
            print()

    if orphan_files:
        print("\n" + "=" * 70)
        print(f"ORPHAN FILES ({len(orphan_files)}):")
        print("=" * 70)
        for of in sorted(orphan_files):
            print(f"  {of}")

    if not dry_run:
        print("\n" + "=" * 70)
        print("[4/4] APPLYING FIXES...")
        print("=" * 70)

        print("\n--- Fixing broken links ---")
        fix_actions = apply_fixes(broken_links, all_files)
        fixed = sum(1 for a in fix_actions if a["status"] == "fixed")
        print(f"  Fixed {fixed}/{len(broken_links)} links")

        print("\n--- Archiving orphans ---")
        archive_actions = archive_orphans(orphan_files)
        archived = sum(1 for a in archive_actions if a["status"] == "archived")
        print(f"  Archived {archived}/{len(orphan_files)} files")
    else:
        print(f"\n[DRY RUN] No changes applied. Use --fix to apply.")

    # Write JSON scan data
    output_file = os.path.join(ROOT, ".sisyphus", "cleanup_scan.json")
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    result = {
        "total_files": len(all_files),
        "broken_links": broken_links,
        "orphan_files": sorted(orphan_files),
        "mode": "dry_run" if dry_run else "fix",
        "fix_actions": fix_actions,
        "archive_actions": archive_actions,
    }
    with open(output_file, "w") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    print(f"\nJSON results: {output_file}")

    # Generate manifest
    generate_manifest(
        len(all_files),
        broken_links,
        orphan_files,
        fix_actions,
        archive_actions,
        dry_run,
    )

    return result


if __name__ == "__main__":
    main()
