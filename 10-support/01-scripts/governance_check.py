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
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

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
    "general": re.compile(r"^[a-z0-9@]+(-[a-z0-9]+)*(\.[a-z0-9]+)?$"),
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
            ".runtime", ".venv_ppt",
        ]
    )
)

# ── Compliance check constants (merged from governance-check.py) ────────────
COMPLIANCE_REQUIRED_KEYS = {"Status", "Version", "Owner", "Authority"}

META_MECHANISM_ENFORCEMENT_DATE = (2026, 2, 16)

META_MECHANISM_REFERENCES = [
    "06-context/30-areas/rfc/active/rfc--discussion-to-protocol-mechanism--20260216.md",
    "06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md",
]

META_MECHANISM_TARGET_TYPES = ["rfc", "protocol", "governance", "standard"]
# ──────────────────────────────────────────────────────────────────────────────


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Data Structures
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


@dataclass
class CheckViolation:
    """A single violation found during check"""

    type: str  # "frontmatter", "naming", "structure", "content"
    severity: str  # "error", "warning", "info"
    path: str
    message: str
    field: str | None = None


@dataclass
class CheckResult:
    """Result of governance check"""

    status: str  # "pass", "warning", "fail"
    total_files_checked: int
    violations: list[CheckViolation] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    timestamp: str = ""

    def add_violation(self, v: CheckViolation) -> None:
        self.violations.append(v)

    @property
    def error_count(self) -> int:
        return sum(1 for v in self.violations if v.severity == "error")

    @property
    def warning_count(self) -> int:
        return sum(1 for v in self.violations if v.severity == "warning")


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
    ):
        return violations

    # Check specific patterns
    if name.startswith("rfc--"):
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
    ):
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
    if name in ("index.md", "readme.md") and rel_path.count("/") > 1:
        # Nested index files are often redundant
        violations.append(
            CheckViolation(
                type="structure",
                severity="info",
                path=rel_path,
                message="Redundant nested index file (consider removing)",
            )
        )

    return violations


# ── Compliance check helpers (merged from governance-check.py) ───────────────

def _parse_metadata_any_format(content: str) -> dict[str, str]:
    """Parse metadata from both YAML frontmatter and inline **Key**: Value format."""
    import re as _re
    metadata: dict[str, str] = {}
    lines = content.split("\n")

    # Try YAML frontmatter first
    if content.startswith("---"):
        parts = content.split("---", 2)
        if len(parts) >= 3:
            fm = parts[1]
            for line in fm.split("\n"):
                m = _re.match(r"^([A-Za-z_]+)\s*:\s*(.+)$", line.strip())
                if m:
                    metadata[m.group(1).strip()] = m.group(2).strip().strip("'\"")
            if metadata:
                # Some files have a second frontmatter block further down (e.g. knowledge
                # distillation files). If Authority is still missing, scan first 40 lines
                # with a loose regex to catch it from a secondary block.
                if "Authority" not in metadata:
                    for line in lines[:40]:
                        am = _re.match(r"Authority:\s*(.+)", line.strip())
                        if am:
                            metadata["Authority"] = am.group(1).strip().strip("'\"")
                            break
                return metadata

    # Fallback: inline **Key**: Value in first 20 lines
    for line in lines[:20]:
        clean = line.strip()
        if clean.startswith("> "):
            clean = clean[2:]
        m = _re.match(r"\*\*([^\*]+)\*\*:\s*(.+)", clean)
        if m:
            metadata[m.group(1).strip()] = m.group(2).strip()
        else:
            m2 = _re.match(r"([^:]+):\s*(.+)", clean)
            if m2 and not clean.startswith("-"):
                metadata[m2.group(1).strip()] = m2.group(2).strip()
    return metadata


def _parse_contract_rules(contract_path: Path) -> list[dict]:
    """Parse section-presence rules from a _contract.md file."""
    import re as _re
    rules: list[dict] = []
    try:
        content = contract_path.read_text(encoding="utf-8")
    except Exception:
        return rules

    section_match = _re.search(
        r"(?:Content Structure|内容结构)([\s\S]+?)(?:##|$)", content, _re.IGNORECASE
    )
    if not section_match:
        return rules

    section_content = section_match.group(1)
    for m in _re.finditer(r"-\s*\*\*([^\*]+)\*\*", section_content):
        raw = m.group(1)
        clean = raw.replace("（", "(").replace("）", ")")
        main_kw = clean.split("(")[0].strip()
        aliases = [main_kw]
        if "(" in clean:
            alias_part = clean.split("(")[1].strip(")")
            parts = _re.split(r"[,，\s]+(?:or|或)?[\s]*", alias_part)
            aliases.extend([p.strip() for p in parts if p.strip()])
        rules.append({"type": "section_check", "keywords": aliases})
    return rules


def _requires_meta_mechanism(metadata: dict[str, str]) -> bool:
    """Return True if this file type/date requires a meta-mechanism reference."""
    type_value = str(metadata.get("Type", "")).lower()
    if not any(t in type_value for t in META_MECHANISM_TARGET_TYPES):
        return False
    created_raw = metadata.get("Created", "")
    import re as _re
    m = _re.match(r"(\d{4})-(\d{2})-(\d{2})", str(created_raw).strip("'\" "))
    if not m:
        return False
    created = tuple(int(x) for x in m.groups())
    return created >= META_MECHANISM_ENFORCEMENT_DATE


def _has_meta_mechanism_ref(content: str) -> bool:
    """Return True if the content already contains a meta-mechanism reference."""
    if "未适用元机制族" in content:
        return True
    return any(ref in content for ref in META_MECHANISM_REFERENCES)
# ──────────────────────────────────────────────────────────────────────────────


def check_compliance(filepath: Path, rel_path: str) -> list[CheckViolation]:
    """Check Authority field, meta-mechanism references, and contract section rules.

    Merged from governance-check.py (hyphen) — covers compliance checks not
    included in the structural frontmatter/naming/structure/content checks.

    Scope matches the original hyphen version: only pillar directories (00- through 10-)
    and excludes README.md / INDEX.md / AGENTS.md and underscore-prefixed files.
    """
    violations = []

    # Mirror hyphen version scope: only pillar dirs, skip special filenames
    _PILLAR_PREFIXES = tuple(f"{i:02d}-" for i in range(11))
    if not any(rel_path.startswith(p) for p in _PILLAR_PREFIXES):
        return violations
    fname_lower = filepath.name.lower()
    if fname_lower in {"readme.md", "index.md", "agents.md"} or filepath.name.startswith("_"):
        return violations

    try:
        content = filepath.read_text(encoding="utf-8")
    except Exception:
        return violations

    metadata = _parse_metadata_any_format(content)

    # 1. Check for required compliance keys (especially Authority)
    missing = [k for k in COMPLIANCE_REQUIRED_KEYS if k not in metadata]
    for key in missing:
        violations.append(CheckViolation(
            type="compliance",
            severity="error",
            path=rel_path,
            message=f"Missing required compliance field: {key}",
            field=key,
        ))

    # 2. Check meta-mechanism reference for qualifying types
    if metadata and _requires_meta_mechanism(metadata):
        if not _has_meta_mechanism_ref(content):
            violations.append(CheckViolation(
                type="compliance",
                severity="error",
                path=rel_path,
                message=(
                    "Missing meta-mechanism reference "
                    "(EGMP Meta-Mechanisms required for RFC/Protocol/Governance/Standard "
                    "created \u22652026-02-16)"
                ),
                field="meta_mechanism",
            ))

    # 3. Check contract rules (_contract.md section presence)
    # Walk up from file's directory to find nearest _contract.md
    check_path = filepath.parent
    root = ROOT_DIR
    contract_file: Path | None = None
    while check_path >= root:
        potential = check_path / "_contract.md"
        if potential.exists():
            contract_file = potential
            break
        if check_path == root:
            break
        check_path = check_path.parent

    if contract_file:
        rules = _parse_contract_rules(contract_file)
        for rule in rules:
            if rule["type"] != "section_check":
                continue
            keywords = rule["keywords"]
            found = any(
                re.search(
                    rf"(?:#{{1,6}}|\*\*)\s*(?:[\d\.]+\s*)?{re.escape(kw)}",
                    content,
                    re.IGNORECASE,
                )
                for kw in keywords
            )
            if not found:
                violations.append(CheckViolation(
                    type="compliance",
                    severity="warning",
                    path=rel_path,
                    message=f"Missing required contract section: {keywords[0]}",
                    field="contract_section",
                ))

    return violations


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

    # Check for TODO without owner
    if "TODO" in content or "TODO:" in content:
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
) -> CheckResult:
    """
    Run governance compliance check

    Args:
        layer_filter: Only check files in this layer (e.g., "L2")
        verbose: Show detailed output
        fix: Attempt to fix issues (not implemented yet)
        check_type: Specific check type ("frontmatter", "naming", "structure", "content")

    Returns:
        CheckResult with check status and violations
    """
    result = CheckResult(
        status="pass", total_files_checked=0, timestamp=datetime.now(timezone.utc).isoformat()
    )

    print(f"{C_CYAN}[Governance Check] Starting compliance check...{C_RESET}")
    print(f"   Root: {ROOT_DIR}")
    print(f"   Timestamp: {result.timestamp}")
    if layer_filter:
        print(f"   Filter: {C_BOLD}{layer_filter}{C_RESET}")
    if check_type:
        print(f"   Check type: {C_BOLD}{check_type}{C_RESET}")
    print()

    # Scan all markdown files
    print(f"{C_DIM}[1/3] Scanning markdown files...{C_RESET}")

    md_files = []
    for root, dirs, files in os.walk(ROOT_DIR):
        # Filter ignored directories
        dirs[:] = [d for d in dirs if d not in IGNORED_DIRS]

        root_path = Path(root)
        for filename in files:
            if filename.endswith(".md"):
                filepath = root_path / filename
                rel_path = str(filepath.relative_to(ROOT_DIR))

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

    args = parser.parse_args()

    try:
        result = run_check(
            layer_filter=args.layer, verbose=args.verbose, fix=args.fix, check_type=args.type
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
