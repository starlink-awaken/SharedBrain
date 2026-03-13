from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: organs/D-Logos/AGENTS.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Context Compiler ≡ Compiler
# 内涵 ≝ {Context, Compiler}
# 外延 ≝ {e | e ∈ D-Logos ∧ implements(e, ContextCompiler)}
# 功能 ⊢ {Context_Compiler, Init_Context, Validate_Compiler}
# =============================================================================

"""Context compiler — validates and compiles AGENTS.md files.

AGENTS.md files form the directory self-management system:
each directory gets an AGENTS.md that tells AI agents what to do there.

Usage:
    python3 -m organs.D_Logos.organs.context_compiler --validate [path]
    python3 -m organs.D_Logos.organs.context_compiler --find-missing
    python3 -m organs.D_Logos.organs.context_compiler --check-all
"""

import hashlib
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

# ---------------------------------------------------------------------------
# Schema constants
# ---------------------------------------------------------------------------

REQUIRED_SECTIONS = [
    "## 🗺️ 位置与职责",
    "## 📁 路由表",
    "## ✍️ 操作规范",
    "## 🔗 依赖关系",
    "## ✅ 验证与测试",
    "## 📚 文档位置",
    "## 🔄 如何更新本文件",
]

REQUIRED_FRONTMATTER_KEYS = ["Type", "Layer", "Domain", "Status", "Updated"]

VALID_TYPES = {"RootNavigator", "DomainNavigator", "ModuleNavigator", "LeafNavigator"}
VALID_LAYERS = {"L0", "L1", "L2", "L3"}

# Directories that SHOULD have AGENTS.md (top-level domains and key modules)
REQUIRED_AGENTS_DIRS = [
    ".",          # root
    "nucleus",
    "organs",
    "bos_daemon",
    "bin",
    "docs",
    "tests",
    "conductor",
    "config",
    "demos",
    # Nucleus sub-modules
    "nucleus/Z-Microkernel",
    "nucleus/Z-Core",
    "nucleus/Z-Spore",
    # Organ modules
    "organs/D-Gateway",
    "organs/D-Memory",
    "organs/D-Logos",
    "organs/D-Execution",
    "organs/D-Immunity",
    "organs/D-Genesis",
    "organs/D-Economy",
    "organs/D-Excretion",
    # Key tool dirs
    "bin/devtools",
    "bin/devtools/governance",
    # Key doc dirs
    "docs/50-reference",
    "docs/90-internal",
    "tests/unit",
    # Deep implementation layers (L3)
    "organs/D-Execution/organs",
    "organs/D-Memory/organs",
    "nucleus/Z-Core/L0-Genome",
    "nucleus/Z-Core/L1-Intent",
    "nucleus/Z-Core/L2-Law",
]

# ---------------------------------------------------------------------------
# Data classes
# ---------------------------------------------------------------------------

@dataclass
class ValidationIssue:
    """A single validation finding for an AGENTS.md file."""

    path: Path
    severity: str  # "error" | "warning"
    message: str

@dataclass
class AgentContextFile:
    """Parsed representation of an AGENTS.md file."""

    path: Path
    frontmatter: dict[str, Any]
    sections: list[str]
    content_hash: str

@dataclass
class ValidationResult:
    """Aggregated validation outcome for one AGENTS.md file."""

    issues: list[ValidationIssue] = field(default_factory=list)

    @property
    def is_valid(self) -> bool:
        return not any(i.severity == "error" for i in self.issues)

    @property
    def error_count(self) -> int:
        return sum(1 for i in self.issues if i.severity == "error")

    @property
    def warning_count(self) -> int:
        return sum(1 for i in self.issues if i.severity == "warning")

# ---------------------------------------------------------------------------
# Parser
# ---------------------------------------------------------------------------

def parse_agents_file(path: Path) -> AgentContextFile | None:
    """Parse an AGENTS.md file into structured data.

    Returns ``None`` if the file does not exist.
    """
    if not path.exists():
        return None

    content = path.read_text(encoding="utf-8")
    content_hash = hashlib.sha256(content.encode()).hexdigest()[:16]

    # Parse YAML frontmatter (simple key: value, no nested structures)
    frontmatter: dict[str, Any] = {}
    sections: list[str] = []
    if content.startswith("---"):
        end = content.find("---", 3)
        if end != -1:
            fm_text = content[3:end].strip()
            for line in fm_text.splitlines():
                if ":" in line:
                    k, _, v = line.partition(":")
                    frontmatter[k.strip()] = v.strip()

    # Extract all level-2 section headings
    sections = re.findall(r"^##\s+.+", content, re.MULTILINE)

    return AgentContextFile(
        path=path,
        frontmatter=frontmatter,
        sections=sections,
        content_hash=content_hash,
    )

# ---------------------------------------------------------------------------
# Validator
# ---------------------------------------------------------------------------

def validate_agents_file(path: Path) -> ValidationResult:
    """Validate a single AGENTS.md file against the schema.

    Checks:
    - File existence
    - Required frontmatter keys
    - Valid ``Type`` and ``Layer`` values
    - All required Chinese-headed sections are present
    """
    result = ValidationResult()

    if not path.exists():
        result.issues.append(ValidationIssue(path, "error", "AGENTS.md does not exist"))
        return result

    ctx = parse_agents_file(path)
    if ctx is None:
        result.issues.append(ValidationIssue(path, "error", "Failed to parse AGENTS.md"))
        return result

    # ── Frontmatter keys ───────────────────────────────────────────────────
    for key in REQUIRED_FRONTMATTER_KEYS:
        if key not in ctx.frontmatter:
            result.issues.append(
                ValidationIssue(path, "error", f"Missing frontmatter key: {key}")
            )

    # ── Type validity ──────────────────────────────────────────────────────
    if "Type" in ctx.frontmatter and ctx.frontmatter["Type"] not in VALID_TYPES:
        result.issues.append(
            ValidationIssue(
                path,
                "warning",
                f"Unknown Type: {ctx.frontmatter['Type']} (expected one of: {VALID_TYPES})",
            )
        )

    # ── Layer validity ─────────────────────────────────────────────────────
    if "Layer" in ctx.frontmatter and ctx.frontmatter["Layer"] not in VALID_LAYERS:
        result.issues.append(
            ValidationIssue(
                path,
                "error",
                f"Invalid Layer: {ctx.frontmatter['Layer']} (expected one of: {VALID_LAYERS})",
            )
        )

    # ── Required sections ──────────────────────────────────────────────────
    section_texts = [s.strip() for s in ctx.sections]
    for required in REQUIRED_SECTIONS:
        found = any(required.rstrip() in s for s in section_texts)
        if not found:
            result.issues.append(
                ValidationIssue(path, "error", f"Missing required section: {required}")
            )

    return result

# ---------------------------------------------------------------------------
# Directory helpers
# ---------------------------------------------------------------------------

def find_missing_contexts(root: Path) -> list[Path]:
    """Return a list of directories that should have AGENTS.md but don't.

    Only reports directories that actually exist on disk.
    """
    missing = []
    for rel_path in REQUIRED_AGENTS_DIRS:
        dir_path = root / rel_path
        agents_path = dir_path / "AGENTS.md"
        if dir_path.is_dir() and not agents_path.exists():
            missing.append(dir_path)
    return missing

def check_all_contexts(root: Path) -> dict[Path, ValidationResult]:
    """Validate every AGENTS.md found recursively under *root*.

    Hidden directories and ``__pycache__`` are skipped.
    """
    results: dict[Path, ValidationResult] = {}
    for agents_file in root.rglob("AGENTS.md"):
        # Skip hidden dirs and __pycache__
        if any(
            p.startswith(".") or p == "__pycache__"
            for p in agents_file.parts
        ):
            continue
        results[agents_file] = validate_agents_file(agents_file)
    return results

# ---------------------------------------------------------------------------
# CLI entry point
# ---------------------------------------------------------------------------

def main() -> None:
    import argparse
    import sys

    parser = argparse.ArgumentParser(
        description="AGENTS.md context compiler and validator"
    )
    parser.add_argument(
        "--validate",
        metavar="PATH",
        help="Validate a single AGENTS.md file (accepts file or parent directory)",
    )
    parser.add_argument(
        "--find-missing",
        action="store_true",
        help="Find required directories that are missing AGENTS.md",
    )
    parser.add_argument(
        "--check-all",
        action="store_true",
        help="Validate all AGENTS.md files discovered in the repo",
    )
    args = parser.parse_args()

    # Root is four levels up from this file: organs/D-Logos/organs/context_compiler.py
    root = Path(__file__).parent.parent.parent.parent  # → SharedBrain root

    if args.validate:
        path = Path(args.validate)
        if path.is_dir():
            path = path / "AGENTS.md"
        result = validate_agents_file(path)
        if result.is_valid:
            print(f"✅ {path}: valid ({result.warning_count} warnings)")
        else:
            print(
                f"❌ {path}: {result.error_count} errors, {result.warning_count} warnings"
            )
            for issue in result.issues:
                prefix = "  ❌" if issue.severity == "error" else "  ⚠️"
                print(f"{prefix} {issue.message}")
        sys.exit(0 if result.is_valid else 1)

    elif args.find_missing:
        missing = find_missing_contexts(root)
        if missing:
            print(f"⚠️  {len(missing)} directories missing AGENTS.md:")
            for p in missing:
                print(f"  - {p.relative_to(root)}")
        else:
            print("✅ All required directories have AGENTS.md")
        sys.exit(len(missing))

    elif args.check_all:
        results = check_all_contexts(root)
        total = len(results)
        errors = sum(1 for r in results.values() if not r.is_valid)
        print(f"\nAGENTS.md validation: {total} files checked, {errors} with errors\n")
        for path, result in sorted(results.items()):
            if not result.is_valid:
                rel = path.relative_to(root)
                print(f"❌ {rel}: {result.error_count} errors")
                for issue in result.issues:
                    if issue.severity == "error":
                        print(f"   • {issue.message}")
        sys.exit(1 if errors > 0 else 0)

    else:
        parser.print_help()

if __name__ == "__main__":
    main()
