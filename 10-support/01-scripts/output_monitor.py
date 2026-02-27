#!/usr/bin/env python3
"""
output_monitor.py — Freshness and compliance monitoring for 09-output/ layer.

Checks:
1. Freshness:   last output file modified within N days (default 30)
2. Count:       number of output .md files (warn if zero)
3. Compliance:  output .md files have valid frontmatter (Status + Type fields)
4. Staleness:   flags individual files not updated in >90 days

Exit codes:
    0 — healthy (all checks pass)
    1 — warning  (at least one non-critical issue)
    2 — critical (no output files, or freshness breach)

Usage:
    python3 output_monitor.py [--days 30] [--json] [--output-dir PATH]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------

_HERE = Path(__file__).resolve()
ROOT_DIR: Path = _HERE.parent.parent.parent  # SharedBrain/
OUTPUT_DIR: Path = ROOT_DIR / "09-output"

# ---------------------------------------------------------------------------
# Data models
# ---------------------------------------------------------------------------

STALE_DAYS: int = 90
FRONTMATTER_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.DOTALL)
STATUS_RE = re.compile(r"^\s*Status\s*:", re.MULTILINE)
TYPE_RE = re.compile(r"^\s*Type\s*:", re.MULTILINE)


@dataclass
class FileResult:
    path: str
    age_days: float
    has_status: bool
    has_type: bool
    stale: bool
    compliant: bool


@dataclass
class MonitorResult:
    output_dir: str
    freshness_days: int
    total_files: int
    fresh: bool                       # any file modified within freshness_days
    non_compliant: list[str] = field(default_factory=list)
    stale_files: list[str] = field(default_factory=list)
    files: list[FileResult] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)

    @property
    def exit_code(self) -> int:
        if self.errors:
            return 2
        if self.warnings:
            return 1
        return 0


# ---------------------------------------------------------------------------
# Core logic
# ---------------------------------------------------------------------------


def _age_days(path: Path) -> float:
    """Return how many days ago the file was last modified."""
    mtime = path.stat().st_mtime
    return (time.time() - mtime) / 86400.0


def _check_frontmatter(path: Path) -> tuple[bool, bool]:
    """Return (has_status, has_type) booleans."""
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return False, False
    match = FRONTMATTER_RE.match(text)
    if not match:
        # Try relaxed: look for keys anywhere near the top (first 40 lines)
        head = "\n".join(text.splitlines()[:40])
        return bool(STATUS_RE.search(head)), bool(TYPE_RE.search(head))
    fm = match.group(1)
    return bool(STATUS_RE.search(fm)), bool(TYPE_RE.search(fm))


def run_monitor(
    output_dir: Path = OUTPUT_DIR,
    freshness_days: int = 30,
) -> MonitorResult:
    """Execute all monitoring checks and return a :class:`MonitorResult`."""
    md_files = [
        p for p in output_dir.rglob("*.md")
        if p.name not in {"INDEX.md", "AGENTS.md"}
    ]

    result = MonitorResult(
        output_dir=str(output_dir),
        freshness_days=freshness_days,
        total_files=len(md_files),
        fresh=False,
    )

    # ── Check: zero files ──────────────────────────────────────────────
    if not md_files:
        result.errors.append(
            f"CRITICAL: No .md output files found in {output_dir}"
        )
        return result

    now = time.time()
    freshness_seconds = freshness_days * 86400

    for p in sorted(md_files):
        age = _age_days(p)
        has_status, has_type = _check_frontmatter(p)
        stale = age > STALE_DAYS
        compliant = has_status and has_type

        result.files.append(FileResult(
            path=str(p.relative_to(output_dir)),
            age_days=round(age, 1),
            has_status=has_status,
            has_type=has_type,
            stale=stale,
            compliant=compliant,
        ))

        # Freshness: any file updated within threshold counts
        if (now - p.stat().st_mtime) <= freshness_seconds:
            result.fresh = True

        if stale:
            result.stale_files.append(str(p.relative_to(output_dir)))

        if not compliant:
            result.non_compliant.append(str(p.relative_to(output_dir)))

    # ── Classify issues ────────────────────────────────────────────────
    if not result.fresh:
        result.errors.append(
            f"CRITICAL: No output file modified in the last {freshness_days} days"
        )

    if result.stale_files:
        result.warnings.append(
            f"WARN: {len(result.stale_files)} file(s) not updated in >{STALE_DAYS} days"
        )

    if result.non_compliant:
        result.warnings.append(
            f"WARN: {len(result.non_compliant)} file(s) missing Status/Type frontmatter"
        )

    return result


# ---------------------------------------------------------------------------
# Output formatting
# ---------------------------------------------------------------------------

_STATUS_ICON = {0: "✅", 1: "⚠️ ", 2: "🔴"}


def print_table(r: MonitorResult) -> None:
    icon = _STATUS_ICON.get(r.exit_code, "?")
    print(f"\n{icon}  Output Layer Monitor — {r.output_dir}")
    print(f"{'─' * 62}")
    print(f"  Freshness threshold : {r.freshness_days} days")
    print(f"  Total .md files     : {r.total_files}")
    print(f"  Fresh (≤{r.freshness_days}d)       : {'yes' if r.fresh else 'NO'}")
    print(f"  Non-compliant files : {len(r.non_compliant)}")
    print(f"  Stale (>{STALE_DAYS}d) files   : {len(r.stale_files)}")

    if r.errors:
        print()
        for e in r.errors:
            print(f"  🔴 {e}")
    if r.warnings:
        print()
        for w in r.warnings:
            print(f"  ⚠️  {w}")

    if r.non_compliant:
        print("\n  Non-compliant files:")
        for f in r.non_compliant[:10]:
            print(f"    • {f}")
        if len(r.non_compliant) > 10:
            print(f"    … and {len(r.non_compliant) - 10} more")

    if r.stale_files:
        print(f"\n  Stale files (>{STALE_DAYS}d):")
        for f in r.stale_files[:10]:
            print(f"    • {f}")
        if len(r.stale_files) > 10:
            print(f"    … and {len(r.stale_files) - 10} more")

    print(f"{'─' * 62}")
    code_label = {0: "HEALTHY", 1: "WARNING", 2: "CRITICAL"}
    print(f"  Status: {code_label[r.exit_code]}  (exit {r.exit_code})\n")


def print_json(r: MonitorResult) -> None:
    d = asdict(r)
    d["exit_code"] = r.exit_code
    print(json.dumps(d, indent=2))


# ---------------------------------------------------------------------------
# CLI entry point
# ---------------------------------------------------------------------------


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Monitor freshness and compliance of 09-output/ layer."
    )
    p.add_argument(
        "--days", type=int, default=30,
        help="Freshness threshold in days (default: 30)",
    )
    p.add_argument(
        "--json", dest="use_json", action="store_true",
        help="Emit machine-readable JSON instead of table",
    )
    p.add_argument(
        "--output-dir", type=Path, default=OUTPUT_DIR,
        help=f"Override output directory (default: {OUTPUT_DIR})",
    )
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    result = run_monitor(output_dir=args.output_dir, freshness_days=args.days)
    if args.use_json:
        print_json(result)
    else:
        print_table(result)
    return result.exit_code


if __name__ == "__main__":
    sys.exit(main())
