from __future__ import annotations

#!/usr/bin/env python3
"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Metadata Audit ≡ Module
# 内涵 ≝ {Metadata, Audit}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, MetadataAudit)}
# 功能 ⊢ {Metadata_Audit, Init_Metadata, Validate_Audit}
# =============================================================================

"""Metadata audit — checks YAML frontmatter presence on B-OS Python modules.

Also performs topology checks:
  - Cross-organ imports (organs.D_X importing from organs.D_Y)
  - Non-canonical BaseMembrane import paths
  - Missing BaseMembrane inheritance for registered organ classes

Usage:
    python3 bin/metadata_audit.py              # scan all, report
    python3 bin/metadata_audit.py --fix        # add skeleton frontmatter to files missing it
    python3 bin/metadata_audit.py --strict     # exit 1 if any violations
"""


import argparse
import re
from pathlib import Path

import click

SCAN_DIRS = ["organs", "nucleus", "bin/bos_cli"]
REQUIRED_FIELDS = ["Type", "Status"]
SKELETON = """\
\"\"\"
---
Type: Module
Status: ACTIVE
Layer: L3
---
\"\"\"
"""

# Documented internal import path for BaseMembrane.
# Legacy aliases remain runtime-compat only and should not be used in source imports.
CANONICAL_BASE_MEMBRANE_PATHS = (
    "nucleus.Z_Microkernel.organs.base_membrane",
)
SEMANTIC_MAPPING_REGISTRY = Path("docs/20-architecture/42-semantic-physical-mapping-matrix.md")
_SEMANTIC_MAPPING_HEADERS = (
    "Concern",
    "Owner Domain",
    "Truth File",
    "Surface Files",
    "Canonical Files",
    "Verification",
)
_SEMANTIC_LAYER_NAMES = {
    "external surfaces layer",
    "coordination layer",
    "sovereign lifeform layer",
    "capability domains layer",
    "kernel substrate layer",
    "constitution & law layer",
    "primal substrate layer",
    "multimodal surface mesh",
    "continuity plane",
    "federation & collective cognition plane",
    "legacy continuity subplane",
}
_SURFACE_ONLY_PREFIXES = ("bin/",)
_GENERATED_ARTIFACT_PREFIXES = (
    "nucleus/Z-Spore/archetypes/cells/law_unit_fn_",
)

# Non-canonical patterns that are violations
_NON_CANONICAL_MEMBRANE_RE = re.compile(
    r"from\s+(?!nucleus\.Z_Microkernel\.organs\.base_membrane\b)"
    r"(?:\S+)\s+import\s+[^#\n]*\bBaseMembrane\b"
)
_BARE_MEMBRANE_RE = re.compile(r"from\s+base_membrane\s+import\s+[^#\n]*\bBaseMembrane\b")

# Cross-organ import: from organs.<D_X>... where source file is in a *different* D_Y
_CROSS_ORGAN_RE = re.compile(r"from\s+organs\.(D[_\-]\w+)")

# Classes in organs/ that should inherit BaseMembrane
_ORGAN_CLASS_RE = re.compile(
    r"^class\s+(\w+(?:Gateway|Organ|Node|Manager))\s*\(([^)]*)\)", re.MULTILINE
)


def _domain_key(path: str) -> str:
    """Normalise domain name: D-Economy → deconomy."""
    m = re.search(r"[/\\](D[_\-]\w+)[/\\]", path)
    return re.sub(r"[-_]", "", m.group(1)).lower() if m else ""


def has_frontmatter(path: Path) -> bool:
    """Return True if file starts with YAML frontmatter (--- block)."""
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
        # Check if the block is within a docstring or just raw
        return "---" in text[:500]
    except OSError:
        return True  # skip unreadable files


def _is_generated_python_artifact(path: Path) -> bool:
    """Return True when path is a known generated runtime artifact."""
    normalized = path.as_posix()
    return any(prefix in normalized for prefix in _GENERATED_ARTIFACT_PREFIXES)


def scan_files(dirs: list[str]) -> tuple[list[Path], list[Path]]:
    """Return (files_with_frontmatter, files_missing_frontmatter)."""
    ok: list[Path] = []
    missing: list[Path] = []
    for d in dirs:
        base = Path(d)
        if not base.exists():
            continue
        for f in base.rglob("*.py"):
            if f.name.startswith("_") or f.name.startswith("test_"):
                continue
            if _is_generated_python_artifact(f):
                continue
            (ok if has_frontmatter(f) else missing).append(f)
    return ok, missing


def add_skeleton(path: Path) -> None:
    """Prepend skeleton frontmatter to a file."""
    content = path.read_text(encoding="utf-8")
    path.write_text(SKELETON + "\n" + content, encoding="utf-8")


def scan_root() -> list[Path]:
    """Scan project root for unauthorized .py files."""
    unauthorized = []
    root = Path(".")
    # Allowed .py files at root
    allowed = {"start_worker.py"}
    for f in root.glob("*.py"):
        if f.name not in allowed:
            unauthorized.append(f)
    return unauthorized


# ---------------------------------------------------------------------------
# Topology checks
# ---------------------------------------------------------------------------


def _iter_cross_organ_import_statements(text: str) -> list[tuple[int, str]]:
    """Yield import statements, joining simple parenthesized multiline imports."""
    statements: list[tuple[int, str]] = []
    lines = text.splitlines()
    index = 0

    while index < len(lines):
        line = lines[index]
        statement = line

        if (
            line.lstrip().startswith("from ")
            and " import " in line
            and "(" in line
            and ")" not in line
        ):
            next_index = index + 1
            while next_index < len(lines):
                statement = f"{statement} {lines[next_index].strip()}"
                if ")" in lines[next_index]:
                    break
                next_index += 1
            index = next_index

        statements.append((index + 1, statement))
        index += 1

    return statements


def check_cross_organ_imports(scan_dirs: list[str]) -> list[str]:
    """Return violation strings for direct cross-organ imports.

    A violation is a file in organs/D_X/ that contains
    ``from organs.D_Y...`` where D_Y (normalised) != D_X.
    Same-organ internal imports are allowed.

    [PB-5] UPDATE: Explicitly allowed canonical cross-organ imports
    for established shared interfaces (FactGraph, RoleManager, etc.)
    provided they use the underscore package alias.
    """
    violations: list[str] = []

    # Established stable cross-organ shared services
    ALLOWED_SHARED = {
        "dmemory": [
            "FactGraph",
            "Graph",
            "HoloMemory",
            "RoleManager",
            "RoleMemoryManager",
            "SearchService",
            "StorageService",
            "memory_gateway",
            "vector_memory_gateway",
            "nks",
            "get_graph",
            "fact_graph",
        ],
        "deconomy": ["get_ledger"],
        "dgenesis": ["global_forge"],
        "dgovernance": ["ApprovalRouter"],
        "dcontinuity": [
            "SessionSync",
            "get_default_voice_session_particle_queue",
        ],
        "dexecution": [
            "execution_coordinator",
            "Coordinator",
            "EventBus",
            "ICliAdapter",
            "LLMProviderFactory",
            "ResultBus",
            "SessionSync",
            "ToolDispatcher",
            "get_default_voice_session_particle_queue",
            "make_event",
        ],
        "dextension": [
            "BosPlugin",
            "PluginState",
            "PluginRegistry",
        ],
        "dgateway": [
            "get_extension_market_client",
            "get_extension_git_integration",
            "get_cross_node_extension_discovery",
            "GitSource",
        ],
        "dharvest": ["get_global_collector"],
        "dimmunity": ["DevilAuditGate", "get_extension_security_validator"],
        "dvoice": [
            "TTSProviderFactory",
            "VoiceConfig",
            "VoiceIntentDigestor",
            "VoiceResult",
            "VoiceSessionManager",
        ],
    }

    base = Path("organs")
    if not base.exists():
        return violations
    for f in base.rglob("*.py"):
        if f.name.startswith("_") or f.name.startswith("test_"):
            continue
        src_domain = _domain_key(str(f))
        if not src_domain:
            continue
        try:
            text = f.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        for lineno, statement in _iter_cross_organ_import_statements(text):
            m = _CROSS_ORGAN_RE.search(statement)
            if not m:
                continue
            imp_domain = re.sub(r"[-_]", "", m.group(1)).lower()

            if imp_domain != src_domain:
                # Check if this specific import is in the allowed list
                is_allowed = False
                if imp_domain in ALLOWED_SHARED:
                    for shared in ALLOWED_SHARED[imp_domain]:
                        if shared in statement:
                            is_allowed = True
                            break

                if not is_allowed:
                    violations.append(
                        f"{f}:{lineno}: cross-organ import "
                        f"({src_domain} → {imp_domain}): {statement.strip()}"
                    )
    return violations


def check_non_canonical_membrane_imports(scan_dirs: list[str]) -> list[str]:
    """Return violation strings for non-canonical BaseMembrane imports.

    The documented internal path is:
    - ``nucleus.Z_Microkernel.organs.base_membrane``

    Any other path (e.g. ``from base_membrane import``) is a violation.
    """
    violations: list[str] = []
    for d in scan_dirs:
        base = Path(d)
        if not base.exists():
            continue
        for f in base.rglob("*.py"):
            if f.name.startswith("test_"):
                continue
            try:
                text = f.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            for lineno, line in enumerate(text.splitlines(), 1):
                # Only check lines that import BaseMembrane
                if "BaseMembrane" not in line or "import" not in line:
                    continue
                # Allow canonical path
                if any(path in line for path in CANONICAL_BASE_MEMBRANE_PATHS):
                    continue
                # Bare import or other non-canonical path → violation
                if re.search(r"\bimport\b.*\bBaseMembrane\b", line):
                    violations.append(
                        f"{f}:{lineno}: non-canonical BaseMembrane import: {line.strip()}"
                    )
    return violations


def check_missing_base_membrane(scan_dirs: list[str]) -> list[str]:
    """Return violation strings for organ classes not inheriting BaseMembrane.

    Classes named *Gateway, *Organ, *Node, *Manager in organs/ must
    inherit (directly or indirectly) from BaseMembrane.
    Protocol classes, Exception subclasses, and Error classes are excluded.
    """
    violations: list[str] = []
    base = Path("organs")
    if not base.exists():
        return violations
    for f in base.rglob("*.py"):
        if f.name.startswith("_") or f.name.startswith("test_"):
            continue
        try:
            text = f.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        for m in _ORGAN_CLASS_RE.finditer(text):
            class_name = m.group(1)
            bases = m.group(2)
            # Skip Protocol, ABC-only, Exception, and Error hierarchies
            if any(excl in bases for excl in ("Protocol", "Exception", "Error", "ABC", "abc.ABC")):
                continue
            if "BaseMembrane" not in bases and "_BaseMembrane" not in bases:
                lineno = text[: m.start()].count("\n") + 1
                violations.append(
                    f"{f}:{lineno}: class {class_name} does not inherit BaseMembrane "
                    f"(bases: {bases.strip() or 'none'})"
                )
    return violations


def _parse_markdown_table_line(line: str) -> list[str]:
    """Return cells from a simple markdown table row."""
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def _split_registry_paths(cell: str) -> list[str]:
    """Split a registry cell into repository-relative paths."""
    parts: list[str] = []
    for raw in re.split(r"<br\s*/?>|;|,", cell):
        candidate = raw.strip().strip("`")
        if not candidate:
            continue
        if "/" not in candidate:
            continue
        if candidate.startswith(("http://", "https://", "bos://")):
            continue
        if candidate.startswith(("GET ", "POST ", "PUT ", "DELETE ")):
            continue
        parts.append(candidate)
    return parts


def _parse_semantic_mapping_registry(registry_path: Path) -> list[dict[str, str]]:
    """Parse the canonical semantic mapping markdown table."""
    try:
        lines = registry_path.read_text(encoding="utf-8").splitlines()
    except OSError:
        return []

    header_index = None
    for index, line in enumerate(lines):
        if not line.lstrip().startswith("|"):
            continue
        if tuple(_parse_markdown_table_line(line)) == _SEMANTIC_MAPPING_HEADERS:
            header_index = index
            break

    if header_index is None:
        return []

    rows: list[dict[str, str]] = []
    for line in lines[header_index + 2 :]:
        if not line.lstrip().startswith("|"):
            break
        cells = _parse_markdown_table_line(line)
        if len(cells) != len(_SEMANTIC_MAPPING_HEADERS):
            continue
        rows.append(dict(zip(_SEMANTIC_MAPPING_HEADERS, cells, strict=False)))
    return rows


def check_semantic_mapping_registry(registry_path: Path | None = None) -> list[str]:
    """Validate the semantic-to-physical mapping registry."""
    path = registry_path or SEMANTIC_MAPPING_REGISTRY
    violations: list[str] = []

    if not path.exists():
        return [f"{path}: missing semantic mapping registry"]

    rows = _parse_semantic_mapping_registry(path)
    if not rows:
        return [f"{path}: mapping table missing or empty"]

    seen_concerns: set[str] = set()
    seen_truth_files: set[str] = set()

    for row_index, row in enumerate(rows, start=1):
        location = f"{path}:row {row_index}"
        concern = row["Concern"].strip()
        owner_domain = row["Owner Domain"].strip()
        truth_file = row["Truth File"].strip().strip("`")
        surface_files = _split_registry_paths(row["Surface Files"])
        canonical_files = _split_registry_paths(row["Canonical Files"])
        verification = row["Verification"].strip()

        if not concern:
            violations.append(f"{location}: missing concern")
            continue
        if concern in seen_concerns:
            violations.append(f"{location}: duplicate concern {concern!r}")
        seen_concerns.add(concern)

        if not owner_domain:
            violations.append(f"{location}: missing owner domain")
        elif owner_domain.casefold() in _SEMANTIC_LAYER_NAMES:
            violations.append(
                f"{location}: owner domain cannot be a semantic seam or layer name: {owner_domain}"
            )

        if not truth_file:
            violations.append(f"{location}: missing truth file")
        else:
            if truth_file in seen_truth_files:
                violations.append(f"{location}: truth file must be unique across concerns: {truth_file}")
            seen_truth_files.add(truth_file)
            if truth_file.startswith(_SURFACE_ONLY_PREFIXES):
                violations.append(f"{location}: truth file cannot live under surface-only path: {truth_file}")
            if not Path(truth_file).exists():
                violations.append(f"{location}: truth file does not exist: {truth_file}")

        if not surface_files:
            violations.append(f"{location}: surface files missing")
        for surface_file in surface_files:
            if not Path(surface_file).exists():
                violations.append(f"{location}: surface file does not exist: {surface_file}")

        if not canonical_files:
            violations.append(f"{location}: canonical files missing")
        for canonical_file in canonical_files:
            if not Path(canonical_file).exists():
                violations.append(f"{location}: canonical file does not exist: {canonical_file}")

        if not verification:
            violations.append(f"{location}: verification entry missing")

    return violations


def main() -> None:
    parser = argparse.ArgumentParser(description="B-OS metadata audit")
    parser.add_argument(
        "--fix", action="store_true", help="Add skeleton frontmatter to files missing it"
    )
    parser.add_argument("--strict", action="store_true", help="Exit 1 if any violations found")
    parser.add_argument(
        "--max-violations",
        type=int,
        default=None,
        metavar="N",
        help="Exit 1 only when total topology violations exceed N (overrides --strict threshold)",
    )
    args = parser.parse_args()

    ok, missing = scan_files(SCAN_DIRS)
    unauthorized_root = scan_root()
    total = len(ok) + len(missing)

    click.echo(f"Metadata Audit: {total} files scanned")
    click.echo(f"  ✅ Has frontmatter: {len(ok)}")
    click.echo(f"  ❌ Missing frontmatter: {len(missing)}")

    if unauthorized_root:
        click.echo(f"  ❌ Unauthorized root-level modules: {len(unauthorized_root)}")
        for f in unauthorized_root:
            click.echo(f"    - {f}")

    if missing:
        click.echo("\nMissing frontmatter:")
        for f in missing[:20]:
            click.echo(f"  {f}")
        if len(missing) > 20:
            click.echo(f"  ... and {len(missing) - 20} more")

        if args.fix:
            for f in missing:
                add_skeleton(f)
            click.echo(f"\n✅ Added skeleton frontmatter to {len(missing)} files")

    # ------------------------------------------------------------------
    # Topology checks
    # ------------------------------------------------------------------
    click.echo("\nTopology Checks:")

    cross_organ = check_cross_organ_imports(SCAN_DIRS)
    click.echo(f"  {'❌' if cross_organ else '✅'} Cross-organ imports: {len(cross_organ)}")
    for v in cross_organ[:10]:
        click.echo(f"    - {v}")
    if len(cross_organ) > 10:
        click.echo(f"    ... and {len(cross_organ) - 10} more")

    non_canonical = check_non_canonical_membrane_imports(SCAN_DIRS)
    click.echo(
        f"  {'❌' if non_canonical else '✅'} Non-canonical BaseMembrane imports: {len(non_canonical)}"
    )
    for v in non_canonical[:10]:
        click.echo(f"    - {v}")
    if len(non_canonical) > 10:
        click.echo(f"    ... and {len(non_canonical) - 10} more")

    missing_membrane = check_missing_base_membrane(SCAN_DIRS)
    click.echo(
        f"  {'❌' if missing_membrane else '✅'} Organ classes missing BaseMembrane: {len(missing_membrane)}"
    )
    for v in missing_membrane[:10]:
        click.echo(f"    - {v}")
    if len(missing_membrane) > 10:
        click.echo(f"    ... and {len(missing_membrane) - 10} more")

    semantic_mapping = check_semantic_mapping_registry()
    click.echo(
        f"  {'❌' if semantic_mapping else '✅'} Semantic mapping registry: {len(semantic_mapping)}"
    )
    for v in semantic_mapping[:10]:
        click.echo(f"    - {v}")
    if len(semantic_mapping) > 10:
        click.echo(f"    ... and {len(semantic_mapping) - 10} more")

    topology_violations = (
        len(cross_organ) + len(non_canonical) + len(missing_membrane) + len(semantic_mapping)
    )
    click.echo(f"\nTopology violations total: {topology_violations}")

    any_violation = bool(missing or unauthorized_root or topology_violations)
    if args.max_violations is not None:
        if topology_violations > args.max_violations:
            click.echo(
                f"❌ Violations ({topology_violations}) exceed --max-violations={args.max_violations}"
            )
            raise SystemExit(1)
    elif args.strict and any_violation:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
