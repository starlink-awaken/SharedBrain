"""bos conductor — CLI subcommand for cycle and gate-review operations."""
from __future__ import annotations

import argparse
from pathlib import Path


def register_conductor_parser(subparsers: argparse._SubParsersAction) -> None:  # type: ignore[type-arg]
    parser = subparsers.add_parser(
        "conductor",
        help="B-OS orchestration: cycle management and gate reviews",
        description="Manage B-OS execution cycles and phase gate reviews.",
    )
    sub = parser.add_subparsers(dest="conductor_cmd", help="conductor subcommand")

    # bos conductor cycle
    cycle_p = sub.add_parser("cycle", help="Create and manage execution cycles")
    cycle_p.add_argument("--phase", type=int, required=True, help="Phase number")
    cycle_p.add_argument("--title", required=True, help="Phase title")
    cycle_p.add_argument("--milestones", nargs="+", default=[], help="Milestone IDs")
    cycle_p.add_argument("--purpose", default="", help="Phase purpose")

    # bos conductor gate-review
    gate_p = sub.add_parser("gate-review", help="Run automated gate review")
    gate_p.add_argument("--phase", type=int, required=True, help="Phase number")
    gate_p.add_argument("--base-dir", default=".", help="Project base directory")
    gate_p.add_argument(
        "--min-tests", type=int, default=0, help="Minimum tests required"
    )
    gate_p.add_argument(
        "--min-delta", type=int, default=0, help="Minimum new tests required"
    )

    parser.set_defaults(func=handle_conductor)


def handle_conductor(args: argparse.Namespace) -> None:
    """Dispatch conductor subcommands."""
    cmd = getattr(args, "conductor_cmd", None)

    if cmd == "cycle":
        _handle_cycle(args)
    elif cmd == "gate-review":
        _handle_gate_review(args)
    else:
        print("Usage: bos conductor {cycle,gate-review} [options]")
        print("Run 'bos conductor --help' for more information.")


def _handle_cycle(args: argparse.Namespace) -> None:
    from organs.D_Governance.organs.cycle_runner import CycleRunner
    from organs.D_Governance.organs.phase_manager import GateCriteria

    runner = CycleRunner(base_dir=args.base_dir if hasattr(args, "base_dir") else ".")
    plan = runner.create_plan(
        phase=args.phase,
        title=args.title,
        milestones=args.milestones,
        purpose=args.purpose,
        gate_criteria=GateCriteria(),
    )
    print(f"✅ Created phase plan: Phase {plan.phase_number} — {plan.title}")
    print(f"   Milestones: {', '.join(plan.milestones) or '(none)'}")
    print(f"   Status: {plan.status.value}")


def _handle_gate_review(args: argparse.Namespace) -> None:
    from organs.D_Governance.organs.cycle_runner import CycleRunner
    from organs.D_Governance.organs.phase_manager import GateCriteria, PhasePlan

    base_dir = Path(getattr(args, "base_dir", "."))
    runner = CycleRunner(base_dir=base_dir)
    plan = PhasePlan(
        phase_number=args.phase,
        title=f"Phase {args.phase}",
        milestones=[],
        purpose="",
        gate_criteria=GateCriteria(
            min_tests_passed=args.min_tests,
            min_test_delta=args.min_delta,
        ),
    )
    result = runner.run_gate_review(plan)
    print(result.summary())
