#!/usr/bin/env python3
"""
batch_add_pack.py — Batch-insert Pack: frontmatter field into RFC files.

Reads every RFC via rfc_scanner.scan_all(), looks up the pack assignment from
PACK_MAP using case-insensitive substring matching on the RFC ID, then
atomically writes `Pack: <value>` after the `Strategy:` line (if present)
or after the `Owner:` line as a fallback.

Idempotent: files that already have a Pack: field are silently skipped.

Usage:
    python3 10-support/01-scripts/batch_add_pack.py [--dry-run]
"""

from __future__ import annotations

import argparse
import os
import sys
import tempfile
from collections import defaultdict
from pathlib import Path

# ── Bootstrap ────────────────────────────────────────────────────────────────
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "10-support/01-scripts"))
import rfc_scanner  # noqa: E402

# ── Pack classification map ───────────────────────────────────────────────────
# Keys   = Pack group name written into frontmatter
# Values = List of RFC ID patterns (case-insensitive substring match against
#          the RFC's own ID field)
PACK_MAP: dict[str, list[str]] = {
    "CORE-PRIMITIVES": [
        "RFC-001", "RFC-002", "RFC-003", "RFC-004", "RFC-005",
        "RFC-006", "RFC-007", "RFC-008", "RFC-009", "RFC-010",
        "RFC-011", "RFC-012", "RFC-013", "RFC-014",
    ],
    "SKILLFORGE-v1": [
        "RFC-019", "RFC-021", "RFC-SKILLFORGE", "RFC-SKILL",
    ],
    "SIGMA-v04": [
        "RFC-SIGMA", "RFC-GRAND", "RFC-ARCHITECTURE", "RFC-SGMS", "RFC-015",
        "RFC-016", "RFC-017", "RFC-018",
    ],
    "ARGUS-v1": [
        "RFC-ARGUS", "RFC-PERCEPTION", "RFC-SENSOR", "RFC-MONITOR",
        "RFC-OBSERV",
    ],
    "GOVERNANCE-v1": [
        "RFC-GOVERNANCE", "RFC-RFC", "RFC-MARKDOWN", "RFC-LIFECYCLE",
        "RFC-POLICY", "RFC-022", "RFC-023", "RFC-024",
    ],
    "ECONOMY-v1": [
        "RFC-ECONOMIC", "RFC-TRUST", "RFC-ECU", "RFC-COST", "RFC-BUDGET",
        "RFC-020",
    ],
    "EPOCH-BETA": [
        "RFC-EPOCH", "RFC-GENESIS", "RFC-VISION", "RFC-STRATEGY",
        "RFC-ROADMAP",
    ],
    "CROSS-ARCH": [
        "RFC-OBSERVABILITY", "RFC-INTEGRATION", "RFC-BRIDGE",
        "RFC-CROSS", "RFC-GLOBAL",
    ],
}

DEFAULT_PACK = "UNCATEGORIZED"


def _lookup_pack(rfc_id: str) -> str:
    """
    Return the pack name for the given RFC ID by case-insensitive substring
    matching against all patterns in PACK_MAP.  Returns DEFAULT_PACK if no
    pattern matches.
    """
    upper_id = rfc_id.upper()
    for pack_name, patterns in PACK_MAP.items():
        for pat in patterns:
            if pat.upper() in upper_id:
                return pack_name
    return DEFAULT_PACK


def _has_pack_in_frontmatter(content: str) -> bool:
    """Return True if Pack: already present inside the opening YAML block."""
    if not content.startswith("---"):
        return False
    end = content.find("\n---", 3)
    if end == -1:
        return False
    block = content[3:end]
    for line in block.splitlines():
        if line.strip().startswith("Pack:"):
            return True
    return False


def _insert_pack(content: str, pack: str) -> str | None:
    """
    Insert 'Pack: <value>' into the YAML frontmatter.

    Insertion priority:
      1. Immediately after the first `Strategy:` line (if present).
      2. Immediately after the first `Owner:` line (fallback).

    Returns the modified content, or None if no suitable insertion point found.
    """
    if not content.startswith("---"):
        return None

    lines = content.splitlines(keepends=True)

    # Find the closing '---' of the frontmatter (first occurrence after line 0)
    fm_end_idx: int | None = None
    for i, line in enumerate(lines[1:], start=1):
        if line.rstrip() == "---":
            fm_end_idx = i
            break

    if fm_end_idx is None:
        return None  # malformed frontmatter

    pack_line = f"Pack: {pack}\n"

    # ── Priority 1: after Strategy: ──────────────────────────────────────────
    for i in range(1, fm_end_idx):
        if lines[i].lstrip().startswith("Strategy:"):
            lines.insert(i + 1, pack_line)
            return "".join(lines)

    # ── Priority 2: after Owner: ─────────────────────────────────────────────
    for i in range(1, fm_end_idx):
        if lines[i].lstrip().startswith("Owner:"):
            lines.insert(i + 1, pack_line)
            return "".join(lines)

    return None  # neither anchor found


def _atomic_write(path: Path, content: str) -> None:
    """Write content to path atomically using a sibling tempfile + os.replace."""
    dir_ = path.parent
    fd, tmp_path = tempfile.mkstemp(dir=dir_, prefix=".rfc_pack_tmp_")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(content)
        os.replace(tmp_path, path)
    except Exception:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise


def run(dry_run: bool = False) -> None:
    rfcs = rfc_scanner.scan_all()

    updated: list[str] = []
    skipped_existing: list[str] = []
    skipped_no_insertion: list[str] = []
    errors: list[str] = []
    pack_counts: dict[str, int] = defaultdict(int)

    for rfc in rfcs:
        rfc_id = rfc.id.upper()

        # ── 1. Read file ──────────────────────────────────────────────────────
        full_path = ROOT / rfc.file_path
        try:
            content = full_path.read_text(encoding="utf-8", errors="ignore")
        except Exception as exc:
            errors.append(f"{rfc_id}: read error — {exc}")
            continue

        # ── 2. Skip if Pack: already present (idempotent) ─────────────────────
        if _has_pack_in_frontmatter(content):
            skipped_existing.append(rfc_id)
            continue

        # ── 3. Determine pack assignment ──────────────────────────────────────
        pack = _lookup_pack(rfc_id)

        # ── 4. Build modified content ─────────────────────────────────────────
        new_content = _insert_pack(content, pack)
        if new_content is None:
            skipped_no_insertion.append(
                f"{rfc_id} (no Strategy: or Owner: line found in frontmatter)"
            )
            continue

        # ── 5. Atomic write ───────────────────────────────────────────────────
        if not dry_run:
            try:
                _atomic_write(full_path, new_content)
            except Exception as exc:
                errors.append(f"{rfc_id}: write error — {exc}")
                continue

        pack_counts[pack] += 1
        updated.append(f"{rfc_id}  →  {pack}  [{rfc.file_path}]")

    # ── Summary ───────────────────────────────────────────────────────────────
    prefix = "[DRY-RUN] " if dry_run else ""
    print(f"\n{'='*64}")
    print(f"  {prefix}Pack Batch Update — Summary")
    print(f"{'='*64}")
    print(f"  ✅  {prefix}Updated            : {len(updated)}")
    print(f"  ⏭️   Skipped (Pack: exists)     : {len(skipped_existing)}")
    print(f"  ⚠️   No insertion point         : {len(skipped_no_insertion)}")
    print(f"  ❌  Errors                      : {len(errors)}")
    print()

    if pack_counts:
        print(f"  {'─'*60}")
        print(f"  Pack distribution ({prefix}{'would be ' if dry_run else ''}assigned):")
        for pack_name in sorted(pack_counts):
            bar = "█" * pack_counts[pack_name]
            print(f"    {pack_name:<22} {pack_counts[pack_name]:>3}  {bar}")

    if updated:
        print(f"\n  {'─'*60}")
        print(f"  Files {'would be ' if dry_run else ''}updated:")
        for line in updated:
            print(f"    • {line}")

    if skipped_existing:
        print(f"\n  Skipped (Pack: already present): {len(skipped_existing)} files")
        for x in skipped_existing:
            print(f"    • {x}")

    if skipped_no_insertion:
        print("\n  Could not find insertion point:")
        for x in skipped_no_insertion:
            print(f"    • {x}")

    if errors:
        print("\n  Errors:")
        for x in errors:
            print(f"    ✗ {x}")

    print(f"{'='*64}\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Batch-add Pack: to RFC frontmatter.")
    parser.add_argument(
        "--dry-run", action="store_true",
        help="Show what would change without writing any files."
    )
    args = parser.parse_args()
    run(dry_run=args.dry_run)
