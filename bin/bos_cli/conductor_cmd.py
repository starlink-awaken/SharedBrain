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

# ---
# Type: Tool
# Status: ACTIVE
# Version: 2.0.0
# Owner: "@Builder"
# Layer: L0
# Summary: bos conductor — CLI subcommand for phase plans, cycle runs, and gate-review (Phase 10B).
# Tags:
#   - cli
#   - conductor
#   - orchestration
# Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
# ---
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Conductor_CLI ≡ Module
# 内涵 ≝ {handle_conductor, register_conductor_parser}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, Conductor_CLI)}
# 功能 ⊢ {Phase_Plan, Cycle_Run, Gate_Review}
# =============================================================================
# bos conductor — CLI subcommand for cycle and gate-review operations.
import argparse
import json
import sys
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
    from .ui import print_error, print_info, print_success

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

    def print_success(msg: str) -> None:
        click.echo(f"[OK] {msg}")


_CONDUCTOR_STATUS_OPERATIONAL_ERRORS = (
    AttributeError,
    ImportError,
    OSError,
    RuntimeError,
    TypeError,
    ValueError,
)
_CONDUCTOR_STATUS_SUPPORTED_ERROR_MODULE_PREFIXES = (
    "builtins",
    "organs.D_Governance.organs.phase_manager",
)


def _is_supported_conductor_status_error(exc: BaseException) -> bool:
    module_name = type(exc).__module__
    return any(
        module_name == prefix or module_name.startswith(f"{prefix}.")
        for prefix in _CONDUCTOR_STATUS_SUPPORTED_ERROR_MODULE_PREFIXES
    )


# ---------------------------------------------------------------------------
# Phase-plan handler
# ---------------------------------------------------------------------------


def _handle_phase_plan(args: argparse.Namespace) -> None:
    """Show current phase or create a new phase plan."""
    phase_num: int | None = getattr(args, "phase", None)
    title: str | None = getattr(args, "title", None)
    output_json: bool = getattr(args, "json", False)

    try:
        from organs.D_Governance.organs.phase_manager import (
            PhaseManager,
            PhaseStatus,
            ProjectPhase,
        )
    except ImportError as exc:  # pragma: no cover
        print_error(f"PhaseManager unavailable: {exc}")
        sys.exit(1)

    mgr = PhaseManager(project_name="SharedBrain")
    mgr.build_from_history()

    if phase_num is not None and title:
        # Create new phase
        phase_id = f"phase-{phase_num}"
        existing = mgr.get_phase(phase_id)
        if existing:
            print_info(f"Phase {phase_num} already exists: {existing.name}")
        else:
            new_phase = ProjectPhase(phase_id=phase_id, name=title)
            mgr.add_phase(new_phase)
            print_success(f"Created Phase {phase_num}: {title}")

        phase_info: dict[str, object] = {
            "phase_id": phase_id,
            "name": title,
            "status": PhaseStatus.PENDING.value,
            "message": "created",
        }
    elif phase_num is not None:
        # Show specific phase
        phase_id = f"phase-{phase_num}"
        phase = mgr.get_phase(phase_id)
        if phase is None:
            print_error(f"Phase {phase_num} not found. Use --title to create it.")
            sys.exit(1)
        phase_info = {
            "phase_id": phase.phase_id,
            "name": phase.name,
            "status": phase.status.value,
            "tests_added": phase.tests_added,
            "duration_s": phase.duration_s,
        }
    else:
        # Show current / active phase
        active = mgr.get_active_phase()
        if active is None:
            active = mgr.get_next_phase()
        if active is None:
            roadmap = mgr.get_roadmap()
            phase_info = {"roadmap": roadmap, "message": "No active phase"}
        else:
            phase_info = {
                "phase_id": active.phase_id,
                "name": active.name,
                "status": active.status.value,
                "tests_added": active.tests_added,
                "duration_s": active.duration_s,
            }

    if output_json:
        click.echo(json.dumps(phase_info, indent=2))
    else:
        if "roadmap" in phase_info:
            console.rule("[bold cyan]Phase Roadmap")
            roadmap_data = phase_info["roadmap"]
            if isinstance(roadmap_data, list):
                for entry in roadmap_data:
                    click.echo(
                        f"  {entry.get('phase_id', ''):<12}  "
                        f"[{entry.get('status', ''):<10}]  "
                        f"{entry.get('name', '')}"
                    )
        else:
            console.rule("[bold cyan]Phase Plan")
            for k, v in phase_info.items():
                click.echo(f"  {k:<16} {v}")


# ---------------------------------------------------------------------------
# Cycle-run handler
# ---------------------------------------------------------------------------


def _handle_cycle_run(args: argparse.Namespace) -> None:
    """Trigger a CycleRunner.run_iteration or show dry-run plan."""
    dry_run: bool = getattr(args, "dry_run", False)
    context_pairs: list[str] = getattr(args, "context", []) or []
    output_json: bool = getattr(args, "json", False)

    # Build context dict from KEY=VALUE pairs
    context: dict[str, str] = {}
    for pair in context_pairs:
        if "=" in pair:
            k, _, v = pair.partition("=")
            context[k.strip()] = v.strip()
        else:
            print_error(f"Invalid context format: '{pair}'. Use KEY=VALUE.")
            sys.exit(1)

    if dry_run:
        plan_info: dict[str, object] = {
            "dry_run": True,
            "would_run": "CycleRunner.run_iteration",
            "context": context,
            "description": "Dry run: no iteration executed. Would call CycleRunner with provided context.",
        }
        if output_json:
            click.echo(json.dumps(plan_info, indent=2))
        else:
            console.rule("[bold yellow]Cycle Run — DRY RUN")
            click.echo("  Would trigger: CycleRunner.run_iteration(context)")
            if context:
                click.echo("  Context:")
                for k, v in context.items():
                    click.echo(f"    {k} = {v}")
            else:
                click.echo("  Context: (empty)")
            print_info("Use without --dry-run to execute.")
        return

    # Real run
    try:
        from organs.D_Governance.organs.cycle_runner import CycleRunner
    except ImportError as exc:
        print_error(f"CycleRunner unavailable: {exc}")
        sys.exit(1)

    import time
    import uuid

    runner = CycleRunner(base_dir=PROJECT_ROOT)
    iteration_id = str(uuid.uuid4())[:8]
    phase_num = int(context.get("phase", "10"))
    title = context.get("title", f"Cycle-{iteration_id}")

    plan = runner.create_plan(
        phase=phase_num,
        title=title,
        milestones=[],
        purpose=context.get("purpose", "CLI-triggered cycle"),
    )

    result_info: dict[str, object] = {
        "iteration_id": iteration_id,
        "phase": phase_num,
        "title": title,
        "context": context,
        "plan_status": plan.status.value,
        "timestamp": time.time(),
    }

    if output_json:
        click.echo(json.dumps(result_info, indent=2))
    else:
        console.rule("[bold cyan]Cycle Run — Result")
        click.echo(f"  Iteration ID : {iteration_id}")
        click.echo(f"  Phase        : {phase_num}")
        click.echo(f"  Title        : {title}")
        click.echo(f"  Plan Status  : {plan.status.value}")
        if context:
            click.echo("  Context:")
            for k, v in context.items():
                click.echo(f"    {k} = {v}")
        print_success("Cycle iteration created successfully.")


# ---------------------------------------------------------------------------
# Gate-review handler (--phase optional, --verbose)
# ---------------------------------------------------------------------------


def _handle_gate_review(args: argparse.Namespace) -> None:
    """Run or show GateReview for a given phase."""
    phase_num: int | None = getattr(args, "phase", None)
    verbose: bool = getattr(args, "verbose", False)
    output_json: bool = getattr(args, "json", False)
    base_dir = Path(getattr(args, "base_dir", str(PROJECT_ROOT)))
    min_tests: int = getattr(args, "min_tests", 0)

    # ---------------------------------------------------------------------------
    # Prefer GateReviewer (Phase 10C) for automated checks
    # ---------------------------------------------------------------------------
    effective_phase = phase_num if phase_num is not None else 10

    try:
        from bin.devtools.gate_review import GateReviewer

        reviewer = GateReviewer(phase=effective_phase, base_dir=base_dir)
        results = reviewer.run_all()
        overall_passed = all(r.passed for r in results)

        gate_data: dict[str, object] = {
            "phase": effective_phase,
            "passed": overall_passed,
            "status": "PASS" if overall_passed else "FAIL",
            "checks": [{"name": r.name, "passed": r.passed, "message": r.message} for r in results],
        }

        if output_json:
            click.echo(json.dumps(gate_data, indent=2))
            return

        console.rule(f"[bold]Gate Review — Phase {effective_phase}")
        for r in results:
            icon = "✅" if r.passed else "❌"
            click.echo(f"  {icon}  [{r.name}]  {r.message}")
            if verbose and r.details:
                for line in r.details.splitlines()[:3]:
                    click.echo(f"       {line}")
        click.echo()

        if overall_passed:
            print_success(f"Phase {effective_phase} gate review PASSED")
        else:
            print_error(f"Phase {effective_phase} gate review FAILED")
        return

    except ImportError:
        pass  # fall through to legacy CycleRunner path

    # ---------------------------------------------------------------------------
    # Legacy fallback: CycleRunner-based gate review
    # ---------------------------------------------------------------------------
    min_delta: int = getattr(args, "min_delta", 0)

    try:
        from organs.D_Governance.organs.cycle_runner import CycleRunner
        from organs.D_Governance.organs.phase_manager import (
            GateCriteria,
            PhasePlan,
        )
    except ImportError as exc:
        print_error(f"GateReview unavailable: {exc}")
        sys.exit(1)

    runner = CycleRunner(base_dir=base_dir)

    plan = PhasePlan(
        phase_number=effective_phase,
        title=f"Phase {effective_phase}",
        milestones=[],
        purpose="CLI gate review",
        gate_criteria=GateCriteria(
            min_tests_passed=min_tests,
            min_test_delta=min_delta,
        ),
    )

    result = runner.run_gate_review(plan)
    status_label = "✅ PASS" if result.passed else "❌ FAIL"

    legacy_gate_data: dict[str, object] = {
        "phase": effective_phase,
        "passed": result.passed,
        "status": "PASS" if result.passed else "FAIL",
        "tests_passed": result.tests_passed,
        "tests_failed": result.tests_failed,
        "ruff_errors": result.ruff_errors,
        "test_delta": result.test_delta,
        "details": result.details if verbose else [],
        "criteria": {
            "min_tests_passed": min_tests,
            "min_test_delta": min_delta,
        },
    }

    if output_json:
        click.echo(json.dumps(legacy_gate_data, indent=2))
        return

    console.rule(f"[bold]Gate Review — Phase {effective_phase}")
    click.echo(f"  Status       : {status_label}")
    click.echo(f"  Tests Passed : {result.tests_passed}")
    click.echo(f"  Tests Failed : {result.tests_failed}")
    click.echo(f"  Ruff Errors  : {result.ruff_errors}")
    click.echo(f"  Test Delta   : +{result.test_delta}")
    click.echo()

    if verbose:
        click.echo("  Gate Criteria:")
        click.echo(f"    min_tests_passed = {min_tests}")
        click.echo(f"    min_test_delta   = {min_delta}")
        click.echo()
        if result.details:
            click.echo("  Details:")
            for detail in result.details:
                click.echo(f"    • {detail}")
        click.echo()

    if result.passed:
        print_success(f"Phase {effective_phase} gate review PASSED")
    else:
        print_error(f"Phase {effective_phase} gate review FAILED")


# ---------------------------------------------------------------------------
# Legacy cycle handler (backward compat with Phase 10A)
# ---------------------------------------------------------------------------


def _handle_cycle(args: argparse.Namespace) -> None:
    """Legacy cycle subcommand — creates a phase plan (backward compat)."""
    from organs.D_Governance.organs.cycle_runner import CycleRunner
    from organs.D_Governance.organs.phase_manager import GateCriteria

    base_dir = getattr(args, "base_dir", str(PROJECT_ROOT))
    runner = CycleRunner(base_dir=base_dir)
    plan = runner.create_plan(
        phase=args.phase,
        title=args.title,
        milestones=args.milestones,
        purpose=args.purpose,
        gate_criteria=GateCriteria(),
    )
    click.echo(f"✅ Created phase plan: Phase {plan.phase_number} — {plan.title}")
    click.echo(f"   Milestones: {', '.join(plan.milestones) or '(none)'}")
    click.echo(f"   Status: {plan.status.value}")


# ---------------------------------------------------------------------------
# Status handler
# ---------------------------------------------------------------------------


def _handle_status(args: argparse.Namespace) -> None:
    """Show current conductor/cycle status."""
    output_json: bool = getattr(args, "json", False)

    current_phase = "unknown"
    phases_total = 0

    try:
        from organs.D_Governance.organs.phase_manager import PhaseManager

        mgr = PhaseManager(project_name="SharedBrain")
        mgr.build_from_history()
        active = mgr.get_active_phase()
        if active is None:
            active = mgr.get_next_phase()
        if active is not None:
            current_phase = f"{active.phase_id} ({active.name})"
        else:
            current_phase = "no active phase"
        roadmap = mgr.get_roadmap()
        phases_total = len(roadmap) if isinstance(roadmap, list) else 0
    except _CONDUCTOR_STATUS_OPERATIONAL_ERRORS as exc:
        if not _is_supported_conductor_status_error(exc):
            raise
        current_phase = "unavailable (PhaseManager not loaded)"

    status_data: dict[str, object] = {
        "conductor": "active",
        "current_phase": current_phase,
        "phases_total": phases_total,
    }

    if output_json:
        click.echo(json.dumps(status_data, indent=2))
    else:
        console.rule("[bold cyan]Conductor Status")
        for k, v in status_data.items():
            click.echo(f"  {k:<16} {v}")


# ---------------------------------------------------------------------------
# Main dispatcher
# ---------------------------------------------------------------------------


def handle_conductor(args: argparse.Namespace) -> None:
    """Dispatch conductor subcommands."""
    cmd = getattr(args, "conductor_cmd", None)

    if cmd == "phase-plan":
        _handle_phase_plan(args)
    elif cmd == "cycle-run":
        _handle_cycle_run(args)
    elif cmd == "gate-review":
        _handle_gate_review(args)
    elif cmd == "cycle":
        _handle_cycle(args)
    elif cmd == "status":
        _handle_status(args)
    else:
        click.echo("Usage: bos conductor {phase-plan,cycle-run,gate-review,status} [options]")
        click.echo("Run 'bos conductor --help' for more information.")


# ---------------------------------------------------------------------------
# Parser registration
# ---------------------------------------------------------------------------


def register_conductor_parser(
    subparsers: argparse._SubParsersAction[argparse.ArgumentParser],
) -> None:
    """Register 'bos conductor' and its subcommands."""
    parser = subparsers.add_parser(
        "conductor",
        help="B-OS orchestration: phase plans, cycle runs, and gate reviews",
        description="Manage B-OS execution cycles and phase gate reviews.",
    )
    sub = parser.add_subparsers(dest="conductor_cmd", help="conductor subcommand")

    # ── phase-plan ──────────────────────────────────────────────────────────
    phase_plan_p = sub.add_parser(
        "phase-plan",
        help="Show current phase or create a new phase plan",
    )
    phase_plan_p.add_argument(
        "--phase",
        type=int,
        default=None,
        help="Phase number (omit to show current phase)",
    )
    phase_plan_p.add_argument(
        "--title",
        default=None,
        help="Phase title (required when creating a new phase)",
    )
    phase_plan_p.add_argument(
        "--json",
        action="store_true",
        default=False,
        help="Output as JSON",
    )

    # ── cycle-run ────────────────────────────────────────────────────────────
    cycle_run_p = sub.add_parser(
        "cycle-run",
        help="Trigger a cycle iteration (or show dry-run plan)",
    )
    cycle_run_p.add_argument(
        "--dry-run",
        action="store_true",
        default=False,
        dest="dry_run",
        help="Show what would happen without executing",
    )
    cycle_run_p.add_argument(
        "--context",
        nargs="*",
        default=[],
        metavar="KEY=VALUE",
        help="Context key=value pairs (e.g. phase=10 title=MyPhase)",
    )
    cycle_run_p.add_argument(
        "--json",
        action="store_true",
        default=False,
        help="Output as JSON",
    )

    # ── gate-review ──────────────────────────────────────────────────────────
    gate_p = sub.add_parser(
        "gate-review",
        help="Run automated gate review for a phase",
    )
    gate_p.add_argument(
        "--phase",
        type=int,
        default=None,
        help="Phase number (default: current/10)",
    )
    gate_p.add_argument(
        "--verbose",
        action="store_true",
        default=False,
        help="Show detailed gate criteria",
    )
    gate_p.add_argument(
        "--base-dir",
        default=str(PROJECT_ROOT),
        help="Project base directory",
    )
    gate_p.add_argument(
        "--min-tests",
        type=int,
        default=0,
        help="Minimum tests required",
    )
    gate_p.add_argument(
        "--min-delta",
        type=int,
        default=0,
        help="Minimum new tests required",
    )
    gate_p.add_argument(
        "--json",
        action="store_true",
        default=False,
        help="Output as JSON",
    )

    # ── cycle (legacy, backward compat) ─────────────────────────────────────
    cycle_p = sub.add_parser(
        "cycle",
        help="[Legacy] Create a phase plan (use phase-plan instead)",
    )
    cycle_p.add_argument("--phase", type=int, required=True, help="Phase number")
    cycle_p.add_argument("--title", required=True, help="Phase title")
    cycle_p.add_argument("--milestones", nargs="+", default=[], help="Milestone IDs")
    cycle_p.add_argument("--purpose", default="", help="Phase purpose")
    cycle_p.add_argument("--base-dir", default=str(PROJECT_ROOT), help="Project base directory")

    # ── status ──────────────────────────────────────────────────────────────
    status_p = sub.add_parser(
        "status",
        help="Show current conductor/cycle status",
    )
    status_p.add_argument(
        "--json",
        action="store_true",
        default=False,
        help="Output as JSON",
    )

    parser.set_defaults(func=handle_conductor)
