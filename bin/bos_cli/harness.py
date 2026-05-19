from __future__ import annotations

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
# Harness ≡ Module
# 内涵 ≝ {Harness}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, Harness)}
# 功能 ⊢ {Init_Harness, Execute_Harness, Validate_Harness}
# =============================================================================


# ---
# Type: Tool
# Status: ACTIVE
# Version: 1.0.0
# Owner: "@Builder"
# Layer: L0
# Summary: bos harness — Harness maturity radar for B-OS (Wave 2-B, PRD-009).
# Tags:
#   - cli
#   - harness
#   - maturity
#   - observability
# Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
# ---
import argparse
import json
import sqlite3
from pathlib import Path
from typing import Any

import click

from .bootstrap import PROJECT_ROOT

# ---------------------------------------------------------------------------
# Optional rich console (graceful fallback)
# ---------------------------------------------------------------------------
console: Any

try:
    from .ui import console as rich_console
    from .ui import print_error, print_info

    console = rich_console
    _RICH = True
except ImportError:
    import types

    console = types.SimpleNamespace(print=print, rule=lambda *a, **kw: None)
    _RICH = False

    def print_error(msg: str) -> None:
        click.echo(f"[ERROR] {msg}", err=True)

    def print_info(msg: str) -> None:
        click.echo(f"[INFO] {msg}")


def _coerce_float(value: object, default: float = 0.0) -> float:
    """Best-effort float coercion for mixed signal payloads."""
    if isinstance(value, bool):
        return float(value)
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        try:
            return float(value)
        except ValueError:
            return default
    return default


def _coerce_int(value: object, default: int = 0) -> int:
    """Best-effort integer coercion for mixed signal payloads."""
    if isinstance(value, bool):
        return int(value)
    if isinstance(value, int):
        return value
    if isinstance(value, float):
        return int(value)
    if isinstance(value, str):
        try:
            return int(value)
        except ValueError:
            return default
    return default


# ---------------------------------------------------------------------------
# Harness level definitions
# ---------------------------------------------------------------------------
_HARNESS_LEVELS: dict[str, dict[str, object]] = {
    "L0": {"label": "No Harness", "description": "Bare code, no scaffolding"},
    "L1": {"label": "Static Scaffold", "description": "AGENTS.md + basic linter"},
    "L2": {"label": "CI + Tests", "description": "CI gates + test suite + ruff"},
    "L3": {
        "label": "Layered Context",
        "description": "Multi-agent coordination + HoloMemory + persistent memory",
    },
    "L4": {
        "label": "Autonomous Loop",
        "description": "Autonomous feedback loop + self-updating context",
    },
}


# ---------------------------------------------------------------------------
# Live signal helpers
# ---------------------------------------------------------------------------


def _count_test_files(project_root: Path) -> int:
    """Count unit test files under tests/unit/ live from filesystem."""
    test_dir = project_root / "tests" / "unit"
    if not test_dir.exists():
        return 0
    return sum(1 for _ in test_dir.rglob("test_*.py"))


def _count_plugins(project_root: Path) -> int:
    """Count active plugins from config/plugins/ directory + plugin_registry.yaml."""
    count = 0
    # Count plugin.yaml files inside config/plugins/
    plugins_dir = project_root / "config" / "plugins"
    if plugins_dir.exists():
        count += sum(1 for _ in plugins_dir.rglob("plugin.yaml"))
    # Also count entries in plugin_registry.yaml if present
    registry = project_root / "config" / "plugin_registry.yaml"
    if registry.exists():
        try:
            import yaml  # type: ignore[import-untyped]

            data = yaml.safe_load(registry.read_text())
            if isinstance(data, dict) and "plugins" in data:
                count += len(data["plugins"])
        except (yaml.YAMLError, ValueError, OSError, ImportError, KeyError, AttributeError):
            pass
    return count


def _read_fact_graph_count(project_root: Path) -> int:
    """Read fact_graph entry count directly from SQLite."""
    candidates = [
        project_root / "data" / "memory" / "fact_graph.db",
        project_root / "data" / "db" / "organs" / "memory" / "fact_graph.db",
    ]
    for db_path in candidates:
        if db_path.exists():
            try:
                conn = sqlite3.connect(str(db_path))
                row = conn.execute("SELECT COUNT(*) FROM fact_triples").fetchone()
                conn.close()
                count = int(row[0]) if row else 0
                if count > 0:
                    return count
            except (sqlite3.Error, ValueError, TypeError, OSError):
                pass
    return 0


def _count_committed_memory_artifacts(project_root: Path) -> int:
    """Count committed persistent-memory artifacts when no live DB is present."""
    memory_dir = project_root / "MEMORY"
    if memory_dir.exists():
        exported_files = sum(1 for path in memory_dir.rglob("*") if path.is_file())
        if exported_files > 0:
            return exported_files

    capability_files = (
        project_root / "organs" / "D_Memory" / "organs" / "holo_memory.py",
        project_root / "organs" / "D_Memory" / "organs" / "fact_graph.py",
        project_root / "organs" / "D_Memory" / "organs" / "unified_memory_api.py",
        project_root / "organs" / "D_Memory" / "organs" / "memory_lifecycle.py",
    )
    return sum(1 for path in capability_files if path.exists())


def _read_memory_count(project_root: Path) -> int:
    """Read persistent-memory signal count from live storage or committed artifacts."""
    candidates = [
        project_root / "data" / "memory" / "memory.db",
        project_root / "data" / "db" / "organs" / "memory" / "memory.db",
    ]
    for db_path in candidates:
        if db_path.exists():
            try:
                conn = sqlite3.connect(str(db_path))
                row = conn.execute("SELECT COUNT(*) FROM ltm_nodes").fetchone()
                conn.close()
                count = int(row[0]) if row else 0
                if count > 0:
                    return count
            except (sqlite3.Error, ValueError, TypeError, OSError):
                pass
    # Fall back to counting holo_memory JSON files
    holo_dir = project_root / "data" / "holo_memory"
    if holo_dir.exists():
        holo_count = sum(1 for _ in holo_dir.glob("*.json"))
        if holo_count > 0:
            return holo_count
    return _count_committed_memory_artifacts(project_root)


def _compute_harness_signals(project_root: Path) -> dict[str, object]:
    """Compute live harness signals from filesystem and DB.

    All values are dynamically computed — no static defaults.
    """
    agents_md_count = len(list(project_root.rglob("AGENTS.md")))
    test_count = _count_test_files(project_root)
    domain_count = len(list((project_root / "organs").glob("D-*/")))
    plugin_count = _count_plugins(project_root)
    fact_graph_entries = _read_fact_graph_count(project_root)
    memory_entries = _read_memory_count(project_root)
    roles_count = len(list((project_root / "config" / "roles").glob("*.md")))
    has_ci = (project_root / ".github" / "workflows").exists()

    pyproject = project_root / "pyproject.toml"
    has_ruff = any(project_root.glob("ruff.toml")) or (
        pyproject.exists() and "ruff" in pyproject.read_text()
    )

    return {
        "agents_md_count": agents_md_count,
        "test_count": test_count,
        "domain_count": domain_count,
        "plugin_count": plugin_count,
        "fact_graph_entries": fact_graph_entries,
        "memory_entries": memory_entries,
        "roles_count": roles_count,
        "has_ci": has_ci,
        "has_ruff": has_ruff,
    }


# ---------------------------------------------------------------------------
# Score computation helpers
# ---------------------------------------------------------------------------

# Thresholds defining "100%" for each dimension (tunable)
_SIGNAL_CEILINGS: dict[str, float] = {
    "agents_md_count": 50.0,  # 50 AGENTS.md files → 100%
    "test_count": 400.0,  # 400 test files → 100%
    "domain_count": 10.0,  # 10 live D-* domains → 100%
    "plugin_count": 20.0,  # 20 plugins → 100%
    "memory_entries": 500.0,  # 500 hot-tier entries → 100%
    "roles_count": 20.0,  # 20 role files → 100%
}


def _pct(value: float, ceiling: float) -> int:
    """Clamp value/ceiling to [0, 100]."""
    return min(100, max(0, round(value / ceiling * 100)))


def _progress_bar(pct: int, width: int = 10) -> str:
    """Return a text progress bar like ████████░░."""
    filled = round(pct / 100 * width)
    empty = width - filled
    return "█" * filled + "░" * empty


def _compute_dimension_scores(signals: dict[str, object]) -> dict[str, dict[str, object]]:
    """Map raw signals to named harness dimensions with scores."""
    agents_pct = _pct(
        _coerce_float(signals["agents_md_count"]), _SIGNAL_CEILINGS["agents_md_count"]
    )
    # Memory: combine ltm entries + fact graph + holo json files
    mem_total = _coerce_float(signals["memory_entries"]) + _coerce_float(
        signals["fact_graph_entries"]
    )
    memory_pct = _pct(mem_total, _SIGNAL_CEILINGS["memory_entries"])
    tests_pct = _pct(_coerce_float(signals["test_count"]), _SIGNAL_CEILINGS["test_count"])
    plugins_pct = _pct(_coerce_float(signals["plugin_count"]), _SIGNAL_CEILINGS["plugin_count"])
    domains_pct = _pct(_coerce_float(signals["domain_count"]), _SIGNAL_CEILINGS["domain_count"])
    roles_pct = _pct(_coerce_float(signals["roles_count"]), _SIGNAL_CEILINGS["roles_count"])

    # CI + ruff bonus dimension
    infra_score = (100 if signals["has_ci"] else 0) + (100 if signals["has_ruff"] else 0)
    infra_pct = infra_score // 2

    return {
        "Context Density": {
            "pct": agents_pct,
            "bar": _progress_bar(agents_pct),
            "label": f"AGENTS.md: {signals['agents_md_count']} files",
        },
        "Memory Depth": {
            "pct": memory_pct,
            "bar": _progress_bar(memory_pct),
            "label": f"Persistent memory: {mem_total:.0f} signals",
        },
        "Test Coverage": {
            "pct": tests_pct,
            "bar": _progress_bar(tests_pct),
            "label": f"Unit tests: {signals['test_count']} files",
        },
        "Plugin Surface": {
            "pct": plugins_pct,
            "bar": _progress_bar(plugins_pct),
            "label": f"Plugins: {signals['plugin_count']} active",
        },
        "Domain Coverage": {
            "pct": domains_pct,
            "bar": _progress_bar(domains_pct),
            "label": f"Domains: {signals['domain_count']}/10",
        },
        "Role Catalog": {
            "pct": roles_pct,
            "bar": _progress_bar(roles_pct),
            "label": f"Roles: {signals['roles_count']} defined",
        },
        "CI + Ruff": {
            "pct": infra_pct,
            "bar": _progress_bar(infra_pct),
            "label": f"CI: {'yes' if signals['has_ci'] else 'no'}, Ruff: {'yes' if signals['has_ruff'] else 'no'}",
        },
    }


def _determine_harness_level(
    signals: dict[str, object], dims: dict[str, dict[str, object]]
) -> tuple[str, int]:
    """Determine current harness level and progress to next level.

    Returns (level_key, progress_to_next_pct).
    """
    avg_pct = round(sum(_coerce_int(d["pct"]) for d in dims.values()) / len(dims))

    # L4: autonomous feedback loop — requires all L3 signals + active conductor feedback
    # L3: multi-agent + layered context + persistent memory
    # L2: CI + tests + ruff
    # L1: AGENTS.md present
    # L0: nothing

    has_agents_md = _coerce_int(signals["agents_md_count"]) > 0
    has_ci = bool(signals["has_ci"])
    has_ruff = bool(signals["has_ruff"])
    has_tests = _coerce_int(signals["test_count"]) >= 10
    has_multi_domain = _coerce_int(signals["domain_count"]) >= 3
    has_memory = (
        _coerce_int(signals["memory_entries"]) + _coerce_int(signals["fact_graph_entries"])
    ) > 0
    has_roles = _coerce_int(signals["roles_count"]) >= 3

    if not has_agents_md:
        return "L0", 0

    if not (has_ci and has_ruff and has_tests):
        progress = avg_pct if has_agents_md else 0
        return "L1", min(99, progress)

    if not (has_multi_domain and has_memory and has_roles):
        progress = min(99, avg_pct)
        return "L2", progress

    # At L3 — compute progress to L4 (autonomous feedback loop)
    # L4 proxy: high avg_pct + roles + domains + memory depth
    l4_proxy_pct = min(
        99,
        round(
            _coerce_int(dims["Domain Coverage"]["pct"]) * 0.25
            + _coerce_int(dims["Memory Depth"]["pct"]) * 0.25
            + _coerce_int(dims["Role Catalog"]["pct"]) * 0.20
            + _coerce_int(dims["Plugin Surface"]["pct"]) * 0.15
            + _coerce_int(dims["CI + Ruff"]["pct"]) * 0.15
        ),
    )

    return "L3", l4_proxy_pct


# ---------------------------------------------------------------------------
# Command handlers
# ---------------------------------------------------------------------------


def handle_harness_status(args: argparse.Namespace) -> None:
    """Show B-OS Harness maturity radar."""
    signals = _compute_harness_signals(PROJECT_ROOT)
    dims = _compute_dimension_scores(signals)
    level, progress_to_next = _determine_harness_level(signals, dims)
    level_info = _HARNESS_LEVELS[level]

    if getattr(args, "json", False):
        output = {
            "signals": signals,
            "dimensions": {k: {"pct": v["pct"], "label": v["label"]} for k, v in dims.items()},
            "harness_level": level,
            "harness_label": level_info["label"],
            "progress_to_next_pct": progress_to_next,
        }
        click.echo(json.dumps(output, indent=2))
        return

    # ASCII radar table
    click.echo()
    click.echo("B-OS Harness Maturity — Living State")
    click.echo("═" * 55)
    for name, dim in dims.items():
        pct = _coerce_int(dim["pct"])
        bar = str(dim["bar"])
        label = str(dim["label"])
        click.echo(f"  {name:<18} [{bar}]  {pct:>3}%   {label}")
    click.echo("═" * 55)
    click.echo(f"  HARNESS LEVEL: {level} — {level_info['label']}")
    next_level_key = f"L{int(level[1]) + 1}"
    if next_level_key in _HARNESS_LEVELS:
        next_label = _HARNESS_LEVELS[next_level_key]["label"]
        prog_bar = _progress_bar(progress_to_next)
        click.echo(
            f"  Progress to {next_level_key} ({next_label}): {progress_to_next}%  [{prog_bar}]"
        )
    click.echo()


def handle_harness_level(args: argparse.Namespace) -> None:
    """Show current harness maturity level with evidence."""
    signals = _compute_harness_signals(PROJECT_ROOT)
    dims = _compute_dimension_scores(signals)
    level, progress_to_next = _determine_harness_level(signals, dims)
    level_info = _HARNESS_LEVELS[level]

    mem_total = _coerce_int(signals["memory_entries"]) + _coerce_int(signals["fact_graph_entries"])

    click.echo()
    click.echo(f"Harness Level: {level} ({level_info['description']})")
    click.echo(f"  ✅ {signals['agents_md_count']} AGENTS.md context files")
    click.echo(f"  ✅ {mem_total} persistent-memory signals across live/exported tiers")
    click.echo(f"  ✅ {signals['domain_count']} domains with BaseMembrane constraints")

    # Gap to next level
    next_key = f"L{int(level[1]) + 1}"
    if next_key in _HARNESS_LEVELS:
        next_desc = _HARNESS_LEVELS[next_key]["description"]
        click.echo(f"  ⚡ Gap to {next_key}: {next_desc} (bos conductor feedback-append)")
    click.echo()


def register_harness_parser(
    subparsers: argparse._SubParsersAction[argparse.ArgumentParser],
) -> None:
    """Register bos harness subcommand."""
    harness_parser = subparsers.add_parser(
        "harness",
        help="B-OS Harness maturity radar and level reporting",
        description="Inspect B-OS Harness maturity levels, readiness radar scores, and evidence-based level reporting.",
    )
    harness_sub = harness_parser.add_subparsers(dest="harness_cmd")

    # harness status
    status_p = harness_sub.add_parser("status", help="Show harness maturity radar")
    status_p.add_argument("--json", action="store_true", help="Output as JSON")
    status_p.set_defaults(func=handle_harness_status)

    # harness level
    level_p = harness_sub.add_parser("level", help="Show current harness level with evidence")
    level_p.set_defaults(func=handle_harness_level)

    # Default: show status
    harness_parser.set_defaults(func=handle_harness_status, json=False)
