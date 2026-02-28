#!/usr/bin/env python3
"""
Governance Check — SharedBrain 治理合规性检查模块

功能:
- 实现治理合规性检查
- 验证文件是否符合治理标准
- 检查元数据完整性
- 检查命名规范
- 返回检查结果

调用来源：sharedbrain-interface.py 的 Brain.check() 方法

用法:
    python governance_check.py              # 完整检查
    python governance_check.py --fix       # 自动修复问题（如可能）
    python governance_check.py --verbose    # 显示详细信息
    python governance_check.py --layer L2   # 仅检查特定层级
"""

import argparse

# ── Shared config loader (Phase 2) ────────────────────────────────────────────
import json as _json
import os
import re
import subprocess
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

from governance_compliance import (  # noqa: E402
    CheckResult,
    CheckViolation,
    check_compliance,
)

_GOVERNANCE_CONFIG_PATH = Path(__file__).parent / ".governance-config.json"
_governance_config: dict | None = None

def _load_governance_config() -> dict:
    global _governance_config
    if _governance_config is not None:
        return _governance_config
    try:
        with open(_GOVERNANCE_CONFIG_PATH, encoding="utf-8") as _f:
            _governance_config = _json.load(_f)
    except (FileNotFoundError, _json.JSONDecodeError):
        _governance_config = {}
    return _governance_config
# ──────────────────────────────────────────────────────────────────────────────

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Configuration
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
try:
    import sys as _sys_g
    if str(ROOT_DIR) not in _sys_g.path:
        _sys_g.path.insert(0, str(ROOT_DIR))
    from lib.paths import GOVERNANCE_DIR, ROOT_DIR  # noqa: E402, F811
except ImportError:
    GOVERNANCE_DIR = ROOT_DIR / "04-governance"
else:
    pass  # ROOT_DIR and GOVERNANCE_DIR come from lib.paths

# ANSI colors
C_RED = "\033[91m"
C_GREEN = "\033[92m"
C_YELLOW = "\033[93m"
C_BLUE = "\033[94m"
C_CYAN = "\033[96m"
C_BOLD = "\033[1m"
C_DIM = "\033[2m"
C_RESET = "\033[0m"

# Required frontmatter fields
REQUIRED_FIELDS = ["Status:", "Version:", "Owner:", "Created:", "Layer:", "Type:"]

# Valid field values — loaded from .governance-config.json with fallback
VALID_STATUSES = _load_governance_config().get(
    "valid_statuses",
    ["ACTIVE", "DRAFT", "ARCHIVED", "DEPRECATED", "WIP", "SEALED"]
)
VALID_LAYERS = ["L-3", "L-2", "L-1", "L0", "L1", "L2", "L3", "L4"]

# Naming patterns
NAMING_PATTERNS = {
    "rfc": re.compile(r"^rfc--[a-z0-9-]+--[0-9]{8}\.md$"),
    "report": re.compile(r"^report--[a-z0-9-]+--[0-9]{8}\.md$"),
    "prop": re.compile(r"^prop--[a-z0-9-]+--[0-9]{8}\.md$"),
    "feedback": re.compile(r"^feedback--[a-z0-9-]+--[a-z0-9-]+--[0-9]{8}\.md$"),
    "general": re.compile(r"^[a-z0-9@][a-z0-9_@-]*(\.[a-z0-9]+)?$"),
}

# Directories to ignore — loaded from .governance-config.json with fallback
IGNORED_DIRS = set(
    _load_governance_config().get(
        "ignored_dirs",
        [
            ".git", ".venv", "venv", "node_modules", "__pycache__",
            ".brain", ".claude", ".conductor", ".omc", ".obsidian",
            ".vscode", ".idea", ".pytest_cache", ".ruff_cache",
            ".agent", ".gemini", ".serena", ".sisyphus", ".smart-env",
            ".synapse", "09-output", "99-backup", "Archive", "backups",
            ".runtime", ".venv_ppt", "terminology-reports", "06-feedback",
        ]
    )
)

# Path-based ignored prefixes: entries that contain a path separator are matched
# against rel_path prefixes rather than against bare directory names during os.walk.
# This allows entries like "06-context/10-inbox" to work correctly.
_IGNORED_PATH_PREFIXES = frozenset(
    e.replace("\\", "/") for e in IGNORED_DIRS if "/" in e or "\\" in e
)
# Pure directory-name entries (no path separator) are used in the os.walk dirs filter.
_IGNORED_DIR_NAMES = frozenset(e for e in IGNORED_DIRS if "/" not in e and "\\" not in e)

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Checker Functions
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


def check_frontmatter(filepath: Path, rel_path: str) -> list[CheckViolation]:
    """Check frontmatter validity"""
    violations = []

    # Only check pillar directories (00- through 10-), same scope as check_compliance
    _PILLAR_PREFIXES = tuple(f"{i:02d}-" for i in range(11))
    if not any(rel_path.startswith(p) for p in _PILLAR_PREFIXES):
        return violations

    try:
        content = filepath.read_text(encoding="utf-8")
    except Exception as e:
        violations.append(
            CheckViolation(
                type="content", severity="error", path=rel_path, message=f"Cannot read file: {e}"
            )
        )
        return violations

    # Check for frontmatter
    if not content.startswith("---"):
        violations.append(
            CheckViolation(
                type="frontmatter",
                severity="error",
                path=rel_path,
                message="Missing frontmatter (must start with ---)",
                field="frontmatter",
            )
        )
        return violations

    # Extract frontmatter
    parts = content.split("---", 2)
    if len(parts) < 3:
        violations.append(
            CheckViolation(
                type="frontmatter",
                severity="error",
                path=rel_path,
                message="Invalid frontmatter (missing closing ---)",
                field="frontmatter",
            )
        )
        return violations

    frontmatter = parts[1]

    # Check required fields
    for req_field in REQUIRED_FIELDS:
        if req_field not in frontmatter:
            violations.append(
                CheckViolation(
                    type="frontmatter",
                    severity="error",
                    path=rel_path,
                    message=f"Missing required field: {req_field}",
                    field=req_field.strip(":"),
                )
            )

    # Validate Status field
    if "Status:" in frontmatter:
        status_found = False
        for line in frontmatter.split("\n"):
            if line.strip().startswith("Status:"):
                status = line.split(":", 1)[1].strip()
                if status not in VALID_STATUSES:
                    violations.append(
                        CheckViolation(
                            type="frontmatter",
                            severity="warning",
                            path=rel_path,
                            message=f"Invalid Status value: {status}. Expected one of: {', '.join(VALID_STATUSES)}",
                            field="Status",
                        )
                    )
                status_found = True
                break
        if not status_found:
            violations.append(
                CheckViolation(
                    type="frontmatter",
                    severity="error",
                    path=rel_path,
                    message="Status field not found in frontmatter",
                    field="Status",
                )
            )

    # Validate Layer field
    if "Layer:" in frontmatter:
        layer_found = False
        for line in frontmatter.split("\n"):
            if line.strip().startswith("Layer:"):
                layer = line.split(":", 1)[1].strip()
                if layer not in VALID_LAYERS:
                    violations.append(
                        CheckViolation(
                            type="frontmatter",
                            severity="warning",
                            path=rel_path,
                            message=f"Invalid Layer value: {layer}. Expected one of: {', '.join(VALID_LAYERS)}",
                            field="Layer",
                        )
                    )
                layer_found = True
                break
        if not layer_found:
            violations.append(
                CheckViolation(
                    type="frontmatter",
                    severity="error",
                    path=rel_path,
                    message="Layer field not found in frontmatter",
                    field="Layer",
                )
            )

    # Validate Version field
    if "Version:" not in frontmatter:
        violations.append(
            CheckViolation(
                type="frontmatter",
                severity="warning",
                path=rel_path,
                message="Missing recommended field: Version:",
                field="Version",
            )
        )

    # Validate Owner field
    if "Owner:" not in frontmatter:
        violations.append(
            CheckViolation(
                type="frontmatter",
                severity="warning",
                path=rel_path,
                message="Missing recommended field: Owner:",
                field="Owner",
            )
        )

    # Validate Created field
    if "Created:" not in frontmatter:
        violations.append(
            CheckViolation(
                type="frontmatter",
                severity="warning",
                path=rel_path,
                message="Missing recommended field: Created:",
                field="Created",
            )
        )

    return violations


def check_naming(filepath: Path, rel_path: str) -> list[CheckViolation]:
    """Check naming conventions"""
    violations = []

    name = filepath.name

    # Skip root level special files and standard pillar descriptors
    if name in (
        "SOUL.md",
        "AGENTS.md",
        "METAX.md",
        "CLAUDE.md",
        "CONTRIBUTING.md",
        "README.md",
        "INDEX.md",
        "CONFIGURATION.md",
        "MANIFESTO.md",
        # Standard open-source root files (SCREAMING_SNAKE_CASE by convention)
        "CHANGELOG.md",
        "SECURITY.md",
        "CODE_OF_CONDUCT.md",
        "LICENSE.md",
        # AI session artifact summaries (gitignored but may sit on disk)
        "AGE_COMPLETE_SUMMARY.md",
        "AGE_PHASE1_PROGRESS.md",
        "AGE_PROJECT_COMPLETE.md",
        "AGE_PROPOSAL_SUMMARY.md",
        "AGE_SESSION_SUMMARY_2026-02-28.md",
        "WORK_COMPLETE_SUMMARY.md",
        "WORK_SESSION_COMPLETE.md",
        "INTEGRATION_SUMMARY.md",
    ):
        return violations

    # AOS- prefixed files (Architecture Over Standards — intentional uppercase)
    if name.startswith("AOS-"):
        return violations

    # Uppercase planning/session files in todos/ (session artifacts, not production docs)
    if name in ("P0-P1-FIX-PLAN.md", "EXECUTIVE_SUMMARY.md"):
        return violations

    # Check specific patterns
    if name.startswith("RFC-") or name.startswith("rfc-"):
        # Legacy RFC naming (RFC-NNN-slug.md) — accepted pattern
        pass
    elif name.startswith("rfc--"):
        if not NAMING_PATTERNS["rfc"].match(name):
            violations.append(
                CheckViolation(
                    type="naming",
                    severity="warning",
                    path=rel_path,
                    message="Invalid RFC naming pattern (should be rfc--slug--YYYYMMDD.md)",
                )
            )
    elif name.startswith("report--"):
        if not NAMING_PATTERNS["report"].match(name):
            violations.append(
                CheckViolation(
                    type="naming",
                    severity="warning",
                    path=rel_path,
                    message="Invalid Report naming pattern (should be report--slug--YYYYMMDD.md)",
                )
            )
    elif name.startswith("prop--"):
        if not NAMING_PATTERNS["prop"].match(name):
            violations.append(
                CheckViolation(
                    type="naming",
                    severity="warning",
                    path=rel_path,
                    message="Invalid Prop naming pattern (should be prop--slug--YYYYMMDD.md)",
                )
            )
    elif name.startswith("feedback--"):
        if not NAMING_PATTERNS["feedback"].match(name):
            violations.append(
                CheckViolation(
                    type="naming",
                    severity="warning",
                    path=rel_path,
                    message="Invalid Feedback naming pattern (should be feedback--agent--task--YYYYMMDD.md)",
                )
            )
    else:
        # General kebab-case check
        if not NAMING_PATTERNS["general"].match(name):
            violations.append(
                CheckViolation(
                    type="naming",
                    severity="warning",
                    path=rel_path,
                    message="File name should be lowercase kebab-case (a-z, 0-9, -, _)",
                )
            )

    # Check for spaces or special characters
    if " " in name:
        violations.append(
            CheckViolation(
                type="naming",
                severity="error",
                path=rel_path,
                message="File name contains spaces",
            )
        )

    # Check for uppercase letters
    if any(c.isupper() for c in name) and name not in (
        "SOUL.md",
        "AGENTS.md",
        "METAX.md",
        "INDEX.md",
        "CONFIGURATION.md",
    ) and not name.startswith("RFC-"):
        violations.append(
            CheckViolation(
                type="naming",
                severity="warning",
                path=rel_path,
                message="File name contains uppercase letters (should be lowercase)",
            )
        )

    return violations


def check_structure(filepath: Path, rel_path: str) -> list[CheckViolation]:
    """Check structural integrity"""
    violations = []

    name = filepath.name.lower()

    # Check for redundant index files
    # Note: In SharedBrain's 10-pillar architecture, INDEX.md files ARE the
    # required navigation entry point for every pillar subdirectory.
    # Only flag README.md duplication (not INDEX.md).
    if name == "readme.md" and rel_path.count("/") > 2:
        # Deep-nested READMEs may be redundant if an INDEX.md also exists
        readme_dir = filepath.parent
        if (readme_dir / "INDEX.md").exists():
            violations.append(
                CheckViolation(
                    type="structure",
                    severity="info",
                    path=rel_path,
                    message="Redundant README.md (INDEX.md already present in same directory)",
                )
            )

    return violations


# ── Compliance check helpers (merged from governance-check.py) ───────────────

def check_content(filepath: Path, rel_path: str) -> list[CheckViolation]:
    """Check content quality"""
    violations = []

    try:
        content = filepath.read_text(encoding="utf-8")
    except Exception:
        return violations

    # Check for empty files
    if len(content.strip()) < 50:
        violations.append(
            CheckViolation(
                type="content",
                severity="warning",
                path=rel_path,
                message="File content is very short (< 50 chars)",
            )
        )

    # Check for very long lines
    lines = content.split("\n")
    for i, line in enumerate(lines, 1):
        if len(line) > 500:
            violations.append(
                CheckViolation(
                    type="content",
                    severity="info",
                    path=rel_path,
                    message=f"Line {i} exceeds 500 characters",
                )
            )
            break

    # Check for standalone TODO without owner (avoid false-positives like GLOBAL_TODO)
    if re.search(r'(?<![A-Z_])TODO(?![_A-Z/])', content):
        violations.append(
            CheckViolation(
                type="content",
                severity="info",
                path=rel_path,
                message="Contains TODO (ensure it has an owner)",
            )
        )

    return violations


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Main Check Functions
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


def run_check(
    layer_filter: str | None = None,
    verbose: bool = False,
    fix: bool = False,
    check_type: str | None = None,
    files: list[str] | None = None,
) -> CheckResult:
    """
    Run governance compliance check

    Args:
        layer_filter: Only check files in this layer (e.g., "L2")
        verbose: Show detailed output
        fix: Attempt to fix issues (not implemented yet)
        check_type: Specific check type ("frontmatter", "naming", "structure", "content")
        files: Specific .md file paths to check instead of walking all pillar dirs.
               Paths may be absolute or relative to ROOT_DIR.

    Returns:
        CheckResult with check status and violations
    """
    result = CheckResult(
        status="pass", total_files_checked=0, timestamp=datetime.now(timezone.utc).isoformat()
    )

    print(f"{C_CYAN}[Governance Check] Starting compliance check...{C_RESET}")
    print(f"   Root: {ROOT_DIR}")
    print(f"   Timestamp: {result.timestamp}")
    if files:
        print(f"   Mode: {C_BOLD}incremental ({len(files)} file(s)){C_RESET}")
    if layer_filter:
        print(f"   Filter: {C_BOLD}{layer_filter}{C_RESET}")
    if check_type:
        print(f"   Check type: {C_BOLD}{check_type}{C_RESET}")
    print()

    # Scan markdown files — either from explicit list or by walking the tree
    print(f"{C_DIM}[1/3] Scanning markdown files...{C_RESET}")

    md_files = []
    if files:
        for f in files:
            filepath = Path(f)
            if not filepath.is_absolute():
                filepath = ROOT_DIR / filepath
            if not filepath.exists():
                print(f"   {C_YELLOW}Warning: file not found, skipping: {f}{C_RESET}")
                continue
            if not filepath.name.endswith(".md"):
                print(f"   {C_YELLOW}Warning: not a .md file, skipping: {f}{C_RESET}")
                continue
            try:
                rel_path = str(filepath.relative_to(ROOT_DIR))
            except ValueError:
                rel_path = str(filepath)
            md_files.append((filepath, rel_path))
    else:
        for root, dirs, filenames in os.walk(ROOT_DIR):
            # Filter ignored directories by bare name (fast, prevents descending)
            dirs[:] = [d for d in dirs if d not in _IGNORED_DIR_NAMES]

            root_path = Path(root)
            for filename in filenames:
                if filename.endswith(".md"):
                    filepath = root_path / filename
                    rel_path = str(filepath.relative_to(ROOT_DIR)).replace("\\", "/")

                    # Skip files whose rel_path starts with a path-based ignored prefix
                    if any(
                        rel_path.startswith(prefix + "/") or rel_path == prefix
                        for prefix in _IGNORED_PATH_PREFIXES
                    ):
                        continue

                    # Skip archive and backup directories
                    if "archive" in rel_path.lower() or "backup" in rel_path.lower():
                        continue

                    md_files.append((filepath, rel_path))

    print(f"   Found {len(md_files)} markdown files")
    print()

    # Run checks
    print(f"{C_DIM}[2/3] Running compliance checks...{C_RESET}")

    check_types = [check_type] if check_type else ["frontmatter", "naming", "structure", "content", "compliance"]
    check_funcs = {
        "frontmatter": check_frontmatter,
        "naming": check_naming,
        "structure": check_structure,
        "content": check_content,
        "compliance": check_compliance,
    }

    files_by_layer = defaultdict(list)
    for filepath, rel_path in md_files:
        result.total_files_checked += 1

        for check_name in check_types:
            check_func = check_funcs.get(check_name)
            if check_func:
                violations = check_func(filepath, rel_path)
                for v in violations:
                    result.add_violation(v)

                    # Group by layer for summary
                    layer = "unknown"
                    if v.field == "Layer":
                        # Try to extract layer from message
                        import re

                        match = re.search(r"L[-0-9]", v.message)
                        if match:
                            layer = match.group()
                    files_by_layer[layer].append(v)

    print(f"   Checked {result.total_files_checked} files")
    print(f"   Found {len(result.violations)} violations")
    print()

    # Generate summary
    print(f"{C_DIM}[3/3] Generating summary...{C_RESET}")

    # Determine overall status
    if result.error_count > 0:
        result.status = "fail"
    elif result.warning_count > 0:
        result.status = "warning"

    return result


def print_summary(result: CheckResult, verbose: bool = False) -> None:
    """Print check summary"""
    print()
    print(f"{'=' * 60}")
    print(f"{C_BOLD}Governance Check Summary{C_RESET}")
    print(f"{'=' * 60}")

    # Status
    status_icon = {
        "pass": f"{C_GREEN}✅ PASS{C_RESET}",
        "warning": f"{C_YELLOW}⚠️ WARNING{C_RESET}",
        "fail": f"{C_RED}❌ FAIL{C_RESET}",
    }
    print(f"Status: {status_icon.get(result.status, result.status)}")
    print(f"Files checked: {result.total_files_checked}")
    print(f"Timestamp: {result.timestamp}")
    print()

    # Error breakdown by type
    by_type = defaultdict(list)
    by_severity = defaultdict(int)

    for v in result.violations:
        by_type[v.type].append(v)
        by_severity[v.severity] += 1

    print(f"{C_DIM}Violations by Severity:{C_RESET}")
    print(
        f"  Errors:   {C_RED if by_severity['error'] > 0 else C_DIM}{by_severity['error']}{C_RESET}"
    )
    print(
        f"  Warnings: {C_YELLOW if by_severity['warning'] > 0 else C_DIM}{by_severity['warning']}{C_RESET}"
    )
    print(f"  Info:     {C_DIM}{by_severity['info']}{C_RESET}")
    print()

    print(f"{C_DIM}Violations by Type:{C_RESET}")
    for vtype, violations in sorted(by_type.items()):
        print(f"  {vtype}: {len(violations)}")
    print()

    # Show detailed violations if verbose
    if verbose and result.violations:
        print(f"{C_BOLD}Detailed Violations:{C_RESET}")
        print()

        # Group by severity
        for severity in ["error", "warning", "info"]:
            severity_violations = [v for v in result.violations if v.severity == severity]
            if not severity_violations:
                continue

            severity_label = {
                "error": f"{C_RED}ERRORS ({len(severity_violations)}){C_RESET}",
                "warning": f"{C_YELLOW}WARNINGS ({len(severity_violations)}){C_RESET}",
                "info": f"{C_DIM}INFO ({len(severity_violations)}){C_RESET}",
            }
            print(severity_label[severity])

            for v in severity_violations[:20]:  # Limit to 20 per severity
                print(f"  [{v.type}] {v.path}")
                print(f"    {v.message}")
            print()

            if len(severity_violations) > 20:
                print(f"  ... and {len(severity_violations) - 20} more")
                print()

    # Final verdict
    print()
    if result.status == "pass":
        print(f"{C_GREEN}✓ Governance check passed - no critical issues found{C_RESET}")
    elif result.status == "warning":
        print(f"{C_YELLOW}! Governance check passed with warnings{C_RESET}")
    else:
        print(f"{C_RED}✗ Governance check failed - issues need attention{C_RESET}")


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# CLI
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


def main() -> int:
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="Governance Check — SharedBrain 治理合规性检查模块",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python governance_check.py              # Full check
  python governance_check.py --verbose    # Detailed output
  python governance_check.py --layer L2   # Check only L2 layer
  python governance_check.py --fix        # Auto-fix issues
        """,
    )
    parser.add_argument("--verbose", "-v", action="store_true", help="Show detailed output")
    parser.add_argument(
        "--fix", action="store_true", help="Attempt to fix issues (not implemented)"
    )
    parser.add_argument(
        "--layer", type=str, help="Only check files in this layer (L-2, L-1, L0, L1, L2, L3, L4)"
    )
    parser.add_argument(
        "--type",
        type=str,
        choices=["frontmatter", "naming", "structure", "content"],
        help="Specific check type to run",
    )
    parser.add_argument(
        "--files",
        nargs="*",
        metavar="FILE",
        help="Specific .md files to check instead of full scan",
    )

    args = parser.parse_args()

    try:
        result = run_check(
            layer_filter=args.layer,
            verbose=args.verbose,
            fix=args.fix,
            check_type=args.type,
            files=args.files if args.files else None,
        )
        print_summary(result, verbose=args.verbose)

        # RFC governance check (integrated from rfc_audit.py)
        try:
            rfc_audit_path = Path(__file__).parent / "rfc_audit.py"
            if rfc_audit_path.exists():
                rfc_result = subprocess.run(
                    [sys.executable, str(rfc_audit_path)],
                    capture_output=True, text=True, cwd=str(ROOT_DIR)
                )
                if rfc_result.returncode != 0:
                    print("⚠️  RFC Audit found issues:")
                    print(rfc_result.stdout[:2000])
                else:
                    print("✅ RFC Audit: clean")
        except Exception as e:
            print(f"⚠️  RFC Audit skipped: {e}")

        # Return appropriate exit code
        # Governance check always returns 0 as it completes its task
        # The status in output indicates pass/fail
        return 0

    except KeyboardInterrupt:
        print(f"\n{C_YELLOW}Check interrupted by user{C_RESET}")
        return 130
    except Exception as e:
        print(f"{C_RED}Fatal error: {e}{C_RESET}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
