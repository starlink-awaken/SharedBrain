"""bos workflow — Execution strategy and thinking-path CLI for B-OS.

Commands
--------
bos workflow list               list available execution strategies
bos workflow thinking           list thinking paths / cognitive modes
bos workflow recommend          recommend strategy for given constraints
bos workflow report             show current workflow summary
"""

from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Workflow_CLI ≡ Module
# 内涵 ≝ {handle_workflow, register_workflow_parser}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, Workflow_CLI)}
# 功能 ⊢ {List_Strategies, List_Thinking, Recommend, Report}
# =============================================================================


import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# Ensure project root is importable
# ---------------------------------------------------------------------------
_project_root = Path(__file__).resolve().parents[2]
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))

# ---------------------------------------------------------------------------
# Optional rich console (graceful fallback)
# ---------------------------------------------------------------------------
try:
    from .ui import console, print_error, print_info  # type: ignore[import]

    _RICH = True
except ImportError:
    import types

    console = types.SimpleNamespace(print=print, rule=lambda *a, **kw: None)  # type: ignore[assignment]
    _RICH = False

    def print_error(msg: str) -> None:  # type: ignore[misc]
        print(f"[ERROR] {msg}", file=sys.stderr)

    def print_info(msg: str) -> None:  # type: ignore[misc]
        print(f"[INFO] {msg}")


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
        print("\n=== Execution Strategies ===")
    for name, info in _STRATEGIES.items():
        risk_icon = {"low": "🟢", "medium": "🟡", "high": "🔴"}.get(str(info["risk"]), "⚪")
        print(f"  {name:<26}  {risk_icon}  {info['description']}")
    print()


def handle_workflow_thinking() -> None:
    """List thinking paths / cognitive modes."""
    if _RICH:
        console.rule("[bold cyan]Thinking Paths")
    else:
        print("\n=== Thinking Paths ===")
    for name, description in _THINKING_PATHS.items():
        print(f"  {name:<22}  {description}")
    print()


def handle_workflow_recommend(constraint: str) -> None:
    """Recommend a strategy based on the given constraint keyword."""
    constraint_lower = constraint.lower()
    # Direct match
    for key, strategy in _CONSTRAINT_MAP.items():
        if key in constraint_lower:
            strategy_info = _STRATEGIES[strategy]
            print(f"\nRecommended strategy for '{constraint}': {strategy}")
            print(f"  {strategy_info['description']}")
            print(f"  Best for : {strategy_info['best_for']}")
            print(f"  Risk     : {strategy_info['risk']}")
            return
    # Fallback
    print(f"\nNo specific match for '{constraint}'. Defaulting to: sequential")
    print(f"  {_STRATEGIES['sequential']['description']}")
    print(f"  Best for : {_STRATEGIES['sequential']['best_for']}")


def handle_workflow_report() -> None:
    """Show a workflow summary: strategy count, thinking paths, and gate status."""
    if _RICH:
        console.rule("[bold cyan]Workflow Summary")
    else:
        print("\n=== Workflow Summary ===")
    print(f"  Registered strategies  : {len(_STRATEGIES)}")
    print(f"  Thinking paths         : {len(_THINKING_PATHS)}")
    print(f"  Constraint keywords    : {', '.join(_CONSTRAINT_MAP.keys())}")
    print()
    print("  Gate review checklist items (standard):")
    gate_items = [
        "tests_increase",
        "ruff_clean",
        "no_new_failures",
        "commits_present",
        "docs_updated",
    ]
    for item in gate_items:
        print(f"    - {item}")
    print()


def handle_workflow(args) -> None:  # noqa: ANN001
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


def register_workflow_parser(subparsers) -> None:  # noqa: ANN001
    """Register 'bos workflow' subcommand with its sub-subcommands."""
    workflow_parser = subparsers.add_parser(
        "workflow",
        help="Execution strategies and thinking paths",
    )
    workflow_subparsers = workflow_parser.add_subparsers(
        dest="workflow_cmd",
        required=True,
    )

    # list
    workflow_subparsers.add_parser(
        "list",
        help="List available execution strategies",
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
