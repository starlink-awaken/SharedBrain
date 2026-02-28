#!/usr/bin/env python3
"""
batch_add_rfc_id.py — Batch-insert ID: frontmatter field into RFC files missing it.

Reads every RFC via rfc_scanner.scan_all(), checks whether the file's actual
frontmatter contains an `ID:` field, and if not inserts one after the `Type:`
line using the ID already inferred by the scanner.

Idempotent: files that already have an ID: field are silently skipped.

Usage:
    python3 10-support/01-scripts/batch_add_rfc_id.py [--dry-run]
"""

from __future__ import annotations

import argparse
import os
import re
import sys
import tempfile
from pathlib import Path

# ── Bootstrap ────────────────────────────────────────────────────────────────
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "10-support/01-scripts"))
import rfc_scanner  # noqa: E402


# ── ID derivation (fallback, not normally needed) ────────────────────────────

def _derive_id_from_path(file_path: Path) -> str:
    """Derive RFC ID from filename (fallback when scanner ID unavailable)."""
    stem = file_path.stem.upper()
    if stem.startswith("RFC-"):
        # Remove trailing date suffixes like -20260216, -20260217, -20260217-1 etc.
        cleaned = re.sub(r'-\d{8}(-\d+)?$', '', stem)
        return cleaned if len(cleaned) > 4 else stem
    return f"RFC-{stem}"


# ── Frontmatter helpers ───────────────────────────────────────────────────────

def _has_id_in_frontmatter(content: str) -> bool:
    """Return True if ID: already present inside the opening YAML block."""
    if not content.startswith("---"):
        return False
    end = content.find("\n---", 3)
    if end == -1:
        return False
    block = content[3:end]
    for line in block.splitlines():
        stripped = line.strip()
        if stripped.startswith("ID:") or stripped == "ID:":
            return True
    return False


def _insert_id(content: str, rfc_id: str) -> str | None:
    """
    Insert 'ID: <rfc_id>' into the YAML frontmatter immediately after the
    first `Type:` line.  Falls back to inserting as the second frontmatter
    line (after `---`) if no Type: line exists.

    Returns modified content, or None if frontmatter is malformed.
    """
    if not content.startswith("---"):
        return None

    lines = content.splitlines(keepends=True)

    # Find closing '---' of frontmatter (first occurrence after line 0)
    fm_end_idx: int | None = None
    for i, line in enumerate(lines[1:], start=1):
        if line.rstrip() == "---":
            fm_end_idx = i
            break

    if fm_end_idx is None:
        return None  # malformed frontmatter

    id_line = f"ID: {rfc_id}\n"

    # ── Priority 1: after Type: ──────────────────────────────────────────────
    for i in range(1, fm_end_idx):
        if lines[i].lstrip().startswith("Type:"):
            lines.insert(i + 1, id_line)
            return "".join(lines)

    # ── Fallback: as the second frontmatter line (right after opening ---) ───
    lines.insert(1, id_line)
    return "".join(lines)


# ── Atomic write ─────────────────────────────────────────────────────────────

def _atomic_write(path: Path, content: str) -> None:
    """Write content to path atomically using a sibling tempfile + os.replace."""
    dir_ = path.parent
    fd, tmp_path = tempfile.mkstemp(dir=dir_, prefix=".rfc_id_tmp_")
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


# ── Main ──────────────────────────────────────────────────────────────────────

def run(dry_run: bool = False) -> None:
    rfcs = rfc_scanner.scan_all()

    updated: list[str] = []
    skipped_existing: list[str] = []
    skipped_malformed: list[str] = []
    errors: list[str] = []

    for rfc in rfcs:
        full_path = ROOT / rfc.file_path

        # ── 1. Read file ──────────────────────────────────────────────────────
        try:
            content = full_path.read_text(encoding="utf-8", errors="ignore")
        except Exception as exc:
            errors.append(f"{rfc.id}: read error — {exc}")
            continue

        # ── 2. Skip if ID: already present (idempotent) ───────────────────────
        if _has_id_in_frontmatter(content):
            skipped_existing.append(rfc.id)
            continue

        # ── 3. Determine the ID value to insert ───────────────────────────────
        # Prefer the scanner's already-inferred ID; fall back to filename derivation
        rfc_id = rfc.id.strip() if rfc.id else _derive_id_from_path(full_path)

        # ── 4. Build modified content ─────────────────────────────────────────
        new_content = _insert_id(content, rfc_id)
        if new_content is None:
            skipped_malformed.append(f"{rfc.id} (malformed frontmatter — {rfc.file_path})")
            continue

        # ── 5. Atomic write ───────────────────────────────────────────────────
        if not dry_run:
            try:
                _atomic_write(full_path, new_content)
            except Exception as exc:
                errors.append(f"{rfc.id}: write error — {exc}")
                continue

        updated.append(f"{rfc.id}  [{rfc.file_path}]")

    # ── Summary ───────────────────────────────────────────────────────────────
    prefix = "[DRY-RUN] " if dry_run else ""
    print(f"\n{'='*64}")
    print(f"  {prefix}RFC ID Batch Update — Summary")
    print(f"{'='*64}")
    print(f"  ✅  {prefix}Updated            : {len(updated)}")
    print(f"  ⏭️   Skipped (ID: exists)       : {len(skipped_existing)}")
    print(f"  ⚠️   Skipped (malformed FM)      : {len(skipped_malformed)}")
    print(f"  ❌  Errors                      : {len(errors)}")
    print()

    if updated:
        print(f"  {'─'*60}")
        print(f"  Files {'would be ' if dry_run else ''}updated ({len(updated)}):")
        for line in updated:
            print(f"    • {line}")

    if skipped_malformed:
        print("\n  Skipped (malformed frontmatter):")
        for x in skipped_malformed:
            print(f"    ⚠ {x}")

    if errors:
        print("\n  Errors:")
        for x in errors:
            print(f"    ✗ {x}")

    if skipped_existing and dry_run:
        print(f"\n  Already have ID: field: {len(skipped_existing)} files")

    print(f"{'='*64}\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Batch-add ID: to RFC frontmatter (idempotent)."
    )
    parser.add_argument(
        "--dry-run", action="store_true",
        help="Show what would change without writing any files."
    )
    args = parser.parse_args()
    run(dry_run=args.dry_run)
