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
"""bos workflow — Execution strategy and thinking-path CLI for B-OS.

Commands
--------
bos workflow list               list available execution strategies
bos workflow thinking           list thinking paths / cognitive modes
bos workflow recommend          recommend strategy for given constraints
bos workflow report             show current workflow summary
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Workflow_CLI ≡ Module
# 内涵 ≝ {handle_workflow, register_workflow_parser}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, Workflow_CLI)}
# 功能 ⊢ {List_Strategies, List_Thinking, Recommend, Report}
# =============================================================================
import argparse
import sys
from typing import Any

import click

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


# ---------------------------------------------------------------------------
# Strategy catalogue
# ---------------------------------------------------------------------------

_STRATEGIES: dict[str, dict[str, object]] = {
    "sequential": {
        "description": "Linear phase-by-phase execution (default for new workstreams)",
        "best_for": "Well-defined requirements, single team, stable scope",
        "risk": "low",
        "parallelism": 1,
    },
    "parallel_workstreams": {
        "description": "Multiple independent workstreams running concurrently",
        "best_for": "Large teams, independent deliverables, tight deadlines",
        "risk": "medium",
        "parallelism": 4,
    },
    "spike_then_build": {
        "description": "Short research spike → validate assumptions → full build",
        "best_for": "High uncertainty, novel technology, R&D phases",
        "risk": "medium",
        "parallelism": 1,
    },
    "tdd_micro_cycle": {
        "description": "Red-Green-Refactor micro-cycles with browser validation",
        "best_for": "UI components, API contracts, any user-facing feature",
        "risk": "low",
        "parallelism": 1,
    },
    "gate_driven": {
        "description": "Phase gates with explicit quality checks before advancing",
        "best_for": "Regulated environments, high-stakes deployments",
        "risk": "low",
        "parallelism": 1,
    },
    "event_storming": {
        "description": "Domain modelling workshop → bounded contexts → build",
        "best_for": "Complex domain logic, greenfield systems, DDD adoption",
        "risk": "medium",
        "parallelism": 2,
    },
}

_THINKING_PATHS: dict[str, str] = {
    "first_principles": "Decompose assumptions → rebuild from axioms",
    "tree_of_thought": "Branch multiple hypotheses → evaluate each path → converge",
    "red_team": "Adversarial challenge of every assumption and decision",
    "council": "Multi-agent debate across roles (CTO / CPO / QA / Security)",
    "iterative_depth": "Shallow pass → deepen on highest-value areas",
    "constraint_driven": "Enumerate hard constraints → design within them",
    "retrospective": "Post-hoc analysis — what worked, what didn't, what to change",
    "okr_alignment": "Map work to Objectives → measure Key Results",
}

_CONSTRAINT_MAP: dict[str, str] = {
    "deadline": "parallel_workstreams",
    "quality": "tdd_micro_cycle",
    "uncertainty": "spike_then_build",
    "regulated": "gate_driven",
    "domain": "event_storming",
    "simple": "sequential",
}


# ---------------------------------------------------------------------------
# Handlers
# ---------------------------------------------------------------------------


def handle_workflow_list() -> None:
    """List available execution strategies."""
    if _RICH:
        console.rule("[bold cyan]Execution Strategies")
    else:
        click.echo("\n=== Execution Strategies ===")
    for name, info in _STRATEGIES.items():
        risk_icon = {"low": "🟢", "medium": "🟡", "high": "🔴"}.get(str(info["risk"]), "⚪")
        click.echo(f"  {name:<26}  {risk_icon}  {info['description']}")
    click.echo()


def handle_workflow_thinking() -> None:
    """List thinking paths / cognitive modes."""
    if _RICH:
        console.rule("[bold cyan]Thinking Paths")
    else:
        click.echo("\n=== Thinking Paths ===")
    for name, description in _THINKING_PATHS.items():
        click.echo(f"  {name:<22}  {description}")
    click.echo()


def handle_workflow_recommend(constraint: str) -> None:
    """Recommend a strategy based on the given constraint keyword."""
    constraint_lower = constraint.lower()
    # Direct match
    for key, strategy in _CONSTRAINT_MAP.items():
        if key in constraint_lower:
            strategy_info = _STRATEGIES[strategy]
            click.echo(f"\nRecommended strategy for '{constraint}': {strategy}")
            click.echo(f"  {strategy_info['description']}")
            click.echo(f"  Best for : {strategy_info['best_for']}")
            click.echo(f"  Risk     : {strategy_info['risk']}")
            return
    # Fallback
    click.echo(f"\nNo specific match for '{constraint}'. Defaulting to: sequential")
    click.echo(f"  {_STRATEGIES['sequential']['description']}")
    click.echo(f"  Best for : {_STRATEGIES['sequential']['best_for']}")


def handle_workflow_report() -> None:
    """Show a workflow summary: strategy count, thinking paths, and gate status."""
    if _RICH:
        console.rule("[bold cyan]Workflow Summary")
    else:
        click.echo("\n=== Workflow Summary ===")
    click.echo(f"  Registered strategies  : {len(_STRATEGIES)}")
    click.echo(f"  Thinking paths         : {len(_THINKING_PATHS)}")
    click.echo(f"  Constraint keywords    : {', '.join(_CONSTRAINT_MAP.keys())}")
    click.echo()
    click.echo("  Gate review checklist items (standard):")
    gate_items = [
        "tests_increase",
        "ruff_clean",
        "no_new_failures",
        "commits_present",
        "docs_updated",
    ]
    for item in gate_items:
        click.echo(f"    - {item}")
    click.echo()


def handle_workflow(args: argparse.Namespace) -> None:
    """Dispatch workflow subcommand."""
    cmd = args.workflow_cmd

    if cmd == "list":
        handle_workflow_list()
    elif cmd == "thinking":
        handle_workflow_thinking()
    elif cmd == "recommend":
        constraint = getattr(args, "constraint", "simple")
        handle_workflow_recommend(constraint)
    elif cmd == "report":
        handle_workflow_report()
    else:
        print_error(f"Unknown workflow subcommand: {cmd}")
        sys.exit(1)


# ---------------------------------------------------------------------------
# Parser registration
# ---------------------------------------------------------------------------


def register_workflow_parser(
    subparsers: argparse._SubParsersAction[argparse.ArgumentParser],
) -> None:
    """Register 'bos workflow' subcommand with its sub-subcommands."""
    workflow_parser = subparsers.add_parser(
        "workflow",
        help="Execution strategies and thinking paths",
        description="Browse and apply B-OS execution strategies, cognitive thinking paths, and workflow recommendations.",
    )
    workflow_subparsers = workflow_parser.add_subparsers(
        dest="workflow_cmd",
        required=True,
    )

    # list
    workflow_subparsers.add_parser(
        "list",
        help="List all registered execution strategies with risk rating and description",
        description=(
            "List all available B-OS execution strategies.\n\n"
            "Each entry shows the strategy name, risk level (🟢/🟡/🔴), and a\n"
            "description of when and why to apply it.\n\n"
            "Strategies:\n"
            "  sequential             Linear phase-by-phase execution (default)\n"
            "  parallel_workstreams   Multiple independent workstreams concurrently\n"
            "  spike_then_build       Research spike → validate → build\n"
            "  tdd_micro_cycle        Red-Green-Refactor with browser validation\n"
            "  gate_driven            Phase gates with explicit quality checks\n"
            "  event_storming         Domain modelling workshop → bounded contexts\n\n"
            "Examples:\n"
            "  bos workflow list\n"
            "  bos workflow recommend deadline\n"
            "  bos workflow thinking\n"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    # thinking
    workflow_subparsers.add_parser(
        "thinking",
        help="List thinking paths / cognitive modes",
    )

    # recommend
    recommend_p = workflow_subparsers.add_parser(
        "recommend",
        help="Recommend a strategy for given constraint",
    )
    recommend_p.add_argument(
        "constraint",
        nargs="?",
        default="simple",
        help="Constraint keyword: deadline, quality, uncertainty, regulated, domain, simple",
    )

    # report
    workflow_subparsers.add_parser(
        "report",
        help="Show current workflow summary",
    )
