from __future__ import annotations

"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: "@Builder"
Layer: L0
Summary: "bos logos — CLI surface for Logos system (fault tolerance) management."
Tags:
  - cli
  - logos
  - fault-tolerance
  - documentation
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Logos ≡ Module
# 内涵 ≝ {Logos}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, Logos)}
# 功能 ⊢ {Init_Logos, Execute_Logos, Validate_Logos}
# =============================================================================



# =============================================================================
# B-OS Logos CLI Surface
#
# Exposes Logos system management via CLI:
# - Fault tolerance policy (status/evaluate/configure/stats)
#
# All operations require daemon authentication and use bos_call().
# =============================================================================
import argparse
import sys
from collections.abc import Mapping
from typing import Any

from .api_client import DaemonConnectionError, bos_call

# ---------------------------------------------------------------------------
# Optional rich console (graceful fallback)
# ---------------------------------------------------------------------------
console: object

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
        print(f"[ERROR] {msg}", file=sys.stderr)

    def print_info(msg: str) -> None:
        print(f"[INFO] {msg}")

    def print_success(msg: str) -> None:
        print(f"[SUCCESS] {msg}")


# ---------------------------------------------------------------------------
# Command handlers - Fault Tolerance
# ---------------------------------------------------------------------------


def handle_logos_fault_status(args: argparse.Namespace) -> None:
    """Get fault tolerance policy status.

    获取故障容错策略的当前状态。
    """
    try:
        result: Mapping[str, Any] = bos_call("bos://logos/fault_tolerance/status", {})

        if result.get("status") == "success":
            data = result.get("data", {})
            if not isinstance(data, Mapping):
                data = {}

            if _RICH:
                console.rule("[bold cyan]Fault Tolerance Policy Status")
            else:
                print("\n=== Fault Tolerance Policy Status ===")

            if _RICH:
                from rich.table import Table

                table = Table(show_header=False)
                table.add_column("Property", style="cyan")
                table.add_column("Value")

                for key, value in data.items():
                    table.add_row(str(key), str(value))
                console.print(table)
            else:
                for key, value in data.items():
                    print(f"  {key}: {value}")
        else:
            print_error(
                f"Failed to get fault tolerance status: {result.get('message', 'Unknown error')}"
            )
            sys.exit(1)
    except DaemonConnectionError:
        print_error("Daemon unreachable")
        print_info("Try: bos daemon start")
        sys.exit(1)


def handle_logos_fault_evaluate(args: argparse.Namespace) -> None:
    """Evaluate fault tolerance policy.

    评估当前的故障容错策略配置。
    """
    try:
        result: Mapping[str, Any] = bos_call("bos://logos/fault_tolerance/evaluate", {})

        if result.get("status") == "success":
            print_success("Fault tolerance evaluation completed")

            data = result.get("data", {})
            if not isinstance(data, Mapping):
                data = {}
            if _RICH:
                console.rule("[bold cyan]Evaluation Results")
                for key, value in data.items():
                    console.print(f"  {key}: {value}")
            else:
                print("\nEvaluation Results:")
                for key, value in data.items():
                    print(f"  {key}: {value}")
        else:
            print_error(
                f"Failed to evaluate fault tolerance: {result.get('message', 'Unknown error')}"
            )
            sys.exit(1)
    except DaemonConnectionError:
        print_error("Daemon unreachable")
        print_info("Try: bos daemon start")
        sys.exit(1)


def handle_logos_fault_configure(args: argparse.Namespace) -> None:
    """Configure fault tolerance policy.

    配置故障容错策略参数。
    """
    try:
        # Build configuration from args
        config: dict[str, int | str] = {}
        if hasattr(args, "max_failures") and args.max_failures is not None:
            config["max_failures"] = args.max_failures
        if hasattr(args, "timeout") and args.timeout is not None:
            config["timeout"] = args.timeout
        if hasattr(args, "retry_policy") and args.retry_policy:
            config["retry_policy"] = args.retry_policy

        result: Mapping[str, Any] = bos_call("bos://logos/fault_tolerance/configure", config)

        if result.get("status") == "success":
            print_success("Fault tolerance policy configured successfully")

            data = result.get("data", {})
            if not isinstance(data, Mapping):
                data = {}
            if data.get("config"):
                print_info("New configuration applied")
        else:
            print_error(
                f"Failed to configure fault tolerance: {result.get('message', 'Unknown error')}"
            )
            sys.exit(1)
    except DaemonConnectionError:
        print_error("Daemon unreachable")
        print_info("Try: bos daemon start")
        sys.exit(1)


def handle_logos_fault_stats(args: argparse.Namespace) -> None:
    """Get fault tolerance statistics.

    获取故障容错策略的统计数据。
    """
    try:
        result: Mapping[str, Any] = bos_call("bos://logos/fault_tolerance/stats", {})

        if result.get("status") == "success":
            data = result.get("data", {})
            if not isinstance(data, Mapping):
                data = {}

            if _RICH:
                console.rule("[bold cyan]Fault Tolerance Statistics")
            else:
                print("\n=== Fault Tolerance Statistics ===")

            if _RICH:
                from rich.table import Table

                table = Table(show_header=False)
                table.add_column("Metric", style="cyan")
                table.add_column("Value")

                for key, value in data.items():
                    table.add_row(str(key), str(value))
                console.print(table)
            else:
                for key, value in data.items():
                    print(f"  {key}: {value}")
        else:
            print_error(
                f"Failed to get fault tolerance stats: {result.get('message', 'Unknown error')}"
            )
            sys.exit(1)
    except DaemonConnectionError:
        print_error("Daemon unreachable")
        print_info("Try: bos daemon start")
        sys.exit(1)


# ---------------------------------------------------------------------------
# Parser registration
# ---------------------------------------------------------------------------


def register_logos_parser(
    subparsers: argparse._SubParsersAction[argparse.ArgumentParser],
) -> None:
    """Register 'bos logos' subcommand with its sub-subcommands."""
    logos_parser = subparsers.add_parser(
        "logos",
        help="Logos system management (fault tolerance, documentation)",
        description=(
            "Manage the B-OS Logos system.\n\n"
            "The Logos system provides:\n"
            "  fault    - Fault tolerance policy management\n\n"
            "All operations require the daemon to be running."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    logos_subparsers = logos_parser.add_subparsers(
        dest="logos_cmd",
        required=True,
    )

    # ------------------------------------------------------------------
    # fault subcommand
    # ------------------------------------------------------------------
    fault_parser = logos_subparsers.add_parser(
        "fault",
        help="Fault tolerance policy management",
    )
    fault_subparsers = fault_parser.add_subparsers(
        dest="fault_cmd",
        required=True,
    )

    # fault status
    status_parser = fault_subparsers.add_parser(
        "status",
        help="Get fault tolerance policy status",
    )
    status_parser.add_argument(
        "--json",
        action="store_true",
        help="Output as JSON",
    )
    status_parser.set_defaults(func=handle_logos_fault_status)

    # fault evaluate
    evaluate_parser = fault_subparsers.add_parser(
        "evaluate",
        help="Evaluate fault tolerance policy",
    )
    evaluate_parser.add_argument(
        "--json",
        action="store_true",
        help="Output as JSON",
    )
    evaluate_parser.set_defaults(func=handle_logos_fault_evaluate)

    # fault configure
    configure_parser = fault_subparsers.add_parser(
        "configure",
        help="Configure fault tolerance policy",
    )
    configure_parser.add_argument(
        "--max-failures",
        type=int,
        help="Maximum failures before policy activation",
    )
    configure_parser.add_argument(
        "--timeout",
        type=int,
        help="Timeout in seconds",
    )
    configure_parser.add_argument(
        "--retry-policy",
        choices=["linear", "exponential", "immediate"],
        help="Retry policy to use",
    )
    configure_parser.set_defaults(func=handle_logos_fault_configure)

    # fault stats
    stats_parser = fault_subparsers.add_parser(
        "stats",
        help="Get fault tolerance statistics",
    )
    stats_parser.add_argument(
        "--json",
        action="store_true",
        help="Output as JSON",
    )
    stats_parser.set_defaults(func=handle_logos_fault_stats)
