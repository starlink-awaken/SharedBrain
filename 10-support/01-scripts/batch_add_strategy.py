#!/usr/bin/env python3
"""
batch_add_strategy.py — Batch-insert Strategy: frontmatter field into RFC files.

Reads every RFC via rfc_scanner.scan_all(), looks up the strategy from
STRATEGY_MAP, then atomically writes `Strategy: <value>` after the Status: line.

Usage:
    python3 10-support/01-scripts/batch_add_strategy.py [--dry-run]
"""

from __future__ import annotations

import argparse
import os
import sys
import tempfile
from pathlib import Path

# ── Bootstrap ────────────────────────────────────────────────────────────────
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "10-support/01-scripts"))
import rfc_scanner  # noqa: E402

# ── Strategy classification map ───────────────────────────────────────────────
STRATEGY_MAP: dict[str, str] = {
    "RFC--ECONOMIC":         "Sovereignty",
    "RFC--LAYER":            "Sovereignty",
    "RFC--SYNAPSE":          "Cognition",
    "RFC--SYNAPTIC":         "Cognition",
    "RFC--TRUST":            "Sovereignty",
    "RFC--VISUAL":           "Cognition",
    "RFC-001":               "Interaction",
    "RFC-002":               "Evolution",
    "RFC-003":               "Sovereignty",
    "RFC-004":               "Sovereignty",
    "RFC-005":               "Sovereignty",
    "RFC-006":               "Sovereignty",
    "RFC-007":               "Cognition",
    "RFC-008":               "Cognition",
    "RFC-009":               "Sovereignty",
    "RFC-010":               "Cognition",
    "RFC-011":               "Sovereignty",
    "RFC-013":               "Cognition",
    "RFC-014":               "Sovereignty",
    "RFC-016":               "Cognition",
    "RFC-017":               "Interaction",
    "RFC-018":               "Sovereignty",
    "RFC-019":               "Evolution",
    "RFC-020":               "Interaction",
    "RFC-021":               "Evolution",
    "RFC-022":               "Interaction",
    "RFC-025":               "Evolution",
    "RFC-026":               "Cross-cutting",
    "RFC-027":               "Cognition",
    "RFC-20260218-1931":     "Evolution",
    "RFC-20260218-1932":     "Evolution",
    "RFC-20260218-1933":     "Evolution",
    "RFC-20260218-LRAG-01":  "Cognition",
    "RFC-3RA":               "Cross-cutting",
    "RFC-AGENT":             "Interaction",
    "RFC-AGENTIC":           "Interaction",
    "RFC-ARCHITECTURE":      "Cross-cutting",
    "RFC-ARCHIVE":           "Cross-cutting",
    "RFC-ARGUS":             "Cognition",
    "RFC-AUDIT":             "Sovereignty",
    "RFC-AUTONOMY":          "Evolution",
    "RFC-CAPABILITY":        "Interaction",
    "RFC-CLASSIFICATION":    "Sovereignty",
    "RFC-COMMITTEE":         "Sovereignty",
    "RFC-CONSTRAINT":        "Sovereignty",
    "RFC-COUNCIL":           "Sovereignty",
    "RFC-DECISION":          "Sovereignty",
    "RFC-DYNAMIC":           "Cognition",
    "RFC-EGMP":              "Sovereignty",
    "RFC-EPOCH":             "Cross-cutting",
    "RFC-FILE":              "Sovereignty",
    "RFC-FINE":              "Sovereignty",
    "RFC-FORMALIZE":         "Sovereignty",
    "RFC-GENESIS":           "Cross-cutting",
    "RFC-GOVERNANCE":        "Sovereignty",
    "RFC-GRAND":             "Cross-cutting",
    "RFC-HOT":               "Interaction",
    "RFC-ILS":               "Sovereignty",
    "RFC-INDEX":             "Cognition",
    "RFC-LAYER":             "Sovereignty",
    "RFC-MARKDOWN":          "Sovereignty",
    "RFC-NEURAL":            "Cognition",
    "RFC-NEUROFLOW":         "Interaction",
    "RFC-OBSERVABILITY":     "Cross-cutting",
    "RFC-OPEN":              "Interaction",
    "RFC-ORG":               "Sovereignty",
    "RFC-OUTPUT":            "Cross-cutting",
    "RFC-PERCEPTION":        "Cognition",
    "RFC-PERSONNEL":         "Sovereignty",
    "RFC-PHASE":             "Cross-cutting",
    "RFC-PROJECT":           "Cross-cutting",
    "RFC-PROPOSAL":          "Sovereignty",
    "RFC-PROTOCOL":          "Interaction",
    "RFC-REPORT":            "Sovereignty",
    "RFC-RESIDUAL":          "Cognition",
    "RFC-REVIEW":            "Sovereignty",
    "RFC-RFC":               "Sovereignty",
    "RFC-ROLE":              "Sovereignty",
    "RFC-RUNTIME":           "Cross-cutting",
    "RFC-SELF":              "Evolution",
    "RFC-SENSOR":            "Cognition",
    "RFC-SIGMA":             "Cross-cutting",
    "RFC-SKILLFORGE":        "Evolution",
    "RFC-STRUCTURE":         "Cross-cutting",
    "RFC-SYNAPSE":           "Cognition",
    "RFC-SYSTEM":            "Sovereignty",
    "RFC-TASK":              "Sovereignty",
    "RFC-TECHNICAL":         "Sovereignty",
    "RFC-THEORY":            "Cognition",
    "RFC-TRIAGING":          "Sovereignty",
    "RFC-UNFINISHED":        "Sovereignty",
    "RFC-UNIFIED":           "Cross-cutting",
    "RFC-VISION":            "Evolution",
}

# Statuses we must never touch
SKIP_STATUSES = {"SEALED", "SUPERSEDED"}


def _has_strategy_in_frontmatter(content: str) -> bool:
    """Return True if Strategy: already present inside the opening YAML block."""
    if not content.startswith("---"):
        return False
    end = content.find("\n---", 3)
    if end == -1:
        return False
    block = content[3:end]
    for line in block.splitlines():
        if line.strip().startswith("Strategy:"):
            return True
    return False


def _insert_strategy_after_status(content: str, strategy: str) -> str | None:
    """
    Insert 'Strategy: <value>' on the line immediately after the first
    'Status: ...' line inside the YAML frontmatter block.

    Returns the modified content, or None if insertion point not found.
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

    # Find the Status: line within the frontmatter block
    status_idx: int | None = None
    for i in range(1, fm_end_idx):
        if lines[i].lstrip().startswith("Status:"):
            status_idx = i
            break

    if status_idx is None:
        return None  # no Status: line — can't determine insertion point

    # Insert Strategy: immediately after Status:
    strategy_line = f"Strategy: {strategy}\n"
    lines.insert(status_idx + 1, strategy_line)
    return "".join(lines)


def _atomic_write(path: Path, content: str) -> None:
    """Write content to path atomically using a sibling tempfile + os.replace."""
    dir_ = path.parent
    fd, tmp_path = tempfile.mkstemp(dir=dir_, prefix=".rfc_strategy_tmp_")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(content)
        os.replace(tmp_path, path)
    except Exception:
        # Clean up temp on failure
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise


def run(dry_run: bool = False) -> None:
    rfcs = rfc_scanner.scan_all()

    updated: list[str] = []
    skipped_status: list[str] = []
    skipped_existing: list[str] = []
    skipped_no_map: list[str] = []
    skipped_no_insertion: list[str] = []
    errors: list[str] = []

    for rfc in rfcs:
        rfc_id = rfc.id.upper()

        # ── 1. Skip sealed / superseded ──────────────────────────────────────
        if rfc.status.upper() in SKIP_STATUSES:
            skipped_status.append(f"{rfc_id} ({rfc.status})")
            continue

        # ── 2. Look up strategy ──────────────────────────────────────────────
        strategy = STRATEGY_MAP.get(rfc_id)
        if strategy is None:
            skipped_no_map.append(rfc_id)
            continue

        # ── 3. Read file ─────────────────────────────────────────────────────
        full_path = ROOT / rfc.file_path
        try:
            content = full_path.read_text(encoding="utf-8", errors="ignore")
        except Exception as exc:
            errors.append(f"{rfc_id}: read error — {exc}")
            continue

        # ── 4. Skip if Strategy: already present ─────────────────────────────
        if _has_strategy_in_frontmatter(content):
            skipped_existing.append(rfc_id)
            continue

        # ── 5. Build modified content ─────────────────────────────────────────
        new_content = _insert_strategy_after_status(content, strategy)
        if new_content is None:
            skipped_no_insertion.append(
                f"{rfc_id} (no Status: line found in frontmatter)"
            )
            continue

        # ── 6. Atomic write ───────────────────────────────────────────────────
        if not dry_run:
            try:
                _atomic_write(full_path, new_content)
            except Exception as exc:
                errors.append(f"{rfc_id}: write error — {exc}")
                continue

        updated.append(f"{rfc_id}  →  {strategy}  [{rfc.file_path}]")

    # ── Summary ───────────────────────────────────────────────────────────────
    prefix = "[DRY-RUN] " if dry_run else ""
    print(f"\n{'='*60}")
    print(f"  {prefix}Strategy Batch Update — Summary")
    print(f"{'='*60}")
    print(f"  ✅  {prefix}Updated     : {len(updated)}")
    print(f"  ⏭️   Skipped (sealed/superseded): {len(skipped_status)}")
    print(f"  ⏭️   Skipped (Strategy: exists) : {len(skipped_existing)}")
    print(f"  ⚠️   Not in STRATEGY_MAP        : {len(skipped_no_map)}")
    print(f"  ⚠️   No insertion point         : {len(skipped_no_insertion)}")
    print(f"  ❌  Errors                      : {len(errors)}")
    print()

    if updated:
        print(f"  {'─'*56}")
        print(f"  Files {'would be ' if dry_run else ''}updated:")
        for line in updated:
            print(f"    • {line}")

    if skipped_status:
        print("\n  Skipped (sealed/superseded):")
        for x in skipped_status:
            print(f"    • {x}")

    if skipped_no_map:
        print("\n  Not in STRATEGY_MAP (no action):")
        for x in skipped_no_map:
            print(f"    • {x}")

    if skipped_no_insertion:
        print("\n  Could not find insertion point:")
        for x in skipped_no_insertion:
            print(f"    • {x}")

    if errors:
        print("\n  Errors:")
        for x in errors:
            print(f"    ✗ {x}")

    print(f"{'='*60}\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Batch-add Strategy: to RFC frontmatter.")
    parser.add_argument(
        "--dry-run", action="store_true",
        help="Show what would change without writing any files."
    )
    args = parser.parse_args()
    run(dry_run=args.dry_run)
