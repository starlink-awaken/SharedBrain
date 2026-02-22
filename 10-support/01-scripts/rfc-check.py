#!/usr/bin/env python3
"""
RFC Check — Automated RFC Compliance Validator for SharedBrain

Validates RFC documents against SharedBrain governance standards:
1. Naming Convention (rfc--name--date.md)
2. Frontmatter Metadata (Status, Version, Owner, Created, Authority, etc.)
3. Document Structure (Executive Summary, Problem, Solution, Decision, etc.)
4. Type-specific sections based on RFC Type

Usage:
    python rfc_check.py [file_path]          # Check single RFC file
    python rfc_check.py --all                # Check all RFCs in active/archive
    python rfc_check.py --active             # Check only active RFCs
    python rfc_check.py --verbose            # Verbose output

Exit Codes:
    0 - All checks passed
    1 - One or more checks failed
    2 - Invalid arguments

Authority: 04-governance/03-standards/document-standard.md
Version: 2.0.0
Author: @Worker-Antigravity
Created: 2026-02-15
"""

import sys
import re
import os
from pathlib import Path
from typing import Dict, List, Tuple, Optional, Set

# Try to import yaml, fall back to manual parsing if not available
try:
    import yaml

    HAS_YAML = True
except ImportError:
    HAS_YAML = False

# ANSI color codes
GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
CYAN = "\033[96m"
RESET = "\033[0m"
BOLD = "\033[1m"


# ============================================================================
# CONFIGURATION
# ============================================================================

# Valid Status values for RFCs
VALID_STATUSES = {
    "DRAFT",
    "REVIEW",
    "APPROVED",
    "REJECTED",
    "IMPLEMENTED",
    "DEPRECATED",
    "SUPERSEDED",
    "PENDING_APPROVAL",
    "ENACTED",
    "ACTIVE",
    "ARCHIVED",
}

# Required frontmatter fields for all RFCs
REQUIRED_FRONTMATTER = {"Status", "Owner", "Created"}

# Recommended frontmatter fields (warning if missing)
RECOMMENDED_FRONTMATTER = {"Version", "Authority", "Type"}

# RFC Types and their required sections
RFC_TYPE_SECTIONS = {
    "RFC": {
        "required": [
            (r"^## 0\.", "§0 Executive Summary/Abstract"),
            (r"^## 1\.", "§1 Problem/Background"),
        ],
        "recommended": [
            (r"^## \d+\. (提案|Proposal|解决方案)", "Proposal/Solution section"),
            (r"^## \d+\. (决策|Decision|审议)", "Decision/Review section"),
        ],
    },
    "Protocol": {
        "required": [
            (r"^## 0\.", "§0 Abstract"),
            (r"^## \d+\. (定义|Definition)", "Definition section"),
        ],
        "recommended": [
            (r"^## \d+\. (流程|Process|Flow)", "Process/Flow section"),
        ],
    },
    "Standard": {
        "required": [
            (r"^## 0\.", "§0 Abstract"),
            (r"^## \d+\. (标准|Standard|规范)", "Standard definition section"),
        ],
        "recommended": [],
    },
    "default": {
        "required": [
            (r"^## 0\.", "§0 Executive Summary/Abstract"),
        ],
        "recommended": [],
    },
}

# Standard RFC structure sections (numbered)
STANDARD_SECTIONS = [
    (r"^## 0\.", "Executive Summary / 摘要"),
    (r"^## 1\.", "Problem Statement / 问题陈述 / 背景"),
    (r"^## 2\.", "Proposal / 提案 / 内容"),
    (r"^## 3\.", "Design / 设计 / 详细"),
    (r"^## 4\.", "Implementation / 实施 / 计划"),
    (r"^## 5\.", "Impact / 影响 / 分析"),
    (r"^## 6\.", "Risks / 风险"),
    (r"^## 7\.", "Alternatives / 替代方案"),
    (r"^## 8\.", "Decision / 决策 / 审议"),
    (r"^## 9\.", "References / 参考"),
    (r"^## 10\.", "Appendix / 附录"),
]


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================


def colorize(text: str, color: str) -> str:
    """Add color to text if terminal supports it."""
    if sys.stdout.isatty():
        return f"{color}{text}{RESET}"
    return text


def parse_frontmatter_manual(content: str) -> Tuple[Optional[Dict], str]:
    """Manually parse YAML frontmatter without external dependencies."""
    match = re.match(r"^---\s*\n(.*?)\n---\s*\n", content, re.DOTALL)
    if not match:
        return None, "No frontmatter found"

    frontmatter_text = match.group(1)
    result = {}

    for line in frontmatter_text.split("\n"):
        line = line.strip()
        if not line or line.startswith("#"):
            continue

        # Handle key: value format
        if ":" in line:
            key, _, value = line.partition(":")
            key = key.strip()
            value = value.strip()

            # Remove quotes if present
            if value.startswith('"') and value.endswith('"'):
                value = value[1:-1]
            elif value.startswith("'") and value.endswith("'"):
                value = value[1:-1]

            # Handle list values (simple)
            if value.startswith("[") and value.endswith("]"):
                value = [
                    v.strip().strip("'\"") for v in value[1:-1].split(",") if v.strip()
                ]

            result[key] = value

    return result, "OK"


def parse_frontmatter(content: str) -> Tuple[Optional[Dict], str]:
    """Parse YAML frontmatter using yaml library or manual parsing."""
    if HAS_YAML:
        match = re.match(r"^---\s*\n(.*?)\n---\s*\n", content, re.DOTALL)
        if not match:
            return None, "No frontmatter found"

        try:
            data = yaml.safe_load(match.group(1))
            if not isinstance(data, dict):
                return None, "Frontmatter is not a valid YAML mapping"
            return data, "OK"
        except yaml.YAMLError as e:
            return None, f"YAML parsing error: {str(e)[:50]}"
    else:
        return parse_frontmatter_manual(content)


def find_rfc_files(base_path: Path, scope: str = "all") -> List[Path]:
    """Find RFC files based on scope."""
    rfc_files = []

    search_dirs = []
    if scope in ("all", "active"):
        search_dirs.append(base_path / "06-context" / "01-rfc" / "active")
    if scope in ("all", "archive"):
        search_dirs.append(base_path / "06-context" / "01-rfc" / "archive")

    for search_dir in search_dirs:
        if search_dir.exists():
            # Find all .md files that match RFC pattern
            for md_file in search_dir.rglob("*.md"):
                # Skip README and non-RFC files
                if md_file.name.lower() in ("readme.md", "index.md"):
                    continue
                if md_file.name.startswith("rfc--") or md_file.parent.name == "reviews":
                    rfc_files.append(md_file)

    return sorted(rfc_files)


# ============================================================================
# VALIDATION FUNCTIONS
# ============================================================================


def validate_filename(filename: str) -> Tuple[bool, List[str]]:
    """
    Validate RFC filename follows convention: rfc--name--YYYYMMDD.md

    Returns: (is_valid, list_of_errors)
    """
    errors = []

    # Pattern: rfc--{slug}--{date}.md
    pattern = r"^rfc--[a-z0-9-]+--\d{8}\.md$"

    if not re.match(pattern, filename):
        errors.append(
            f"Filename '{filename}' does not match pattern 'rfc--name--YYYYMMDD.md'"
        )
        return False, errors

    # Extract and validate date
    date_match = re.search(r"--(\d{8})\.md$", filename)
    if date_match:
        date_str = date_match.group(1)
        # Basic date validation (YYYYMMDD)
        year = int(date_str[:4])
        month = int(date_str[4:6])
        day = int(date_str[6:8])

        if not (2020 <= year <= 2030):
            errors.append(f"Year {year} seems invalid in filename date")
        if not (1 <= month <= 12):
            errors.append(f"Month {month} is invalid in filename date")
        if not (1 <= day <= 31):
            errors.append(f"Day {day} is invalid in filename date")

    return len(errors) == 0, errors


def validate_frontmatter(frontmatter: Dict) -> Tuple[bool, List[str], List[str]]:
    """
    Validate RFC frontmatter metadata.

    Returns: (is_valid, errors, warnings)
    """
    errors = []
    warnings = []

    # Check required fields
    for field in REQUIRED_FRONTMATTER:
        if field not in frontmatter:
            errors.append(f"Missing required frontmatter field: {field}")
        elif not frontmatter[field]:
            errors.append(f"Empty required frontmatter field: {field}")

    # Check recommended fields
    for field in RECOMMENDED_FRONTMATTER:
        if field not in frontmatter:
            warnings.append(f"Missing recommended frontmatter field: {field}")

    # Validate Status field
    if "Status" in frontmatter:
        status = frontmatter["Status"]
        if isinstance(status, str) and status.upper() not in VALID_STATUSES:
            errors.append(
                f"Invalid Status '{status}'. Valid: {', '.join(sorted(VALID_STATUSES))}"
            )

    # Validate Owner format (@Role)
    if "Owner" in frontmatter:
        owner = frontmatter["Owner"]
        if isinstance(owner, str) and not owner.startswith("@"):
            warnings.append(
                f"Owner '{owner}' should start with '@' (e.g., @Worker-Antigravity)"
            )

    # Validate Created date format
    if "Created" in frontmatter:
        created = str(frontmatter["Created"])
        if not re.match(r"^\d{4}-\d{2}-\d{2}$", created):
            warnings.append(f"Created date '{created}' should be in YYYY-MM-DD format")

    # Check for superseded RFC
    if frontmatter.get("Status") == "SUPERSEDED":
        if "Superseded By" not in frontmatter:
            warnings.append("SUPERSEDED RFC should have 'Superseded By' field")

    return len(errors) == 0, errors, warnings


def validate_structure(
    content: str, rfc_type: Optional[str] = None
) -> Tuple[bool, List[str], List[str]]:
    """
    Validate RFC document structure.

    Returns: (is_valid, errors, warnings)
    """
    errors = []
    warnings = []

    # Get type-specific requirements
    type_config = RFC_TYPE_SECTIONS.get(rfc_type, RFC_TYPE_SECTIONS["default"])

    # Check required sections for type
    for pattern, description in type_config["required"]:
        if not re.search(pattern, content, re.MULTILINE):
            errors.append(f"Missing required section: {description}")

    # Check recommended sections for type
    for pattern, description in type_config["recommended"]:
        if not re.search(pattern, content, re.MULTILINE):
            warnings.append(f"Missing recommended section: {description}")

    # Check for standard RFC structure (at least §0 and §1)
    has_section_0 = bool(re.search(r"^## 0\.", content, re.MULTILINE))
    has_section_1 = bool(re.search(r"^## 1\.", content, re.MULTILINE))

    if not has_section_0:
        errors.append("Missing §0 (Executive Summary/Abstract)")

    # Count how many standard sections are present
    present_sections = 0
    for pattern, _ in STANDARD_SECTIONS:
        if re.search(pattern, content, re.MULTILINE):
            present_sections += 1

    if present_sections < 3:
        warnings.append(
            f"Only {present_sections} standard sections found. Consider using standard §0-§10 structure"
        )

    return len(errors) == 0, errors, warnings


def check_file(file_path: Path, verbose: bool = False) -> Tuple[bool, Dict]:
    """
    Perform all checks on a single RFC file.

    Returns: (passed, results_dict)
    """
    results = {
        "file": str(file_path),
        "filename_valid": True,
        "frontmatter_valid": True,
        "structure_valid": True,
        "errors": [],
        "warnings": [],
    }

    # 1. Validate filename
    filename_valid, filename_errors = validate_filename(file_path.name)
    results["filename_valid"] = filename_valid
    results["errors"].extend(filename_errors)

    # 2. Read and parse file
    try:
        content = file_path.read_text(encoding="utf-8")
    except Exception as e:
        results["errors"].append(f"Cannot read file: {e}")
        return False, results

    # 3. Parse frontmatter
    frontmatter, fm_error = parse_frontmatter(content)

    if frontmatter is None:
        results["frontmatter_valid"] = False
        results["errors"].append(f"Frontmatter parsing failed: {fm_error}")
    else:
        # Validate frontmatter
        rfc_type = frontmatter.get("Type", "RFC")
        fm_valid, fm_errors, fm_warnings = validate_frontmatter(frontmatter)
        results["frontmatter_valid"] = fm_valid
        results["errors"].extend(fm_errors)
        results["warnings"].extend(fm_warnings)

        if verbose and frontmatter:
            results["frontmatter_data"] = frontmatter

    # 4. Validate structure
    rfc_type = frontmatter.get("Type", "RFC") if frontmatter else "RFC"
    struct_valid, struct_errors, struct_warnings = validate_structure(content, rfc_type)
    results["structure_valid"] = struct_valid
    results["errors"].extend(struct_errors)
    results["warnings"].extend(struct_warnings)

    # Overall pass/fail
    passed = (
        results["filename_valid"]
        and results["frontmatter_valid"]
        and results["structure_valid"]
        and len(results["errors"]) == 0
    )

    return passed, results


def print_results(results: Dict, verbose: bool = False):
    """Print check results for a single file."""
    file_path = results["file"]
    passed = len(results["errors"]) == 0

    # File header
    if passed:
        print(f"{colorize('✅ PASS', GREEN)} {file_path}")
    else:
        print(f"{colorize('❌ FAIL', RED)} {file_path}")

    # Errors
    for error in results["errors"]:
        print(f"  {colorize('ERROR:', RED)} {error}")

    # Warnings
    for warning in results["warnings"]:
        print(f"  {colorize('WARN:', YELLOW)} {warning}")

    # Verbose details
    if verbose and "frontmatter_data" in results:
        fm = results["frontmatter_data"]
        print(f"  {colorize('Status:', CYAN)} {fm.get('Status', 'N/A')}")
        print(f"  {colorize('Owner:', CYAN)} {fm.get('Owner', 'N/A')}")
        print(f"  {colorize('Type:', CYAN)} {fm.get('Type', 'N/A')}")


def print_summary(all_results: List[Tuple[bool, Dict]]):
    """Print summary of all checks."""
    total = len(all_results)
    passed = sum(1 for p, _ in all_results if p)
    failed = total - passed

    total_errors = sum(len(r["errors"]) for _, r in all_results)
    total_warnings = sum(len(r["warnings"]) for _, r in all_results)

    print()
    print(colorize("=" * 60, CYAN))
    print(colorize("RFC CHECK SUMMARY", BOLD))
    print(colorize("=" * 60, CYAN))
    print(f"  Total RFCs checked: {total}")
    print(f"  {colorize('Passed:', GREEN)} {passed}")
    print(f"  {colorize('Failed:', RED)} {failed}")
    print(f"  Total errors: {total_errors}")
    print(f"  Total warnings: {total_warnings}")
    print(colorize("=" * 60, CYAN))

    if failed > 0:
        print(f"\n{colorize('Failed files:', RED)}")
        for passed, results in all_results:
            if not passed:
                print(f"  - {results['file']}")


# ============================================================================
# MAIN
# ============================================================================


def main():
    args = sys.argv[1:]

    if not args:
        print(__doc__)
        print(f"\n{colorize('Error:', RED)} No arguments provided")
        print("Usage: python rfc_check.py [file_path|--all|--active] [--verbose]")
        sys.exit(2)

    verbose = "--verbose" in args or "-v" in args
    args = [a for a in args if a not in ("--verbose", "-v")]

    # Determine base path
    base_path = Path(__file__).parent.parent.parent  # Go up to project root

    if "--all" in args:
        print(colorize("🔍 Checking all RFCs...", CYAN))
        rfc_files = find_rfc_files(base_path, "all")
    elif "--active" in args:
        print(colorize("🔍 Checking active RFCs...", CYAN))
        rfc_files = find_rfc_files(base_path, "active")
    elif args and not args[0].startswith("-"):
        # Single file mode
        file_path = Path(args[0])
        if not file_path.is_absolute():
            file_path = base_path / file_path

        if not file_path.exists():
            print(f"{colorize('❌ Error:', RED)} File not found: {file_path}")
            sys.exit(1)

        rfc_files = [file_path]
    else:
        print(f"{colorize('Error:', RED)} Unknown option: {args[0]}")
        print("Usage: python rfc_check.py [file_path|--all|--active] [--verbose]")
        sys.exit(2)

    if not rfc_files:
        print(f"{colorize('⚠️ No RFC files found', YELLOW)}")
        sys.exit(0)

    print(f"Found {len(rfc_files)} RFC file(s)\n")

    # Run checks
    all_results = []
    for rfc_file in rfc_files:
        passed, results = check_file(rfc_file, verbose)
        all_results.append((passed, results))
        print_results(results, verbose)
        print()

    # Print summary
    print_summary(all_results)

    # Exit with appropriate code
    total_failed = sum(1 for p, _ in all_results if not p)
    sys.exit(1 if total_failed > 0 else 0)


if __name__ == "__main__":
    main()
