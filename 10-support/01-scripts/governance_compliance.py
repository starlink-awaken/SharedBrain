"""
governance_compliance.py — Compliance data types and checker for SharedBrain.

Extracted from governance_check.py to keep the main module under 800 lines.
Provides:
  - CheckViolation / CheckResult dataclasses
  - Compliance-specific constants
  - check_compliance() function (Authority, meta-mechanism, contract rules)
  - Helper parsers used by check_compliance
"""

import re
from dataclasses import dataclass, field
from pathlib import Path

# ── Root directory (resolved relative to this file's location) ────────────────
_ROOT_DIR = Path(__file__).resolve().parent.parent.parent
try:
    import sys as _sys
    if str(_ROOT_DIR) not in _sys.path:
        _sys.path.insert(0, str(_ROOT_DIR))
    from lib.paths import ROOT_DIR  # noqa: F401
except ImportError:
    ROOT_DIR = _ROOT_DIR

# ── Compliance constants ───────────────────────────────────────────────────────
COMPLIANCE_REQUIRED_KEYS: set[str] = {"Status", "Version", "Owner", "Authority"}

META_MECHANISM_ENFORCEMENT_DATE: tuple[int, int, int] = (2026, 2, 16)

META_MECHANISM_REFERENCES: list[str] = [
    "06-context/30-areas/rfc/active/rfc--discussion-to-protocol-mechanism--20260216.md",
    "06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md",
    "06-context/30-areas/rfc/sealed/pack--egmp-meta-mechanisms--20260216",
    "06-context/30-areas/rfc/sealed/rfc-egmp-meta-protocol-20260216.md",
]

META_MECHANISM_TARGET_TYPES: list[str] = ["rfc", "protocol", "governance", "standard"]


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Data Structures
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


@dataclass
class CheckViolation:
    """A single violation found during check"""

    type: str  # "frontmatter", "naming", "structure", "content", "compliance"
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
# Compliance Helpers
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


def _parse_metadata_any_format(content: str) -> dict[str, str]:
    """Parse metadata from both YAML frontmatter and inline **Key**: Value format."""
    metadata: dict[str, str] = {}
    lines = content.split("\n")

    # Try YAML frontmatter first
    if content.startswith("---"):
        parts = content.split("---", 2)
        if len(parts) >= 3:
            fm = parts[1]
            for line in fm.split("\n"):
                m = re.match(r"^([A-Za-z_]+)\s*:\s*(.+)$", line.strip())
                if m:
                    metadata[m.group(1).strip()] = m.group(2).strip().strip("'\"")
            if metadata:
                if "Authority" not in metadata:
                    for line in lines[:40]:
                        am = re.match(r"Authority:\s*(.+)", line.strip())
                        if am:
                            metadata["Authority"] = am.group(1).strip().strip("'\"")
                            break
                return metadata

    # Fallback: inline **Key**: Value in first 20 lines
    for line in lines[:20]:
        clean = line.strip()
        if clean.startswith("> "):
            clean = clean[2:]
        m = re.match(r"\*\*([^\*]+)\*\*:\s*(.+)", clean)
        if m:
            metadata[m.group(1).strip()] = m.group(2).strip()
        else:
            m2 = re.match(r"([^:]+):\s*(.+)", clean)
            if m2 and not clean.startswith("-"):
                metadata[m2.group(1).strip()] = m2.group(2).strip()
    return metadata


def _parse_contract_rules(contract_path: Path) -> list[dict]:
    """Parse section-presence rules from a _contract.md file."""
    rules: list[dict] = []
    try:
        content = contract_path.read_text(encoding="utf-8")
    except Exception:
        return rules

    section_match = re.search(
        r"(?:Content Structure|内容结构)([\s\S]+?)(?:##|$)", content, re.IGNORECASE
    )
    if not section_match:
        return rules

    section_content = section_match.group(1)
    for m in re.finditer(r"-\s*\*\*([^\*]+)\*\*", section_content):
        raw = m.group(1)
        clean = raw.replace("（", "(").replace("）", ")")
        main_kw = clean.split("(")[0].strip()
        aliases = [main_kw]
        if "(" in clean:
            alias_part = clean.split("(")[1].strip(")")
            parts = re.split(r"[,，\s]+(?:or|或)?[\s]*", alias_part)
            aliases.extend([p.strip() for p in parts if p.strip()])
        rules.append({"type": "section_check", "keywords": aliases})
    return rules


def _requires_meta_mechanism(metadata: dict[str, str]) -> bool:
    """Return True if this file type/date requires a meta-mechanism reference."""
    type_value = str(metadata.get("Type", "")).lower()
    if not any(t in type_value for t in META_MECHANISM_TARGET_TYPES):
        return False
    created_raw = metadata.get("Created", "")
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})", str(created_raw).strip("'\" "))
    if not m:
        return False
    created = tuple(int(x) for x in m.groups())
    return created >= META_MECHANISM_ENFORCEMENT_DATE


def _has_meta_mechanism_ref(content: str) -> bool:
    """Return True if the content already contains a meta-mechanism reference."""
    if "未适用元机制族" in content:
        return True
    return any(ref in content for ref in META_MECHANISM_REFERENCES)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Compliance Checker
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


def check_compliance(filepath: Path, rel_path: str) -> list[CheckViolation]:
    """Check Authority field, meta-mechanism references, and contract section rules.

    Merged from governance-check.py (hyphen) — covers compliance checks not
    included in the structural frontmatter/naming/structure/content checks.

    Scope matches the original hyphen version: only pillar directories (00- through 10-)
    and excludes README.md / INDEX.md / AGENTS.md and underscore-prefixed files.
    """
    violations = []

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
