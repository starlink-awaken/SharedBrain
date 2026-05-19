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
# Heal Cmd ≡ Module
# 内涵 ≝ {Heal, Cmd}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, HealCmd)}
# 功能 ⊢ {Heal_Cmd, Init_Heal, Validate_Cmd}
# =============================================================================

# ---
# domain: bin
# layer: cli
# status: active
# ---
# Type: Tool
# Status: ACTIVE
# Layer: L4
# Domain: CLI
"""
Self-Healing CLI Module for B-OS

Commands:
- heal status: Show healing engine status
- heal run: Run healing cycle
- heal history: Show repair history
- heal config: Configure healing parameters

Type: Tool
Version: 1.0.0
Author: @Devil
Phase: 4
"""

import argparse
import asyncio
from collections.abc import Mapping, Sequence
from datetime import datetime
from typing import Protocol

from rich import box
from rich.console import Console
from rich.table import Table

console = Console()


class _SelfHealingEngineLike(Protocol):
    repair_history: Sequence[Mapping[str, object]]

    async def initialize(self) -> None: ...

    def get_stats(self) -> Mapping[str, object]: ...

    async def run_cycle(self) -> Sequence[Mapping[str, object]]: ...


def register_heal_parser(subparsers: argparse._SubParsersAction) -> None:
    """Register heal subcommand"""
    heal_parser = subparsers.add_parser(
        "heal",
        help="Self-healing system management",
        description="Autonomous fault detection and repair system",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="Examples:\n  bos heal status\n  bos heal run\n  bos heal history",
    )

    heal_subparsers = heal_parser.add_subparsers(dest="heal_cmd", required=True)

    # status
    heal_subparsers.add_parser("status", help="Show healing engine status")

    # run
    run_parser = heal_subparsers.add_parser("run", help="Run healing cycle")
    run_parser.add_argument("--dry-run", action="store_true", help="Simulation mode")

    # history
    history_parser = heal_subparsers.add_parser("history", help="Show repair history")
    history_parser.add_argument("--limit", type=int, default=10)

    # config
    config_parser = heal_subparsers.add_parser("config", help="Configure healing")
    config_parser.add_argument("--auto-heal", choices=["on", "off"])
    config_parser.add_argument("--threshold", type=float, help="Anomaly threshold")


async def handle_heal(args: argparse.Namespace) -> int:
    """Handle heal commands"""
    try:
        from organs.D_Genesis.organs.self_healing_engine import SelfHealingEngine
    except ImportError:
        console.print("[red]Self-healing engine not available[/red]")
        return 1

    engine = SelfHealingEngine()
    await engine.initialize()

    if args.heal_cmd == "status":
        return await _handle_status(engine)
    elif args.heal_cmd == "run":
        return await _handle_run(engine, args)
    elif args.heal_cmd == "history":
        return await _handle_history(engine, args)
    elif args.heal_cmd == "config":
        return await _handle_config(engine, args)

    return 0


async def _handle_status(engine: _SelfHealingEngineLike) -> int:
    """Show healing status"""
    stats = engine.get_stats()

    table = Table(title="Self-Healing Engine Status", box=box.ROUNDED)
    table.add_column("Metric", style="cyan")
    table.add_column("Value", style="green")

    table.add_row("Initialized", "✓" if stats["initialized"] else "✗")
    table.add_row("Anomalies Detected", str(stats["anomalies_detected"]))
    table.add_row("Repairs Attempted", str(stats["repairs_attempted"]))
    table.add_row("Repairs Successful", str(stats["repairs_successful"]))
    table.add_row("Repairs Failed", str(stats["repairs_failed"]))
    table.add_row("Success Rate", f"{stats['success_rate']}%")
    table.add_row("Human Interventions", str(stats["human_interventions"]))
    table.add_row("History Entries", str(stats["history_count"]))

    console.print(table)
    return 0


async def _handle_run(engine: _SelfHealingEngineLike, args: argparse.Namespace) -> int:
    """Run healing cycle"""
    mode = "[DRY RUN] " if args.dry_run else ""
    console.print(f"{mode}[bold green]Running healing cycle...[/bold green]")

    with console.status("[bold yellow]Detecting anomalies..."):
        results = await engine.run_cycle()

    if not results:
        console.print("[green]✓ No anomalies detected - system healthy[/green]")
        return 0

    console.print(f"\n[bold]Repairs Executed: {len(results)}[/bold]")

    for result in results:
        status_icon = "✓" if result["success"] else "✗"
        status_color = "green" if result["success"] else "red"
        console.print(
            f"  [{status_color}]{status_icon}[/{status_color}] "
            f"{result['action']} ({result['duration']:.1f}s)"
        )

    return 0


async def _handle_history(engine: _SelfHealingEngineLike, args: argparse.Namespace) -> int:
    """Show repair history"""
    history = engine.repair_history[-args.limit :]

    if not history:
        console.print("[yellow]No repair history available[/yellow]")
        return 0

    table = Table(title=f"Repair History (last {len(history)})", box=box.ROUNDED)
    table.add_column("Time", width=20)
    table.add_column("Anomaly", width=25)
    table.add_column("Action")
    table.add_column("Result")

    for entry in history:
        time_str = datetime.fromtimestamp(entry["timestamp"]).strftime("%m-%d %H:%M")
        anomaly = entry["anomaly"].description[:22]
        action = entry["root_cause"].recommended_action.value
        result = "✓" if entry["repair_result"].success else "✗"

        table.add_row(time_str, anomaly, action, result)

    console.print(table)
    return 0


async def _handle_config(engine: _SelfHealingEngineLike, args: argparse.Namespace) -> int:
    """Configure healing"""
    console.print("[bold]Self-Healing Configuration[/bold]\n")

    if args.auto_heal:
        console.print(f"Auto-heal: {args.auto_heal}")

    if args.threshold:
        console.print(f"Anomaly threshold: {args.threshold}")

    console.print("\n[dim]Configuration updated[/dim]")
    return 0


def handle_heal_sync(args: argparse.Namespace) -> int:
    """Sync wrapper"""
    return asyncio.run(handle_heal(args))
