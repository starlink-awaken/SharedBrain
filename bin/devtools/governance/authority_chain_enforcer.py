#!/usr/bin/env python3
"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: "@Builder"
Authority: bin
Layer: L4-Governance
Summary: >
  Authority Chain Enforcer — audits and fixes Authority metadata fields across
  all .py and .md files in SharedBrain B-OS, enforcing the canonical governance
  chain defined in R0-ACT-SYS-ST01-01_architecture_standard.md
Tags:
  - governance
  - authority
  - metadata
  - audit
  - compliance
---
"""

from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# AuthorityChainEnforcer ≡ GovernanceTool
# 内涵 ≝ {AuthorityMap, FileInspection, MetadataInjection, ChainTracing}
# 外延 ≝ {e | e ∈ bin/devtools/governance ∧ enforces(e, AuthorityChain)}
# 功能 ⊢ {ResolveAuthority, AuditFiles, FixFiles, TraceChain, ValidateCompliance}
# =============================================================================
import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

import click

try:
    import yaml
except ImportError:
    yaml = None  # type: ignore[assignment]


# ---------------------------------------------------------------------------
# Authority Map — longest-prefix-first matching
# ---------------------------------------------------------------------------

AUTHORITY_MAP: dict[str, str] = {
    "nucleus/Z-Core/L0-Genome": "SELF",
    "nucleus/Z-Core/L1-Intent": "nucleus/Z-Core/L0-Genome/R0-ACT-SYS-LG01-01_meta_rules.md",
    "nucleus/Z-Core/L2-Law": "nucleus/Z-Core/L0-Genome/R0-ACT-SYS-LG01-01_meta_rules.md",
    "nucleus/Z-Microkernel": (
        "nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md"
    ),
    "nucleus/Z-Spore": "nucleus/Z-Core/L0-Genome/R0-ACT-SYS-GN01-01_differentiation_protocol.md",
    "nucleus/interfaces": "nucleus/Z-Microkernel/AGENTS.md",
    "nucleus": "nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md",
    "organs/D-Execution": "organs/D-Execution/AGENTS.md",
    "organs/D-Memory": "organs/D-Memory/AGENTS.md",
    "organs/D-Logos": "organs/D-Logos/AGENTS.md",
    "organs/D-Gateway": "organs/D-Gateway/AGENTS.md",
    "organs/D-Genesis": "organs/D-Genesis/AGENTS.md",
    "organs/D-Immunity": "organs/D-Immunity/AGENTS.md",
    "organs/D-Economy": "organs/D-Economy/AGENTS.md",
    "organs/D-Excretion": "organs/D-Excretion/AGENTS.md",
    "organs": "nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md",
    "bos_daemon": "bos_daemon/AGENTS.md",
    "conductor": "conductor/AGENTS.md",
    "bin": "nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md",
    "tests": "nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md",
    "config": "config/AGENTS.md",
    "demos": "demos/AGENTS.md",
    "docs": "docs/AGENTS.md",
}

DEFAULT_AUTHORITY = (
    "nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md"
)

# Directories/patterns to always skip
SKIP_DIRS = {"__pycache__", ".git", ".runtime", "migrations", ".agent"}
SKIP_FILES = {"AGENTS.md"}

# Formal summary marker patterns
FORMAL_SUMMARY_RE = re.compile(r"^#+\s+0\.\s+形式化摘要\s+≝", re.MULTILINE)

# Role keyword → Role label mapping
ROLE_KEYWORDS: list[tuple[str, str]] = [
    ("test", "Test"),
    ("worker", "Worker"),
    ("engine", "Engine"),
    ("manager", "Manager"),
    ("handler", "Handler"),
    ("router", "Router"),
    ("service", "Service"),
    ("client", "Client"),
    ("server", "Server"),
    ("daemon", "Daemon"),
    ("monitor", "Monitor"),
    ("scanner", "Scanner"),
    ("auditor", "Auditor"),
    ("enforcer", "Enforcer"),
    ("compiler", "Compiler"),
    ("validator", "Validator"),
    ("loader", "Loader"),
    ("parser", "Parser"),
    ("builder", "Builder"),
    ("generator", "Generator"),
    ("tracker", "Tracker"),
    ("dashboard", "Dashboard"),
    ("orchestrator", "Orchestrator"),
    ("pipeline", "Pipeline"),
    ("agent", "Agent"),
    ("api", "API"),
    ("cli", "CLI"),
    ("tool", "Tool"),
]


# ---------------------------------------------------------------------------
# 1. Authority resolution
# ---------------------------------------------------------------------------


def resolve_authority(rel_path: str) -> str:
    """Return the canonical authority for *rel_path* using longest-prefix match.

    Args:
        rel_path: Path relative to the repository root (forward slashes).

    Returns:
        The authority string from AUTHORITY_MAP, or DEFAULT_AUTHORITY if no
        prefix matches.
    """
    # Normalise to forward slashes and strip leading ./
    norm = rel_path.replace("\\", "/").lstrip("./")

    # Sort by prefix length descending so longer matches win
    for prefix in sorted(AUTHORITY_MAP, key=len, reverse=True):
        if norm == prefix or norm.startswith(prefix + "/"):
            return AUTHORITY_MAP[prefix]

    return DEFAULT_AUTHORITY


# ---------------------------------------------------------------------------
# 2. Python YAML metadata block reader
# ---------------------------------------------------------------------------

_PY_YAML_BLOCK_RE = re.compile(
    r'^"""[\r\n]+---[\r\n]+(.*?)---[\r\n]+"""',
    re.DOTALL | re.MULTILINE,
)
# Also handle single-quoted docstrings (less common but present)
_PY_YAML_BLOCK_RE2 = re.compile(
    r"^'''[\r\n]+---[\r\n]+(.*?)---[\r\n]+'''",
    re.DOTALL | re.MULTILINE,
)


def read_py_metadata(path: Path) -> dict[str, Any]:
    """Parse a Python file's YAML metadata block from its leading docstring.

    Looks for the pattern::

        \"\"\"
        ---
        Key: Value
        ---
        \"\"\"

    Returns:
        Parsed YAML as a dict, or ``{}`` if no block is found or parse fails.
    """
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return {}

    for pattern in (_PY_YAML_BLOCK_RE, _PY_YAML_BLOCK_RE2):
        m = pattern.search(text)
        if m:
            yaml_text = m.group(1)
            if yaml is not None:
                try:
                    result = yaml.safe_load(yaml_text)
                    return result if isinstance(result, dict) else {}
                except yaml.YAMLError:
                    return {}
            else:
                # Minimal fallback: parse key: value lines
                out: dict[str, Any] = {}
                for line in yaml_text.splitlines():
                    if ":" in line:
                        k, _, v = line.partition(":")
                        out[k.strip()] = v.strip()
                return out

    return {}


# ---------------------------------------------------------------------------
# 3. Formal summary checker
# ---------------------------------------------------------------------------


def has_formal_summary(path: Path) -> bool:
    """Return True if *path* contains the ``# 0. 形式化摘要 ≝`` marker."""
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return False
    return bool(FORMAL_SUMMARY_RE.search(text))


# ---------------------------------------------------------------------------
# 4. Formal summary generator
# ---------------------------------------------------------------------------


def _infer_role(stem: str) -> str:
    """Infer a Role label from a filename stem."""
    lower = stem.lower()
    for keyword, label in ROLE_KEYWORDS:
        if keyword in lower:
            return label
    return "Module"


def _infer_domain(rel_path: str) -> str:
    """Infer a domain label from a relative path.

    Prioritises D-* segment names (e.g. D-Execution) over generic top-level
    names so that ``organs/D-Execution/worker.py`` yields ``D-Execution`` not
    ``Organs``.
    """
    parts = Path(rel_path).parts
    # First pass: look for an explicit D-* segment
    for part in parts:
        if part.startswith("D-"):
            return part
    # Second pass: fall back to well-known top-level names
    for part in parts:
        if part in ("nucleus", "organs", "bin", "tests", "bos_daemon", "conductor"):
            return part.capitalize()
    return parts[0].capitalize() if parts else "Core"


def _stem_to_title(stem: str) -> str:
    """Convert a snake_case filename stem to Title Case."""
    return " ".join(word.capitalize() for word in stem.replace("-", "_").split("_"))


def generate_formal_summary(rel_path: str) -> str:
    """Generate a ``# 0. 形式化摘要 ≝`` comment block for a Python file.

    Args:
        rel_path: Path relative to the repository root.

    Returns:
        A multi-line string containing the complete comment block.
    """
    stem = Path(rel_path).stem
    module_name = _stem_to_title(stem)
    domain = _infer_domain(rel_path)
    role = _infer_role(stem)

    # Derive a simple description and capability from module name
    description = f"{{{module_name.replace(' ', ', ')}}}"
    capability = module_name.replace(" ", "")

    # Derive three representative function labels
    parts = module_name.split()
    if len(parts) >= 3:
        funcs = f"{{{parts[0]}_{parts[1]}, {parts[1]}_{parts[2]}, {parts[2]}_Init}}"
    elif len(parts) == 2:
        funcs = f"{{{parts[0]}_{parts[1]}, Init_{parts[0]}, Validate_{parts[1]}}}"
    else:
        funcs = f"{{Init_{module_name}, Execute_{module_name}, Validate_{module_name}}}"

    bar = "=" * 77
    lines = [
        f"# {bar}",
        "# 0. 形式化摘要 ≝",
        f"# {bar}",
        f"# {module_name} ≡ {role}",
        f"# 内涵 ≝ {description}",
        f"# 外延 ≝ {{e | e ∈ {domain} ∧ implements(e, {capability})}}",
        f"# 功能 ⊢ {funcs}",
        f"# {bar}",
    ]
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------------------
# 5. Fix a Python file
# ---------------------------------------------------------------------------

_SHEBANG_RE = re.compile(r"^#!.*\n")
_ENCODING_RE = re.compile(r"^#.*coding[:=].*\n")


def _is_tiny_init(path: Path) -> bool:
    """Return True if the file is a tiny __init__.py (< 5 meaningful lines)."""
    if path.name != "__init__.py":
        return False
    try:
        lines = [
            ln
            for ln in path.read_text(encoding="utf-8", errors="replace").splitlines()
            if ln.strip() and not ln.strip().startswith("#")
        ]
        return len(lines) < 5
    except OSError:
        return True


def fix_py_file(
    path: Path,
    root: Path,
    dry_run: bool = False,
) -> dict[str, Any]:
    """Ensure *path* has an Authority field and a 形式化摘要 block.

    Args:
        path:    Absolute path to the Python file.
        root:    Repository root (for relative-path computation).
        dry_run: If True, compute changes but do not write them.

    Returns:
        A result dict with keys: file, added_authority, added_summary,
        skipped, reason.
    """
    rel = path.relative_to(root).as_posix()
    result: dict[str, Any] = {
        "file": rel,
        "added_authority": False,
        "added_summary": False,
        "skipped": False,
        "reason": "",
    }

    # --- Skip guards ---
    if _is_tiny_init(path):
        result.update(skipped=True, reason="tiny __init__.py")
        return result

    try:
        original = path.read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        result.update(skipped=True, reason=f"read error: {exc}")
        return result

    authority = resolve_authority(rel)
    text = original

    # ----- Step A: ensure YAML metadata block with Authority -----
    double_m = _PY_YAML_BLOCK_RE.search(text)
    single_m = _PY_YAML_BLOCK_RE2.search(text)
    yaml_match = double_m or single_m
    quote = '"""' if double_m else ("'''" if single_m else '"""')

    if yaml_match:
        # Block exists — check for Authority field
        yaml_content = yaml_match.group(1)
        if not re.search(r"^\s*Authority\s*:", yaml_content, re.MULTILINE):
            # Insert Authority after the first `---\n` inside the docstring
            new_yaml = yaml_content.rstrip("\n") + f"\nAuthority: {authority}\n"
            text = text[: yaml_match.start(1)] + new_yaml + text[yaml_match.end(1) :]
            result["added_authority"] = True
    else:
        # No YAML block — build a new one and insert it at the top
        metadata_block = (
            f'{quote}\n'
            f"---\n"
            f"Type: Module\n"
            f"Status: ACTIVE\n"
            f"Version: 1.0.0\n"
            f"Authority: {authority}\n"
            f"Layer: L3\n"
            f"---\n"
            f"{quote}\n"
        )
        # Find insertion point: after shebang/encoding declarations
        insert_pos = 0
        for pattern in (_SHEBANG_RE, _ENCODING_RE):
            m = pattern.match(text, insert_pos)
            if m:
                insert_pos = m.end()

        text = text[:insert_pos] + metadata_block + text[insert_pos:]
        result["added_authority"] = True

    # ----- Step B: ensure 形式化摘要 block -----
    if not FORMAL_SUMMARY_RE.search(text):
        summary_block = generate_formal_summary(rel)

        # Find the end of the YAML docstring to insert right after it
        dq_m = _PY_YAML_BLOCK_RE.search(text)
        sq_m = _PY_YAML_BLOCK_RE2.search(text)
        block_end_match = dq_m or sq_m

        if block_end_match:
            insert_pos = block_end_match.end()
            # Ensure exactly one blank line before the summary
            text = text[:insert_pos] + "\n" + summary_block + text[insert_pos:]
        else:
            # No YAML block (shouldn't happen after step A, but be defensive)
            insert_pos = _find_post_header_pos(text)
            text = text[:insert_pos] + summary_block + "\n" + text[insert_pos:]

        result["added_summary"] = True

    # ----- Write if changed -----
    if text != original and not dry_run:
        try:
            path.write_text(text, encoding="utf-8")
        except OSError as exc:
            result.update(skipped=True, reason=f"write error: {exc}")

    return result


def _find_post_header_pos(text: str) -> int:
    """Return position after shebang/encoding lines in *text*."""
    pos = 0
    for pattern in (_SHEBANG_RE, _ENCODING_RE):
        m = pattern.match(text, pos)
        if m:
            pos = m.end()
    return pos


# ---------------------------------------------------------------------------
# 6. Fix a Markdown file
# ---------------------------------------------------------------------------

_MD_FRONTMATTER_RE = re.compile(r"^---[\r\n]+(.*?)---[\r\n]+", re.DOTALL)


def fix_md_file(
    path: Path,
    root: Path,
    dry_run: bool = False,
) -> dict[str, Any]:
    """Ensure *path* has an Authority field in its YAML frontmatter.

    Args:
        path:    Absolute path to the Markdown file.
        root:    Repository root (for relative-path computation).
        dry_run: If True, compute changes but do not write them.

    Returns:
        A result dict with keys: file, added_authority, skipped, reason.
    """
    rel = path.relative_to(root).as_posix()
    result: dict[str, Any] = {
        "file": rel,
        "added_authority": False,
        "skipped": False,
        "reason": "",
    }

    # Skip AGENTS.md — handled separately
    if path.name == "AGENTS.md":
        result.update(skipped=True, reason="AGENTS.md")
        return result

    try:
        original = path.read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        result.update(skipped=True, reason=f"read error: {exc}")
        return result

    authority = resolve_authority(rel)
    text = original

    fm_match = _MD_FRONTMATTER_RE.match(text)
    if fm_match:
        fm_content = fm_match.group(1)
        if re.search(r"^\s*Authority\s*:", fm_content, re.MULTILINE):
            # Already has Authority — nothing to do
            return result
        # Insert Authority at end of frontmatter block
        new_fm = fm_content.rstrip("\n") + f"\nAuthority: {authority}\n"
        text = text[: fm_match.start(1)] + new_fm + text[fm_match.end(1) :]
        result["added_authority"] = True
    else:
        # No frontmatter — prepend one
        frontmatter = (
            "---\n"
            "Type: Document\n"
            "Status: ACTIVE\n"
            f"Authority: {authority}\n"
            "---\n"
        )
        text = frontmatter + text
        result["added_authority"] = True

    if text != original and not dry_run:
        try:
            path.write_text(text, encoding="utf-8")
        except OSError as exc:
            result.update(skipped=True, reason=f"write error: {exc}")
            return result

    return result


# ---------------------------------------------------------------------------
# 7. Audit
# ---------------------------------------------------------------------------


def _should_skip_path(path: Path) -> bool:
    """Return True if *path* should be excluded from processing."""
    for part in path.parts:
        if part in SKIP_DIRS or part.startswith("."):
            return True
    return False


def _iter_files(root: Path, extensions: list[str]) -> list[Path]:
    """Walk *root* and yield all files with the given *extensions*."""
    files = []
    for ext in extensions:
        for p in root.rglob(f"*{ext}"):
            if not _should_skip_path(p):
                files.append(p)
    return files


def audit(
    root: Path,
    extensions: list[str] | None = None,
) -> dict[str, Any]:
    """Full compliance audit across .py and .md files.

    Returns:
        A dict with keys:
        - total: int
        - missing_authority: list[str]   — relative paths
        - missing_summary:   list[str]   — .py files only
        - broken_chain:      list[str]   — files whose authority target is missing
        - stats: {by_domain: {domain: {total, ok, missing}}}
    """
    if extensions is None:
        extensions = [".py", ".md"]

    files = _iter_files(root, extensions)

    missing_authority: list[str] = []
    missing_summary: list[str] = []
    broken_chain: list[str] = []
    by_domain: dict[str, dict[str, int]] = {}

    for path in files:
        # Skip L0-Genome roots — they ARE the roots
        rel = path.relative_to(root).as_posix()
        if rel.startswith("nucleus/Z-Core/L0-Genome/"):
            continue
        if path.name in SKIP_FILES:
            continue

        domain = _path_domain(rel)
        if domain not in by_domain:
            by_domain[domain] = {"total": 0, "ok": 0, "missing": 0}
        by_domain[domain]["total"] += 1

        has_auth = _file_has_authority(path)

        if not has_auth:
            missing_authority.append(rel)
            by_domain[domain]["missing"] += 1
        else:
            by_domain[domain]["ok"] += 1
            # Check for broken chain (authority target exists)
            auth_val = _get_authority_value(path)
            if auth_val and isinstance(auth_val, str) and auth_val != "SELF":
                auth_target = root / auth_val
                if not auth_target.exists():
                    broken_chain.append(rel)

        if path.suffix == ".py" and not has_formal_summary(path):
            if not _is_tiny_init(path):
                missing_summary.append(rel)

    return {
        "total": len(files),
        "missing_authority": missing_authority,
        "missing_summary": missing_summary,
        "broken_chain": broken_chain,
        "stats": {"by_domain": by_domain},
    }


def _path_domain(rel: str) -> str:
    """Extract top-level domain label from a relative path."""
    parts = Path(rel).parts
    if len(parts) >= 2 and parts[0] == "organs":
        return f"organs/{parts[1]}"
    if len(parts) >= 2 and parts[0] == "nucleus":
        return f"nucleus/{parts[1]}"
    return parts[0] if parts else "root"


def _file_has_authority(path: Path) -> bool:
    """Return True if *path* has an Authority field."""
    if path.suffix == ".py":
        meta = read_py_metadata(path)
        return "Authority" in meta
    # Markdown
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return False
    fm = _MD_FRONTMATTER_RE.match(text)
    if fm:
        return bool(re.search(r"^\s*Authority\s*:", fm.group(1), re.MULTILINE))
    return False


def _get_authority_value(path: Path) -> str | None:
    """Return the raw Authority value from a file, or None."""
    if path.suffix == ".py":
        meta = read_py_metadata(path)
        return meta.get("Authority")
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None
    fm = _MD_FRONTMATTER_RE.match(text)
    if fm:
        m = re.search(r"^\s*Authority\s*:\s*(.+)", fm.group(1), re.MULTILINE)
        if m:
            return m.group(1).strip()
    return None


# ---------------------------------------------------------------------------
# 8. Authority chain tracer
# ---------------------------------------------------------------------------


def show_chain(rel_path: str, root: Path) -> list[str]:
    """Trace the authority chain starting at *rel_path*.

    Returns:
        Ordered list [rel_path, authority_target, ...] ending at "SELF" or
        a root file that claims SELF as its own authority.
    """
    visited: list[str] = []
    current = rel_path.replace("\\", "/").lstrip("./")

    MAX_DEPTH = 20  # guard against cycles
    for _ in range(MAX_DEPTH):
        if current in visited:
            visited.append(f"[CYCLE detected: {current}]")
            break
        visited.append(current)

        # Determine authority for this file
        file_path = root / current
        if file_path.exists():
            auth = _get_authority_value(file_path)
            if auth is None:
                # Fall back to map-based resolution
                auth = resolve_authority(current)
        else:
            auth = resolve_authority(current)

        if auth == "SELF" or auth is None or not isinstance(auth, str):
            break

        # Normalise the auth path
        next_rel = auth.replace("\\", "/").lstrip("./")
        current = next_rel

    return visited


# ---------------------------------------------------------------------------
# 9. Validate a single file
# ---------------------------------------------------------------------------


def validate_file(rel_path: str, root: Path) -> dict[str, Any]:
    """Validate compliance of a single file.

    Returns:
        {file, has_authority, has_summary, authority_value, chain_valid, issues: list[str]}
    """
    path = root / rel_path
    issues: list[str] = []

    has_auth = _file_has_authority(path)
    auth_val = _get_authority_value(path) if has_auth else None
    has_summ = has_formal_summary(path) if path.suffix == ".py" else None

    if not has_auth:
        issues.append("Missing Authority field")
    if path.suffix == ".py" and not has_summ and not _is_tiny_init(path):
        issues.append("Missing 形式化摘要 block")

    chain_valid = True
    if auth_val and isinstance(auth_val, str) and auth_val != "SELF":
        auth_target = root / auth_val
        if not auth_target.exists():
            chain_valid = False
            issues.append(f"Authority target not found: {auth_val}")

    return {
        "file": rel_path,
        "has_authority": has_auth,
        "has_summary": has_summ,
        "authority_value": auth_val,
        "chain_valid": chain_valid,
        "issues": issues,
    }


# ---------------------------------------------------------------------------
# CLI helpers
# ---------------------------------------------------------------------------


def _print_audit_text(result: dict[str, Any], domain_filter: str | None) -> None:
    """Print audit results in human-readable text format."""
    total = result["total"]
    miss_auth = result["missing_authority"]
    miss_sum = result["missing_summary"]
    broken = result["broken_chain"]

    if domain_filter:
        miss_auth = [f for f in miss_auth if domain_filter in f]
        miss_sum = [f for f in miss_sum if domain_filter in f]
        broken = [f for f in broken if domain_filter in f]

    click.echo(f"\n{'='*70}")
    click.echo("  Authority Chain Audit Report")
    click.echo(f"{'='*70}")
    click.echo(f"  Total files scanned : {total}")
    click.echo(f"  Missing Authority   : {len(miss_auth)}")
    click.echo(f"  Missing 形式化摘要  : {len(miss_sum)}")
    click.echo(f"  Broken chain links  : {len(broken)}")
    click.echo(f"{'='*70}\n")

    if miss_auth:
        click.echo(f"⚠️  Missing Authority ({len(miss_auth)} files):")
        for f in miss_auth[:50]:
            click.echo(f"   {f}")
        if len(miss_auth) > 50:
            click.echo(f"   … and {len(miss_auth) - 50} more")
        click.echo()

    if miss_sum:
        click.echo(f"⚠️  Missing 形式化摘要 ({len(miss_sum)} .py files):")
        for f in miss_sum[:50]:
            click.echo(f"   {f}")
        if len(miss_sum) > 50:
            click.echo(f"   … and {len(miss_sum) - 50} more")
        click.echo()

    if broken:
        click.echo(f"🔗  Broken chain links ({len(broken)} files):")
        for f in broken[:20]:
            click.echo(f"   {f}")
        click.echo()

    # Domain breakdown
    by_domain = result["stats"]["by_domain"]
    if by_domain:
        click.echo("📊  By Domain:")
        for domain, counts in sorted(by_domain.items()):
            pct = 100 * counts["ok"] // max(counts["total"], 1)
            bar_len = counts["ok"] * 20 // max(counts["total"], 1)
            bar = "█" * bar_len + "░" * (20 - bar_len)
            click.echo(f"   {domain:<35} [{bar}] {pct:3d}%  "
                f"({counts['ok']}/{counts['total']})")
        click.echo()


def _run_fix(
    root: Path,
    dry_run: bool = False,
    py_only: bool = False,
    md_only: bool = False,
    path_filter: Path | None = None,
) -> int:
    """Run fix across all applicable files and report summary."""
    if path_filter:
        targets = [root / path_filter] if (root / path_filter).exists() else []
        if not targets:
            click.echo(f"❌  Path not found: {root / path_filter}")
            return 1
    else:
        exts: list[str] = []
        if not md_only:
            exts.append(".py")
        if not py_only:
            exts.append(".md")
        targets = _iter_files(root, exts)

    added_auth = 0
    added_sum = 0
    skipped = 0
    errors = 0

    for target in targets:
        rel = target.relative_to(root).as_posix()
        # Skip L0-Genome roots
        if rel.startswith("nucleus/Z-Core/L0-Genome/"):
            skipped += 1
            continue

        try:
            if target.suffix == ".py":
                r = fix_py_file(target, root, dry_run=dry_run)
            elif target.suffix == ".md":
                r = fix_md_file(target, root, dry_run=dry_run)
            else:
                continue
        except Exception as exc:  # noqa: BLE001
            click.echo(f"  ✗  {rel}: {exc}")
            errors += 1
            continue

        if r.get("skipped"):
            skipped += 1
            continue
        if r.get("added_authority"):
            added_auth += 1
            tag = "[DRY-RUN] " if dry_run else ""
            click.echo(f"  {tag}✓  Authority added  → {rel}")
        if r.get("added_summary"):
            added_sum += 1
            if not r.get("added_authority"):
                tag = "[DRY-RUN] " if dry_run else ""
                click.echo(f"  {tag}✓  Summary  added  → {rel}")

    prefix = "[DRY-RUN] " if dry_run else ""
    click.echo(f"\n{prefix}Fix complete:")
    click.echo(f"  Authority fields added : {added_auth}")
    click.echo(f"  形式化摘要 blocks added: {added_sum}")
    click.echo(f"  Skipped                : {skipped}")
    if errors:
        click.echo(f"  Errors                 : {errors}")
    return 0 if errors == 0 else 1


# ---------------------------------------------------------------------------
# CLI entry point
# ---------------------------------------------------------------------------


def build_parser() -> argparse.ArgumentParser:  # noqa: PLR0915
    """Build and return the argument parser."""
    parser = argparse.ArgumentParser(
        prog="authority_chain_enforcer.py",
        description="Authority Chain Enforcer — audit and fix governance metadata",
    )
    sub = parser.add_subparsers(dest="command", metavar="<command>")
    sub.required = True

    # --- audit ---
    p_audit = sub.add_parser("audit", help="Audit authority compliance across the codebase")
    p_audit.add_argument(
        "--format",
        choices=["text", "json"],
        default="text",
        help="Output format (default: text)",
    )
    p_audit.add_argument(
        "--domain",
        metavar="DOMAIN",
        default=None,
        help="Filter results to a specific domain prefix",
    )

    # --- fix ---
    p_fix = sub.add_parser("fix", help="Insert missing Authority fields and 形式化摘要 blocks")
    p_fix.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would change without modifying files",
    )
    p_fix.add_argument("--py-only", action="store_true", help="Fix Python files only")
    p_fix.add_argument("--md-only", action="store_true", help="Fix Markdown files only")
    p_fix.add_argument(
        "--path",
        type=Path,
        metavar="PATH",
        default=None,
        help="Fix a specific file or directory (relative to repo root)",
    )

    # --- chain ---
    p_chain = sub.add_parser("chain", help="Trace the authority chain for a file")
    p_chain.add_argument("file", help="File path relative to repo root")

    # --- validate ---
    p_validate = sub.add_parser("validate", help="Validate compliance of a single file")
    p_validate.add_argument("file", help="File path relative to repo root")

    # --- report ---
    p_report = sub.add_parser("report", help="Generate a full JSON compliance report")
    p_report.add_argument(
        "--output",
        metavar="FILE",
        default="authority_report.json",
        help="Output file (default: authority_report.json)",
    )

    return parser


def _find_root() -> Path:
    """Locate the repository root (directory containing this script's ancestors)."""
    # Walk up from this file until we find pyproject.toml or .git
    here = Path(__file__).resolve()
    for parent in [here, *here.parents]:
        if (parent / "pyproject.toml").exists() or (parent / ".git").exists():
            return parent
    return Path.cwd()


def main(argv: list[str] | None = None) -> int:
    """CLI entry point."""
    parser = build_parser()
    args = parser.parse_args(argv)

    root = _find_root()

    cmd = args.command

    if cmd == "audit":
        result = audit(root)
        if args.format == "json":
            click.echo(json.dumps(result, indent=2))
        else:
            _print_audit_text(result, getattr(args, "domain", None))
        missing = len(result["missing_authority"]) + len(result["missing_summary"])
        return 0 if missing == 0 else 1

    if cmd == "fix":
        return _run_fix(
            root,
            dry_run=args.dry_run,
            py_only=args.py_only,
            md_only=args.md_only,
            path_filter=args.path,
        )

    if cmd == "chain":
        chain = show_chain(args.file, root)
        click.echo(f"\nAuthority chain for: {args.file}")
        for i, link in enumerate(chain):
            indent = "  " * i
            symbol = "└─" if i == len(chain) - 1 else "├─"
            click.echo(f"  {indent}{symbol} {link}")
        return 0

    if cmd == "validate":
        result = validate_file(args.file, root)
        click.echo(f"\nValidation: {result['file']}")
        click.echo(f"  Authority present : {'✓' if result['has_authority'] else '✗'}")
        if result["has_summary"] is not None:
            click.echo(f"  形式化摘要 present: {'✓' if result['has_summary'] else '✗'}")
        if result["authority_value"]:
            click.echo(f"  Authority value   : {result['authority_value']}")
        click.echo(f"  Chain valid       : {'✓' if result['chain_valid'] else '✗'}")
        if result["issues"]:
            click.echo("\n  Issues:")
            for issue in result["issues"]:
                click.echo(f"    ✗ {issue}")
        else:
            click.echo("\n  ✓  All checks passed")
        return 0 if not result["issues"] else 1

    if cmd == "report":
        result = audit(root)
        out_path = Path(args.output)
        out_path.write_text(json.dumps(result, indent=2), encoding="utf-8")
        click.echo(f"✓  Report written to {out_path}")
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
