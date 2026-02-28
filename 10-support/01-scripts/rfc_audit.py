#!/usr/bin/env python3
"""
RFC Audit & Prevention Tool
Location: 10-support/01-scripts/rfc_audit.py
Purpose: Scan RFC directories for governance violations and generate audit reports.

Detects:
  1. Missing YAML frontmatter (no --- block)
  2. Missing/invalid Status field in frontmatter
  3. Stale DRAFT/WIP files (not updated in >90 days — checked via git log)
  4. RFC ID numbering conflicts (duplicate IDs in 04-governance/01-rfc/)
  5. Files missing Authority field

Usage:
  python rfc_audit.py                    # Scan canonical RFC dirs
  python rfc_audit.py --scan-working-area  # Also scan 06-context/30-areas/rfc/
  python rfc_audit.py --fix              # Auto-fix missing Status (adds DRAFT)
  python rfc_audit.py --report           # Output JSON report
"""

import argparse
import json
import re
import subprocess
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Configuration
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

ROOT_DIR = Path(__file__).resolve().parent.parent.parent

VALID_STATUSES = {
    "DRAFT", "WIP", "REVIEW", "APPROVED", "ACTIVE", "IMPLEMENTED",
    "REJECTED", "SUPERSEDED", "ARCHIVED", "BLOCKED", "CLOSED",
    "REVISION", "FINAL", "PARTIALLY-IMPLEMENTED", "PLANNED",
    "DONE", "CANCELLED", "EXECUTING", "SEALED", "DEPRECATED",
}

CANONICAL_DIRS = [
    "04-governance/01-rfc",
    "04-governance/02-protocols",
    "03-vision/02-strategy",
    "09-output/01-reports",
]

WORKING_DIRS = [
    "06-context/30-areas/rfc",
]

# Files to skip during scanning
SKIP_FILES = {
    "RFC-REGISTRY.md",
    "RFC-TEMPLATE.md",
    "RFC-LIFECYCLE.md",
    "INDEX.md",
    "AGENTS.md",
}

# Directory name patterns to skip (session artifacts, temp reports)
SKIP_DIR_PATTERNS = {
    "post-soul-", "post_soul_", "soul-enhancement", "tool-integration",
    "archive", "legacy", "backup",
}

# DRAFT/WIP staleness threshold in days
STALE_THRESHOLD_DAYS = 90

# RFC ID pattern in filenames
# Match RFC IDs including optional single-uppercase-letter sub-RFC suffix (e.g. RFC-016-B)
# No IGNORECASE so that -B suffix is distinct from lowercase word separators like -beta
RFC_ID_PATTERN = re.compile(r"RFC-(\d+(?:-[A-Z])?)")


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Core Functions
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


def parse_frontmatter(path: Path) -> dict | None:
    """Parse YAML frontmatter between the first --- block.

    Returns a dict of key→value strings parsed from the frontmatter,
    or None if no valid frontmatter block is found.
    """
    try:
        content = path.read_text(encoding="utf-8")
    except Exception:
        return None

    lines = content.splitlines()
    if not lines or lines[0].strip() != "---":
        return None

    fm_lines = []
    for line in lines[1:]:
        if line.strip() == "---":
            break
        fm_lines.append(line)
    else:
        # No closing --- found
        return None

    metadata: dict = {}
    for line in fm_lines:
        if ":" in line:
            key, _, value = line.partition(":")
            key = key.strip()
            value = value.strip().strip("'\"")
            if key:
                metadata[key] = value

    return metadata


def _get_git_last_modified(path: Path, root: Path) -> datetime | None:
    """Return the last git commit datetime for a file, or None on failure."""
    try:
        result = subprocess.run(
            ["git", "log", "-1", "--format=%ci", "--", str(path)],
            capture_output=True,
            text=True,
            cwd=str(root),
            timeout=10,
        )
        output = result.stdout.strip()
        if not output:
            return None
        # git --format=%ci produces: "2024-01-15 10:30:00 +0800"
        # Parse with timezone awareness
        dt = datetime.fromisoformat(output)
        return dt
    except Exception:
        return None


def audit_file(path: Path, root: Path) -> list[dict]:
    """Audit a single markdown file for RFC governance violations.

    Returns a list of finding dicts, each containing:
      - file: relative path string
      - severity: "ERROR" | "WARN"
      - code: violation code string
      - message: human-readable description
    """
    findings: list[dict] = []
    try:
        rel_path = str(path.relative_to(root))
    except ValueError:
        rel_path = str(path)

    fm = parse_frontmatter(path)

    # FM-001: Missing frontmatter entirely
    if fm is None:
        findings.append({
            "file": rel_path,
            "severity": "ERROR",
            "code": "FM-001",
            "message": "Missing YAML frontmatter (no --- block found)",
        })
        return findings  # Can't check further without frontmatter

    # FM-002: Status field missing
    status = fm.get("Status")
    if status is None:
        findings.append({
            "file": rel_path,
            "severity": "ERROR",
            "code": "FM-002",
            "message": "Frontmatter present but Status field is missing",
        })
    elif status.upper() not in VALID_STATUSES:
        # FM-003: Status value not in VALID_STATUSES
        findings.append({
            "file": rel_path,
            "severity": "ERROR",
            "code": "FM-003",
            "message": (
                f"Status value '{status}' is not in VALID_STATUSES "
                f"(valid: {', '.join(sorted(VALID_STATUSES))})"
            ),
        })
    else:
        # ST-001: Stale DRAFT/WIP (only when status is valid)
        status_upper = status.upper()
        if status_upper in ("DRAFT", "WIP"):
            last_modified = _get_git_last_modified(path, root)
            if last_modified is not None:
                now = datetime.now(tz=last_modified.tzinfo or timezone.utc)
                age_days = (now - last_modified).days
                if age_days > STALE_THRESHOLD_DAYS:
                    findings.append({
                        "file": rel_path,
                        "severity": "WARN",
                        "code": "ST-001",
                        "message": (
                            f"Status is {status_upper} and file has not been updated "
                            f"in {age_days} days (threshold: {STALE_THRESHOLD_DAYS})"
                        ),
                    })

    # FM-004: Authority field missing
    if "Authority" not in fm:
        findings.append({
            "file": rel_path,
            "severity": "ERROR",
            "code": "FM-004",
            "message": "Authority field is missing from frontmatter",
        })

    return findings


def scan_dir(dir_path: Path, root: Path) -> list[dict]:
    """Recursively scan a directory for .md files and audit each one.

    Skips files listed in SKIP_FILES.
    Returns aggregated list of all findings.
    """
    findings: list[dict] = []
    if not dir_path.exists():
        return findings

    for md_file in sorted(dir_path.rglob("*.md")):
        if md_file.name in SKIP_FILES:
            continue
        # Skip directories matching session artifact patterns
        if any(pat in md_file.parent.name.lower() for pat in SKIP_DIR_PATTERNS):
            continue
        findings.extend(audit_file(md_file, root))

    return findings


def find_id_conflicts(root: Path) -> list[dict]:
    """Detect duplicate RFC IDs in 04-governance/01-rfc/.

    Parses RFC-NNN patterns from filenames and reports any ID that appears
    in more than one file.

    Returns list of finding dicts with code "ID-001".
    """
    rfc_dir = root / "04-governance" / "01-rfc"
    if not rfc_dir.exists():
        return []

    # Map: numeric ID string → list of file paths
    id_to_files: dict[str, list[Path]] = defaultdict(list)

    for md_file in sorted(rfc_dir.rglob("*.md")):
        if md_file.name in SKIP_FILES:
            continue
        match = RFC_ID_PATTERN.search(md_file.name)
        if match:
            rfc_id = match.group(1).lstrip("0") or "0"  # normalise leading zeros
            id_to_files[rfc_id].append(md_file)

    findings: list[dict] = []
    for rfc_id, files in sorted(id_to_files.items()):
        if len(files) > 1:
            conflicting = ", ".join(
                str(f.relative_to(root)) for f in files
            )
            findings.append({
                "file": conflicting,
                "severity": "ERROR",
                "code": "ID-001",
                "message": (
                    f"Duplicate RFC ID RFC-{rfc_id} found in {len(files)} files: "
                    f"{conflicting}"
                ),
            })

    return findings


def fix_missing_status(path: Path) -> bool:
    """If frontmatter exists but Status is missing, insert 'Status: DRAFT'.

    Returns True if the file was modified, False otherwise.
    """
    try:
        content = path.read_text(encoding="utf-8")
    except Exception:
        return False

    lines = content.splitlines(keepends=True)
    if not lines or lines[0].strip() != "---":
        return False  # No frontmatter to fix

    # Find closing ---
    closing_idx = None
    for i, line in enumerate(lines[1:], start=1):
        if line.strip() == "---":
            closing_idx = i
            break

    if closing_idx is None:
        return False  # Malformed frontmatter

    # Check if Status already present
    fm_lines = lines[1:closing_idx]
    for line in fm_lines:
        if re.match(r"^Status\s*:", line):
            return False  # Already has Status

    # Insert "Status: DRAFT" just before closing ---
    lines.insert(closing_idx, "Status: DRAFT\n")
    path.write_text("".join(lines), encoding="utf-8")
    return True


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Reporting
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


def _print_summary(
    findings: list[dict],
    id_findings: list[dict],
    scanned_files: int,
    scanned_dirs: int,
) -> None:
    """Print human-readable audit summary to stdout."""
    today = datetime.now().strftime("%Y-%m-%d")
    errors = [f for f in findings if f["severity"] == "ERROR"]
    warnings = [f for f in findings if f["severity"] == "WARN"]
    all_errors = errors + [f for f in id_findings if f["severity"] == "ERROR"]

    print(f"\nRFC Audit Report — {today}")
    print("══════════════════════════════")
    print(f"Scanned: {scanned_files} files in {scanned_dirs} directories")
    print(f"Findings: {len(all_errors)} ERROR, {len(warnings)} WARN")

    if all_errors:
        print("\nERRORS:")
        for f in all_errors:
            print(f"  [{f['code']}] {f['file']} — {f['message']}")

    if warnings:
        print("\nWARNINGS:")
        for f in warnings:
            print(f"  [{f['code']}] {f['file']} — {f['message']}")

    if not id_findings:
        print("\n✅ No ID conflicts detected.")
    else:
        print("\n❌ ID conflicts detected (see ERRORS above).")


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Entry Point
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


def main() -> int:
    parser = argparse.ArgumentParser(
        description="RFC Audit & Prevention Tool — scan RFC directories for governance violations",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument(
        "--scan-working-area",
        action="store_true",
        help="Also scan 06-context/30-areas/rfc/ (working area)",
    )
    parser.add_argument(
        "--fix",
        action="store_true",
        help="Auto-fix missing Status field (inserts 'Status: DRAFT')",
    )
    parser.add_argument(
        "--report",
        action="store_true",
        help="Output JSON report to stdout instead of human-readable table",
    )
    args = parser.parse_args()

    # Determine which directories to scan
    dirs_to_scan = list(CANONICAL_DIRS)
    if args.scan_working_area:
        dirs_to_scan.extend(WORKING_DIRS)

    all_findings: list[dict] = []
    total_files = 0

    for dir_rel in dirs_to_scan:
        dir_path = ROOT_DIR / dir_rel
        dir_findings = scan_dir(dir_path, ROOT_DIR)
        # Count scanned files (approximate: count .md files minus skipped)
        if dir_path.exists():
            total_files += sum(
                1 for f in dir_path.rglob("*.md") if f.name not in SKIP_FILES
            )
        all_findings.extend(dir_findings)

    # Auto-fix pass (before reporting)
    if args.fix:
        fixed_count = 0
        for finding in all_findings:
            if finding["code"] == "FM-002":
                target = ROOT_DIR / finding["file"]
                if fix_missing_status(target):
                    fixed_count += 1
                    print(f"🔧 Fixed: {finding['file']} — added Status: DRAFT")
        if fixed_count:
            print(f"\nFixed {fixed_count} file(s). Re-running audit...\n")
            # Re-scan after fixes
            all_findings = []
            for dir_rel in dirs_to_scan:
                dir_path = ROOT_DIR / dir_rel
                all_findings.extend(scan_dir(dir_path, ROOT_DIR))

    # ID conflict check (always runs, not affected by --fix)
    id_findings = find_id_conflicts(ROOT_DIR)

    # Output
    if args.report:
        report = {
            "generated": datetime.now().isoformat(),
            "scanned_dirs": dirs_to_scan,
            "scanned_files": total_files,
            "findings": all_findings + id_findings,
            "summary": {
                "errors": sum(
                    1 for f in all_findings + id_findings if f["severity"] == "ERROR"
                ),
                "warnings": sum(
                    1 for f in all_findings + id_findings if f["severity"] == "WARN"
                ),
            },
        }
        print(json.dumps(report, indent=2))
    else:
        _print_summary(all_findings, id_findings, total_files, len(dirs_to_scan))

    # Exit code: 1 if any ERROR found
    has_errors = any(
        f["severity"] == "ERROR" for f in all_findings + id_findings
    )
    return 1 if has_errors else 0


if __name__ == "__main__":
    sys.exit(main())
