#!/usr/bin/env python3
"""directory_guard.py — Machine-enforceable directory structure checker.

Checks SharedBrain canonical directory rules. Called by pre-commit Gate 5.
Exit 0 = clean. Exit 1 = violations found.

Usage:
    python directory_guard.py              # check only
    python directory_guard.py --fix        # auto-fix where possible
    python directory_guard.py --verbose    # show all checks
"""
# --- frontmatter ---
# Type: Script
# Status: ACTIVE
# Version: '1.0'
# Owner: '@Prime'
# Authority: 04-governance/03-standards/directory-governance-spec.md
# Created: '2026-03-01'
# Layer: L4

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

VIOLATIONS: list[str] = []
WARNINGS: list[str] = []


# ─── Rule 1: No stray .md at repo root ──────────────────────────────────────
ALLOWED_ROOT_MD = {
    "SOUL.md", "AGENTS.md", "README.md", "CHANGELOG.md", "LICENSE",
    "CONFIGURATION.md",  # central config reference
}
ALLOWED_ROOT_PY = {"conftest.py"}
ALLOWED_ROOT_DB = {"HIVE_CORE.db", "age_alerts.db", "l0_audit.db"}


def check_root_stray_files() -> None:
    for f in ROOT.glob("*.md"):
        if f.name not in ALLOWED_ROOT_MD:
            VIOLATIONS.append(f"ROOT_STRAY_MD: {f.name} — move to a numbered pillar directory")
    for f in ROOT.glob("*.py"):
        if f.name not in ALLOWED_ROOT_PY and not f.name.startswith("fix_"):
            VIOLATIONS.append(f"ROOT_STRAY_PY: {f.name} — move to 10-support/01-scripts/ or tests/")
    for f in ROOT.glob("*.db"):
        if f.name not in ALLOWED_ROOT_DB and not f.name.startswith("test_"):
            VIOLATIONS.append(f"ROOT_STRAY_DB: {f.name} — move to 07-memory/04-sqlite/")


# ─── Rule 2: No underscore directory names (except __pycache__ etc.) ─────────
UNDERSCORE_SEARCH_ROOTS = [
    ROOT / "03-vision",
    ROOT / "04-governance",
    ROOT / "05-actors",
    ROOT / "06-context",
    ROOT / "07-memory",
    ROOT / "08-infrastructure",
    ROOT / "09-output",
    ROOT / "10-support",
]
UNDERSCORE_ALLOWLIST = {"__pycache__", "_brain", "node_modules"}
# Paths exempt from underscore check (archives, legacy packs, test fixtures)
UNDERSCORE_EXEMPT_PARENTS = {
    "02-archive",    # archived dirs retain original names
    "05-archive",    # archived dirs retain original names
    "packs",         # RFC_Pack_* naming is an established RFC convention
    "memories",      # legacy governance test fixture
}


def _is_python_package(d: Path) -> bool:
    """Python packages (dirs with __init__.py) MUST use underscores per PEP-8."""
    return (d / "__init__.py").exists()


def check_underscore_dirs() -> None:
    for search_root in UNDERSCORE_SEARCH_ROOTS:
        if not search_root.exists():
            continue
        for d in search_root.rglob("*"):
            if not d.is_dir():
                continue
            if d.name in UNDERSCORE_ALLOWLIST:
                continue
            if d.name.startswith("__") or d.name.startswith("."):
                continue
            # Skip if any ancestor is in the exempt list
            if any(p.name in UNDERSCORE_EXEMPT_PARENTS for p in d.parents):
                continue
            # Python packages require underscores per PEP-8 (hyphen invalid)
            if _is_python_package(d):
                continue
            if "_" in d.name and not d.name.startswith("_"):
                VIOLATIONS.append(
                    f"UNDERSCORE_DIR: {d.relative_to(ROOT)} — rename to kebab-case"
                )


# ─── Rule 3: 09-output root — no loose dirs beyond canonical numbered ────────
OUTPUT_DIR = ROOT / "09-output"
ALLOWED_OUTPUT_ROOT = {
    "01-reports", "02-proposals", "03-releases", "04-visuals", "05-archive",
    "AGENTS.md", "INDEX.md", ".layermap.yaml",
}


def check_09_output_root() -> None:
    if not OUTPUT_DIR.exists():
        return
    for item in OUTPUT_DIR.iterdir():
        if item.name.startswith(".") or item.name.startswith("__"):
            continue
        if item.name not in ALLOWED_OUTPUT_ROOT:
            VIOLATIONS.append(
                f"OUTPUT_ROOT_LOOSE: 09-output/{item.name} — "
                "create files inside 01-reports/, 02-archive/, etc."
            )


# ─── Rule 4: 07-memory — no number collisions ────────────────────────────────
MEMORY_DIR = ROOT / "07-memory"


def check_07_memory_numbers() -> None:
    if not MEMORY_DIR.exists():
        return
    nums: dict[int, str] = {}
    for d in MEMORY_DIR.iterdir():
        if not d.is_dir():
            continue
        if d.name[:2].isdigit():
            n = int(d.name[:2])
            if n in nums:
                VIOLATIONS.append(
                    f"MEMORY_NUMBER_COLLISION: {nums[n]} and {d.name} "
                    f"both use number {n:02d}"
                )
            nums[n] = d.name


# ─── Rule 5: Tests must not scatter inside infrastructure subsystems ──────────
INFRA_SYSTEMS_DIR = ROOT / "08-infrastructure" / "02-systems"


def check_scattered_tests() -> None:
    if not INFRA_SYSTEMS_DIR.exists():
        return
    for tests_dir in INFRA_SYSTEMS_DIR.rglob("tests"):
        if not tests_dir.is_dir():
            continue
        py_tests = list(tests_dir.glob("test_*.py"))
        if py_tests:
            WARNINGS.append(
                f"SCATTERED_TESTS: {len(py_tests)} test file(s) in "
                f"{tests_dir.relative_to(ROOT)} — consider moving to repo root tests/"
            )


# ─── Rule 6: No temporal/phase named dirs (phase1, phase2, phase3, etc.) ────
TEMPORAL_PATTERN_ROOTS = [ROOT / "08-infrastructure", ROOT / "10-support"]
import re  # noqa: E402

_PHASE_RE = re.compile(r"^phase\d+$", re.IGNORECASE)
_DATE_SUFFIX_RE = re.compile(r"-\d{8}$")


def check_temporal_dir_names() -> None:
    for search_root in TEMPORAL_PATTERN_ROOTS:
        if not search_root.exists():
            continue
        for d in search_root.rglob("*"):
            if not d.is_dir():
                continue
            if d.name.startswith(".") or d.name.startswith("__"):
                continue
            if _PHASE_RE.match(d.name):
                # Warning only: renaming requires full import migration plan (RFC)
                WARNINGS.append(
                    f"TEMPORAL_DIR_NAME: {d.relative_to(ROOT)} — "
                    "consider semantic name (e.g. 'event-bus' not 'phase3'); requires RFC"
                )


# ─── Rule 7: Every numbered pillar dir must have INDEX.md ────────────────────
PILLAR_DIRS = [ROOT / f for f in ROOT.iterdir()
               if (ROOT / f).is_dir() and Path(f).name[:2].isdigit()]


def check_pillar_index_md() -> None:
    for pillar in ROOT.iterdir():
        if not pillar.is_dir():
            continue
        if not pillar.name[:2].isdigit():
            continue
        index = pillar / "INDEX.md"
        if not index.exists():
            WARNINGS.append(f"MISSING_INDEX: {pillar.name}/ has no INDEX.md")


# ─── Main ─────────────────────────────────────────────────────────────────────
def main() -> int:
    parser = argparse.ArgumentParser(description="SharedBrain directory structure guard")
    parser.add_argument("--fix", action="store_true", help="Auto-fix where possible (future)")
    parser.add_argument("--verbose", action="store_true", help="Show all checks")
    args = parser.parse_args()

    check_root_stray_files()
    check_underscore_dirs()
    check_09_output_root()
    check_07_memory_numbers()
    check_scattered_tests()
    check_temporal_dir_names()
    check_pillar_index_md()

    if WARNINGS and args.verbose:
        for w in WARNINGS:
            print(f"  ⚠ {w}")

    if VIOLATIONS:
        for v in VIOLATIONS:
            print(f"  ❌ {v}")
        print(f"\n  {len(VIOLATIONS)} violation(s) found. Fix before committing.")
        return 1

    print(f"  ✓ Directory structure clean ({len(WARNINGS)} warning(s))")
    return 0


if __name__ == "__main__":
    sys.exit(main())
