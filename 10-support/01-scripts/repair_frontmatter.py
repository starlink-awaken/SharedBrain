#!/usr/bin/env python3
"""
Frontmatter Repair Script — Mass repair markdown files missing frontmatter

Usage:
    python repair_frontmatter.py                       # Show preview (dry run)
    python repair_frontmatter.py --dry-run            # Show preview only
    python repair_frontmatter.py --fix                # Apply fixes
    python repair_frontmatter.py --target root         # Fix specific directory
    python repair_frontmatter.py --priority            # Fix priority files first
"""

import os
import sys
from pathlib import Path
from datetime import datetime, timezone
from typing import Dict, List, Set, Tuple
import argparse

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Configuration
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

ROOT_DIR = Path(__file__).resolve().parent.parent.parent

# ANSI colors
C_RED = "\033[91m"
C_GREEN = "\033[92m"
C_YELLOW = "\033[93m"
C_BLUE = "\033[94m"
C_CYAN = "\033[96m"
C_BOLD = "\033[1m"
C_DIM = "\033[2m"
C_RESET = "\033[0m"

# Default frontmatter template
DEFAULT_FRONTMATTER = """---
Type: Documentation
Status: DRAFT
Version: 1.0
Owner: TBD
Created: 2026-02-20
Layer: L3
---
"""

# Priority files to fix first
PRIORITY_FILES = {
    "AGENTS.md": """---
Type: Knowledge
Status: ACTIVE
Version: 1.0
Owner: TBD
Created: 2026-02-20
Layer: L3
---
""",
    "INDEX.md": """---
Type: Navigation
Status: ACTIVE
Version: 1.0
Owner: TBD
Created: 2026-02-20
Layer: L3
---
""",
    "SOUL.md": """---
Type: Constitution
Status: ACTIVE
Version: 1.0
Owner: TBD
Created: 2026-02-20
Layer: L3
---
""",
}

# Special file type mappings
TYPE_MAPPINGS = {
    "README": "Documentation",
    "README.md": "Documentation",
    "CONTRIBUTING.md": "Documentation",
    "LICENSE": "Legal",
    "CLAUDE.md": "Configuration",
    "METAX.md": "Meta",
    "CONFIGURATION.md": "Configuration",
    "WIKI.md": "Documentation",
    "OPERATOR.md": "Documentation",
}

# Layer mappings based on directory structure
LAYER_MAPPINGS = {
    "00-origin": "L-2",
    "01-philosophy": "L-1",
    "02-heaven": "L0",
    "03-vision": "L1",
    "04-governance": "L2",
    "05-actors": "L3",
    "06-context": "L3",
    "07-memory": "L4",
    "08-infrastructure": "L4",
    "09-output": "L4",
    "10-support": "L4",
}

# Directories to ignore
IGNORED_DIRS = {
    ".git",
    ".venv",
    "node_modules",
    "__pycache__",
    ".brain",
    ".claude",
    ".obsidian",
    "99-backup",
    ".pytest_cache",
    ".ruff_cache",
    "archive",
    "backup",
}

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Functions
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


def detect_layer(filepath: Path) -> str:
    parts = filepath.parts
    for part in parts:
        if part in LAYER_MAPPINGS:
            return LAYER_MAPPINGS[part]
    return "L3"  # Default


def generate_frontmatter(filepath: Path, relative_path: str) -> str:
    filename = filepath.name

    # Check for priority files first
    if filename in PRIORITY_FILES:
        return PRIORITY_FILES[filename]

    # Determine Type
    file_type = "Documentation"
    if filename in TYPE_MAPPINGS:
        file_type = TYPE_MAPPINGS[filename]
    elif filename.startswith("rfc--"):
        file_type = "RFC"
    elif filename.startswith("report--"):
        file_type = "Report"
    elif filename.startswith("prop--"):
        file_type = "Proposal"

    # Determine Layer
    layer = detect_layer(filepath)

    # Determine Status
    status = "DRAFT"  # Default for new files

    # Generate frontmatter
    frontmatter = f"""---
Type: {file_type}
Status: {status}
Version: 1.0
Owner: TBD
Created: 2026-02-20
Layer: {layer}
---
"""

    return frontmatter


def needs_frontmatter(filepath: Path) -> bool:
    try:
        content = filepath.read_text(encoding="utf-8")
        # Check if file starts with ---
        return not content.strip().startswith("---")
    except Exception:
        return False


def check_required_fields(filepath: Path) -> Tuple[bool, List[str]]:
    """
    Check if frontmatter has all required fields

    Returns:
        (has_all_fields, missing_fields)
    """
    REQUIRED_FIELDS = ["Status:", "Version:", "Owner:", "Created:", "Layer:", "Type:"]

    try:
        content = filepath.read_text(encoding="utf-8")

        if not content.strip().startswith("---"):
            return False, []

        # Extract frontmatter
        parts = content.split("---", 2)
        if len(parts) < 3:
            return False, []

        frontmatter = parts[1]

        missing = []
        for field in REQUIRED_FIELDS:
            if field not in frontmatter:
                missing.append(field.strip(":"))

        return len(missing) == 0, missing

    except Exception:
        return False, []


def repair_file(filepath: Path, dry_run: bool = False) -> Tuple[bool, str]:
    """
    Repair a single file by adding frontmatter

    Returns:
        (success, message)
    """
    try:
        relative_path = str(filepath.relative_to(ROOT_DIR))

        # Check if frontmatter is needed or has missing fields
        has_frontmatter = not needs_frontmatter(filepath)
        has_all_fields, missing_fields = check_required_fields(filepath)

        if has_frontmatter and has_all_fields:
            return True, f"Already has valid frontmatter"

        original_content = filepath.read_text(encoding="utf-8")

        if not has_frontmatter:
            # No frontmatter at all, add complete frontmatter
            frontmatter = generate_frontmatter(filepath, relative_path)
            if dry_run:
                return True, f"Would add frontmatter"
            new_content = frontmatter + "\n" + original_content
        else:
            # Frontmatter exists but missing fields, parse and add missing ones
            parts = original_content.split("---", 2)
            existing_frontmatter = parts[1]
            body = parts[2] if len(parts) > 2 else ""

            # Add missing fields
            lines = existing_frontmatter.strip().split("\n")
            for field in missing_fields:
                value = ""
                if field == "Layer":
                    value = detect_layer(filepath)
                elif field == "Owner":
                    value = "TBD"
                elif field == "Created":
                    value = "2026-02-20"
                elif field == "Version":
                    value = "1.0"
                elif field == "Status":
                    value = "DRAFT"
                elif field == "Type":
                    value = "Documentation"

                lines.insert(
                    len(lines) - 1 if lines and "---" in lines[-1] else len(lines),
                    f"{field}: {value}",
                )

            if dry_run:
                return True, f"Would add fields: {', '.join(missing_fields)}"

            new_content = "---\n" + "\n".join(lines) + "\n---\n" + body

        if not dry_run:
            filepath.write_text(new_content, encoding="utf-8")

        if not has_frontmatter:
            return True, f"Added frontmatter"
        else:
            return True, f"Added fields: {', '.join(missing_fields)}"

    except Exception as e:
        return False, f"Error: {e}"


def scan_markdown_files(target_dirs: List[str] = None) -> List[Path]:
    """
    Scan for markdown files to repair

    Args:
        target_dirs: List of directory names to scan (relative to ROOT_DIR)

    Returns:
        List of file paths
    """
    md_files = []

    if target_dirs:
        # Scan specific directories
        for target in target_dirs:
            target_path = ROOT_DIR / target
            if target_path.is_file() and target_path.suffix == ".md":
                md_files.append(target_path)
            elif target_path.is_dir():
                for root, dirs, files in os.walk(target_path):
                    dirs[:] = [d for d in dirs if d not in IGNORED_DIRS]
                    root_path = Path(root)
                    for filename in files:
                        if filename.endswith(".md"):
                            md_files.append(root_path / filename)
    else:
        # Scan all directories
        for root, dirs, files in os.walk(ROOT_DIR):
            dirs[:] = [d for d in dirs if d not in IGNORED_DIRS]
            root_path = Path(root)
            for filename in files:
                if filename.endswith(".md"):
                    md_files.append(root_path / filename)

    return sorted(md_files)


def repair_files(
    files: List[Path], dry_run: bool = False, priority_only: bool = False
) -> Dict[str, List[str]]:
    """
    Repair multiple files

    Returns:
        Dictionary with results: {'fixed': [], 'skipped': [], 'errors': []}
    """
    results = {"fixed": [], "skipped": [], "errors": []}

    if priority_only:
        # Sort priority files first
        priority_names = set(PRIORITY_FILES.keys())
        files = sorted(files, key=lambda f: 0 if f.name in priority_names else 1)

    for filepath in files:
        relative_path = str(filepath.relative_to(ROOT_DIR))
        success, message = repair_file(filepath, dry_run=dry_run)

        if success and "Added frontmatter" in message or "Would add" in message:
            results["fixed"].append(relative_path)
        elif success:
            results["skipped"].append(relative_path)
        else:
            results["errors"].append(f"{relative_path}: {message}")

    return results


def print_summary(results: Dict[str, List[str]], dry_run: bool = False) -> None:
    print()
    print(f"{'=' * 60}")
    print(f"{C_BOLD}Frontmatter Repair Summary{C_RESET}")
    print(f"{'=' * 60}")
    print(f"Mode: {C_YELLOW}{'Dry Run (Preview)' if dry_run else 'Active (Fix Applied)'}{C_RESET}")
    print()

    print(f"{C_GREEN}Files to Fix:{C_RESET} {len(results['fixed'])}")
    print(f"{C_DIM}Already Valid:{C_RESET} {len(results['skipped'])}")
    print(f"{C_RED}Errors:{C_RESET} {len(results['errors'])}")
    print()

    if results["fixed"]:
        print(f"{C_BOLD}Files Requiring Frontmatter:{C_RESET}")
        for path in results["fixed"][:20]:  # Show first 20
            print(f"  ✓ {path}")
        if len(results["fixed"]) > 20:
            print(f"  ... and {len(results['fixed']) - 20} more")
        print()

    if results["errors"]:
        print(f"{C_RED}Errors Encountered:{C_RESET}")
        for error in results["errors"]:
            print(f"  ✗ {error}")
        print()


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Frontmatter Repair Script",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python repair_frontmatter.py                       # Show preview (dry run)
  python repair_frontmatter.py --fix                # Apply fixes
  python repair_frontmatter.py --target root        # Fix root directory only
  python repair_frontmatter.py --target AGENTS.md   # Fix specific file
  python repair_frontmatter.py --priority           # Fix priority files first
        """,
    )
    parser.add_argument("--fix", action="store_true", help="Apply fixes (default is dry run)")
    parser.add_argument("--dry-run", action="store_true", help="Show preview only (default)")
    parser.add_argument("--target", type=str, nargs="+", help="Target directories or files to fix")
    parser.add_argument(
        "--priority",
        action="store_true",
        help="Fix priority files first (AGENTS.md, INDEX.md, SOUL.md)",
    )

    args = parser.parse_args()

    # Default to dry run unless --fix is specified
    dry_run = not args.fix

    print(f"{C_CYAN}[Frontmatter Repair] Starting...{C_RESET}")
    print(f"   Root: {ROOT_DIR}")
    print(f"   Mode: {C_BOLD}{'Dry Run (Preview)' if dry_run else 'Active (Fix Applied)'}{C_RESET}")

    # Target specific directories/files
    target_dirs = args.target
    if args.priority:
        # Include priority files in target
        if not target_dirs:
            target_dirs = []
        for priority_file in PRIORITY_FILES.keys():
            priority_path = ROOT_DIR / priority_file
            if priority_path.exists():
                if priority_file not in (target_dirs or []):
                    if not target_dirs:
                        target_dirs = [priority_file]
                    else:
                        target_dirs.append(priority_file)

    # Scan for files
    print()
    print(f"{C_DIM}[1/2] Scanning markdown files...{C_RESET}")
    files = scan_markdown_files(target_dirs)
    print(f"   Found {len(files)} markdown files")
    print()

    # Repair files
    print(f"{C_DIM}[2/2] Checking frontmatter...{C_RESET}")
    results = repair_files(files, dry_run=dry_run, priority_only=args.priority)

    # Print summary
    print_summary(results, dry_run=dry_run)

    return 0


if __name__ == "__main__":
    sys.exit(main())
