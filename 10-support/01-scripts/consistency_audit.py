#!/usr/bin/env python3
"""
Consistency Audit — SharedBrain 系统一致性审计模块

功能:
- 实现系统一致性审计
- 检查 10 柱架构一致性
- 验证文件完整性
- 检查层级依赖关系
- 生成审计报告

调用来源：sharedbrain-interface.py 的 Brain.audit() 方法

用法:
    python consistency_audit.py              # 完整审计
    python consistency_audit.py --verbose    # 显示详细信息
    python consistency_audit.py --layer L2   # 仅审计特定层级
    python consistency_audit.py --json       # JSON 格式输出
"""

import argparse
import json
import os
import re
import sys
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Configuration
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

_ROOT_BOOTSTRAP = Path(__file__).resolve().parent.parent.parent
import sys as _sys  # noqa: E402

if str(_ROOT_BOOTSTRAP) not in _sys.path:
    _sys.path.insert(0, str(_ROOT_BOOTSTRAP))
try:
    from lib.paths import HIVE_CORE_DB, ROOT_DIR  # noqa: E402, F401
except ImportError:
    ROOT_DIR = _ROOT_BOOTSTRAP
    HIVE_CORE_DB = ROOT_DIR / "HIVE_CORE.db"

# 10 柱架构定义
PILLARS = {
    "00-origin": "Origin & Meta-Architecture (L-2, L-1)",
    "01-philosophy": "Philosophy & Theory (L-1)",
    "02-heaven": "Heaven &天道 (L0)",
    "03-vision": "Vision & Roadmap (L1)",
    "04-governance": "Governance & Standards (L2)",
    "05-actors": "Actors & Agents (L3)",
    "06-context": "Context & Memory (L3)",
    "07-memory": "Memory & Knowledge (L3, L4)",
    "08-infrastructure": "Infrastructure & Systems (L3, L4)",
    "09-output": "Output & Artifacts (L4)",
    "10-support": "Support & Operations (L4)",
}

# ANSI colors
C_RED = "\033[91m"
C_GREEN = "\033[92m"
C_YELLOW = "\033[93m"
C_BLUE = "\033[94m"
C_CYAN = "\033[96m"
C_BOLD = "\033[1m"
C_DIM = "\033[2m"
C_RESET = "\033[0m"

# Layer order for dependency checking
LAYER_ORDER = ["L-2", "L-1", "L0", "L1", "L2", "L3", "L4"]

# Directories to ignore
IGNORED_DIRS = {
    "node_modules", ".venv", ".venv_ppt", "venv", "env", "__pycache__", ".pytest_cache", ".ruff_cache",
    ".git", ".idea", ".vscode", ".serena", ".agent", ".gemini", ".claudecode",
    "99-backup", "backups", "Archive", "09-output", ".runtime"
}


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Data Structures
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

@dataclass
class AuditIssue:
    """A single audit issue"""
    category: str  # "layer_violation", "link", "naming", "metadata", "structure"
    severity: str  # "critical", "warning", "info"
    path: str
    message: str
    details: str | None = None


@dataclass
class AuditResult:
    """Result of consistency audit"""
    status: str  # "pass", "warning", "fail"
    total_files: int = 0
    issues: list[AuditIssue] = field(default_factory=list)
    layer_stats: dict[str, int] = field(default_factory=dict)
    timestamp: str = ""

    def add_issue(self, issue: AuditIssue) -> None:
        self.issues.append(issue)

    @property
    def critical_count(self) -> int:
        return sum(1 for i in self.issues if i.severity == "critical")

    @property
    def warning_count(self) -> int:
        return sum(1 for i in self.issues if i.severity == "warning")


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Helper Functions
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def load_layermap() -> dict[str, Any]:
    """Load the full layermap configuration"""
    layermap_path = ROOT_DIR / ".layermap.yaml"
    if not layermap_path.exists():
        return {}

    try:
        with open(layermap_path, encoding="utf-8") as f:
            return yaml.safe_load(f)
    except Exception:
        return {}


def resolve_layer(rel_path: str, layer_map_config: dict[str, Any]) -> str:
    """Resolve a file path to its layer using full config"""
    import fnmatch

    if not layer_map_config:
        return "L4"

    # 1. Check Exceptions
    ignored = layer_map_config.get("exceptions", {}).get("ignored", [])
    for pattern in ignored:
        if fnmatch.fnmatch(rel_path, pattern):
            return "L4"

    readonly = layer_map_config.get("exceptions", {}).get("readonly", [])
    for pattern in readonly:
        if fnmatch.fnmatch(rel_path, pattern):
            return "L4"

    # 2. Check Layer Mapping
    mapping = layer_map_config.get("layer_mapping", {})
    layers = ["L-2", "L-1", "L0", "L1", "L2", "L3", "L4"]

    for layer in layers:
        patterns = mapping.get(layer, [])
        if patterns:
            for pattern in patterns:
                if fnmatch.fnmatch(rel_path, pattern):
                    return layer

    # 3. Default based on directory
    first_dir = rel_path.split("/")[0]
    directory_map = {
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

    return directory_map.get(first_dir, "L4")


def get_pillar(rel_path: str) -> str:
    """Get the pillar (top-level directory) for a path"""
    first_dir = rel_path.split("/")[0]
    return first_dir if first_dir in PILLARS else "unknown"


def extract_links(content: str) -> list[str]:
    """Extract markdown links from content"""
    # Remove code blocks
    content = re.sub(r"```[\s\S]*?```", "", content)
    content = re.sub(r"`[^`]+`", "", content)

    # Find links
    links = re.findall(r"\[([^\]]+)\]\(([^)]+)\)", content)
    return [link[1] for link in links]


def is_valid_layer_reference(layer: str) -> bool:
    """Check if a layer string is valid"""
    return layer in LAYER_ORDER


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Audit Functions
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def audit_pillar_structure(result: AuditResult) -> None:
    """Audit the 10-pillar directory structure"""
    print(f"{C_DIM}[1/5] Auditing pillar structure...{C_RESET}")

    missing_pillars = []
    for pillar in PILLARS.keys():
        pillar_path = ROOT_DIR / pillar
        if not pillar_path.exists():
            missing_pillars.append(pillar)

    if missing_pillars:
        result.add_issue(AuditIssue(
            category="structure",
            severity="critical",
            path="root",
            message=f"Missing pillars: {', '.join(missing_pillars)}"
        ))

    print(f"   Found {len(PILLARS)} pillars defined, {len(missing_pillars)} missing")


def audit_layer_mapping(result: AuditResult) -> None:
    """Audit layer mapping consistency"""
    print(f"{C_DIM}[2/5] Auditing layer mapping...{C_RESET}")

    layer_map = load_layermap()
    if not layer_map:
        result.add_issue(AuditIssue(
            category="metadata",
            severity="warning",
            path=".layermap.yaml",
            message="No layer mapping found in .layermap.yaml"
        ))
        print(f"   {C_YELLOW}Warning: No layer mapping configured{C_RESET}")
        return

    print(f"   Loaded {len(layer_map)} layer mapping rules")


def audit_file_layers(result: AuditResult) -> None:
    """Audit file layer assignments"""
    print(f"{C_DIM}[3/5] Auditing file layer assignments...{C_RESET}")

    layer_map = load_layermap()
    layer_counts = defaultdict(int)

    for root, dirs, files in os.walk(ROOT_DIR):
        # Skip hidden, backup, and environment directories
        dirs[:] = [d for d in dirs if d not in IGNORED_DIRS and not d.startswith(".")]

        root_path = Path(root)
        for filename in files:
            if not filename.endswith(".md"):
                continue

            filepath = root_path / filename
            rel_path = str(filepath.relative_to(ROOT_DIR))

            # Skip archive directories
            if "archive" in rel_path.lower():
                continue

            # Check if file has valid layer in frontmatter
            try:
                content = filepath.read_text(encoding="utf-8")
            except Exception:
                continue

            layer = "unknown"

            # Extract layer from frontmatter
            if content.startswith("---"):
                parts = content.split("---", 2)
                if len(parts) >= 2:
                    frontmatter = parts[1]
                    for line in frontmatter.split("\n"):
                        if line.strip().startswith("Layer:"):
                            layer = line.split(":", 1)[1].strip()
                            break

            if layer != "unknown":
                layer_counts[layer] += 1

            # Check if resolved layer matches declared layer
            resolved = resolve_layer(rel_path, layer_map)

            if layer != "unknown" and resolved != "unknown":
                if layer != resolved:
                    result.add_issue(AuditIssue(
                        category="layer_violation",
                        severity="warning",
                        path=rel_path,
                        message=f"Declared layer ({layer}) doesn't match resolved layer ({resolved})",
                        details=f"Pillar: {get_pillar(rel_path)}"
                    ))

    result.layer_stats = dict(layer_counts)
    print(f"   Layer distribution: {dict(layer_counts)}")


def audit_cross_layer_links(result: AuditResult) -> None:
    """Audit cross-layer link dependencies"""
    print(f"{C_DIM}[4/5] Auditing cross-layer dependencies...{C_RESET}")

    layer_map = load_layermap()
    violations = 0

    for root, dirs, files in os.walk(ROOT_DIR):
        # Skip hidden, backup, and environment directories
        dirs[:] = [d for d in dirs if d not in IGNORED_DIRS and not d.startswith(".")]

        root_path = Path(root)
        for filename in files:
            if not filename.endswith(".md"):
                continue

            filepath = root_path / filename
            rel_path = str(filepath.relative_to(ROOT_DIR))

            # Skip archive directories
            if "archive" in rel_path.lower():
                continue

            try:
                content = filepath.read_text(encoding="utf-8")
            except Exception:
                continue

            # Get source layer
            source_layer = resolve_layer(rel_path, layer_map)
            source_idx = LAYER_ORDER.index(source_layer) if source_layer in LAYER_ORDER else -1

            # Check each link
            links = extract_links(content)
            for link in links:
                # Skip external links
                if link.startswith(("http://", "https://", "mailto:")):
                    continue

                # Resolve link to absolute path
                if link.startswith("/"):
                    target_path = ROOT_DIR / link.lstrip("/")
                else:
                    target_path = (filepath.parent / link).resolve()

                # Check if target exists
                if not target_path.exists():
                    continue

                # Get target layer
                try:
                    target_rel = str(target_path.relative_to(ROOT_DIR))
                    target_layer = resolve_layer(target_rel, layer_map)
                    target_idx = LAYER_ORDER.index(target_layer) if target_layer in LAYER_ORDER else -1

                    # Check for invalid dependencies
                    if source_idx >= 0 and target_idx >= 0:
                        # Higher layer (lower index) depending on lower layer
                        # This is usually a violation in the derivation hierarchy
                        if source_idx < target_idx - 1:  # More than 1 layer gap
                            result.add_issue(AuditIssue(
                                category="layer_violation",
                                severity="info",
                                path=rel_path,
                                message=f"Cross-layer dependency: {source_layer} → {target_layer}",
                                details=f"Link target: {link}"
                            ))
                            violations += 1

                except ValueError:
                    pass

    print(f"   Found {violations} cross-layer dependencies")


def audit_index_files(result: AuditResult) -> None:
    """Audit INDEX.md files exist and are properly structured"""
    print(f"{C_DIM}[5/5] Auditing INDEX files...{C_RESET}")

    missing_indexes = []
    empty_indexes = []

    for pillar in PILLARS.keys():
        pillar_path = ROOT_DIR / pillar
        if not pillar_path.exists():
            continue

        # Check for INDEX.md or index.md
        index_file = pillar_path / "INDEX.md"
        if not index_file.exists():
            index_file = pillar_path / "index.md"

        if not index_file.exists():
            missing_indexes.append(pillar)
        else:
            # Check if index has content
            try:
                content = index_file.read_text(encoding="utf-8")
                if len(content.strip()) < 100:
                    empty_indexes.append(pillar)
            except Exception:
                empty_indexes.append(pillar)

    if missing_indexes:
        result.add_issue(AuditIssue(
            category="structure",
            severity="warning",
            path="root",
            message=f"Missing INDEX.md in pillars: {', '.join(missing_indexes)}"
        ))

    if empty_indexes:
        result.add_issue(AuditIssue(
            category="structure",
            severity="info",
            path="root",
            message=f"Empty or minimal INDEX.md in pillars: {', '.join(empty_indexes)}"
        ))

    print(f"   Missing INDEX files: {len(missing_indexes)}")
    print(f"   Empty INDEX files: {len(empty_indexes)}")


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Main Audit Function
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def run_audit(
    layer_filter: str | None = None,
    verbose: bool = False,
    json_output: bool = False
) -> AuditResult:
    """
    Run consistency audit

    Args:
        layer_filter: Only audit files in this layer
        verbose: Show detailed output
        json_output: Output in JSON format

    Returns:
        AuditResult with audit status and issues
    """
    result = AuditResult(
        status="pass",
        timestamp=datetime.now(timezone.utc).isoformat()
    )

    print(f"{C_CYAN}[Consistency Audit] Starting system audit...{C_RESET}")
    print(f"   Root: {ROOT_DIR}")
    print(f"   Timestamp: {result.timestamp}")
    if layer_filter:
        print(f"   Filter: {C_BOLD}{layer_filter}{C_RESET}")
    print()

    # Run all audits
    audit_pillar_structure(result)
    print()

    audit_layer_mapping(result)
    print()

    audit_file_layers(result)
    print()

    audit_cross_layer_links(result)
    print()

    audit_index_files(result)
    print()

    # Count total files
    total_files = 0
    for _root, dirs, files in os.walk(ROOT_DIR):
        dirs[:] = [d for d in dirs if d not in IGNORED_DIRS and not d.startswith(".")]
        total_files += sum(1 for f in files if f.endswith(".md"))

    result.total_files = total_files

    # Determine overall status
    if result.critical_count > 0:
        result.status = "fail"
    elif result.warning_count > 0:
        result.status = "warning"

    return result


def print_summary(result: AuditResult, verbose: bool = False, json_output: bool = False) -> None:
    """Print audit summary"""
    if json_output:
        # Output as JSON
        output = {
            "status": result.status,
            "total_files": result.total_files,
            "timestamp": result.timestamp,
            "layer_stats": result.layer_stats,
            "issues": [
                {
                    "category": i.category,
                    "severity": i.severity,
                    "path": i.path,
                    "message": i.message,
                    "details": i.details
                }
                for i in result.issues
            ]
        }
        print(json.dumps(output, indent=2, ensure_ascii=False))
        return

    print()
    print(f"{'=' * 60}")
    print(f"{C_BOLD}Consistency Audit Summary{C_RESET}")
    print(f"{'=' * 60}")

    # Status
    status_icon = {
        "pass": f"{C_GREEN}✅ PASS{C_RESET}",
        "warning": f"{C_YELLOW}⚠️ WARNING{C_RESET}",
        "fail": f"{C_RED}❌ FAIL{C_RESET}",
    }
    print(f"Status: {status_icon.get(result.status, result.status)}")
    print(f"Files audited: {result.total_files}")
    print(f"Timestamp: {result.timestamp}")
    print()

    # Layer stats
    if result.layer_stats:
        print(f"{C_DIM}Layer Distribution:{C_RESET}")
        for layer in LAYER_ORDER:
            count = result.layer_stats.get(layer, 0)
            bar = "█" * min(count // 10, 20)
            print(f"  {layer}: {count:4d} {bar}")
        print()

    # Issue breakdown by category
    by_category = defaultdict(list)
    by_severity = defaultdict(int)

    for issue in result.issues:
        by_category[issue.category].append(issue)
        by_severity[issue.severity] += 1

    print(f"{C_DIM}Issues by Severity:{C_RESET}")
    print(f"  Critical: {C_RED if by_severity['critical'] > 0 else C_DIM}{by_severity['critical']}{C_RESET}")
    print(f"  Warnings: {C_YELLOW if by_severity['warning'] > 0 else C_DIM}{by_severity['warning']}{C_RESET}")
    print(f"  Info:     {C_DIM}{by_severity['info']}{C_RESET}")
    print()

    print(f"{C_DIM}Issues by Category:{C_RESET}")
    for category, issues in sorted(by_category.items()):
        print(f"  {category}: {len(issues)}")
    print()

    # Show detailed issues if verbose
    if verbose and result.issues:
        print(f"{C_BOLD}Detailed Issues:{C_RESET}")
        print()

        for severity in ["critical", "warning", "info"]:
            severity_issues = [i for i in result.issues if i.severity == severity]
            if not severity_issues:
                continue

            severity_label = {
                "critical": f"{C_RED}CRITICAL ({len(severity_issues)}){C_RESET}",
                "warning": f"{C_YELLOW}WARNINGS ({len(severity_issues)}){C_RESET}",
                "info": f"{C_DIM}INFO ({len(severity_issues)}){C_RESET}",
            }
            print(severity_label[severity])

            for i in severity_issues[:15]:
                print(f"  [{i.category}] {i.path}")
                print(f"    {i.message}")
                if i.details:
                    print(f"    {C_DIM}{i.details}{C_RESET}")
            print()

            if len(severity_issues) > 15:
                print(f"  ... and {len(severity_issues) - 15} more")
                print()

    # Final verdict
    print()
    if result.status == "pass":
        print(f"{C_GREEN}✓ Consistency audit passed - system is healthy{C_RESET}")
    elif result.status == "warning":
        print(f"{C_YELLOW}! Consistency audit passed with warnings{C_RESET}")
    else:
        print(f"{C_RED}✗ Consistency audit failed - critical issues need attention{C_RESET}")


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# CLI
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def main() -> int:
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="Consistency Audit — SharedBrain 系统一致性审计模块",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python consistency_audit.py              # Full audit
  python consistency_audit.py --verbose    # Detailed output
  python consistency_audit.py --json       # JSON output
  python consistency_audit.py --layer L2   # Check only L2 layer
        """
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Show detailed output"
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output in JSON format"
    )
    parser.add_argument(
        "--layer",
        type=str,
        help="Only audit files in this layer (L-2, L-1, L0, L1, L2, L3, L4)"
    )

    args = parser.parse_args()

    try:
        result = run_audit(
            layer_filter=args.layer,
            verbose=args.verbose,
            json_output=args.json
        )
        print_summary(result, verbose=args.verbose, json_output=args.json)

        # Return appropriate exit code
        # Audit always returns 0 as it completes its task
        # The status in output indicates pass/fail
        return 0

    except KeyboardInterrupt:
        print(f"\n{C_YELLOW}Audit interrupted by user{C_RESET}")
        return 130
    except Exception as e:
        print(f"{C_RED}Fatal error: {e}{C_RESET}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
