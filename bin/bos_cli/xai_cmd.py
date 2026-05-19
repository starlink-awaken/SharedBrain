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
# Xai Cmd ≡ Module
# 内涵 ≝ {Xai, Cmd}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, XaiCmd)}
# 功能 ⊢ {Xai_Cmd, Init_Xai, Validate_Cmd}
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
XAI (Explainable AI) CLI Module for B-OS

Provides commands for explaining AI decisions:
- explain: Explain a specific decision
- history: Show decision history
- audit: Export audit reports
- stats: Show XAI statistics

Type: Tool
Version: 1.0.0
Author: @Sage
Phase: 4
"""

import argparse
import asyncio
import json
from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from typing import Protocol

from rich import box
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

console = Console()


class _FactorLike(Protocol):
    name: str
    value: object
    importance: float
    direction: str
    contribution: float


class _ExplanationLike(Protocol):
    decision_id: str
    summary: str
    intent: str
    confidence: float
    reasoning: str
    factors: Sequence[_FactorLike]
    recommendations: Sequence[str]
    alternatives: Sequence[str]
    audit_info: Mapping[str, object]
    timestamp: float

    def to_dict(self) -> dict[str, object]: ...


class _XAIFrameworkLike(Protocol):
    async def initialize(self) -> None: ...
    def get_explanation(self, decision_id: str) -> _ExplanationLike | None: ...
    def get_decision_history(
        self, decision_type: str | None, limit: int
    ) -> Sequence[_ExplanationLike]: ...
    def export_audit_report(self, *, start_time: float | None) -> Mapping[str, object]: ...
    def get_stats(self) -> Mapping[str, object]: ...


def register_xai_parser(subparsers: argparse._SubParsersAction) -> None:
    """Register the 'explain' and 'xai' subcommand parsers"""

    # Main xai command
    xai_parser = subparsers.add_parser(
        "xai",
        help="Explainable AI - understand AI decisions",
        description=(
            "XAI (Explainable AI) provides transparency into B-OS AI decisions.\n\n"
            "Understand why decisions were made, what factors influenced them, "
            "and explore alternative actions."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  bos xai explain DEC-1234567890-abc123    # Explain specific decision\n"
            "  bos xai history --type anomaly           # Show anomaly decision history\n"
            "  bos xai audit --last 24h                 # Export last 24h audit report\n"
            "  bos xai stats                            # Show XAI statistics"
        ),
    )

    xai_subparsers = xai_parser.add_subparsers(dest="xai_cmd", required=True)

    # explain subcommand
    explain_parser = xai_subparsers.add_parser(
        "explain",
        help="Explain a specific AI decision",
        description="Get detailed explanation for a decision by its ID.",
    )
    explain_parser.add_argument(
        "decision_id",
        help="Decision ID to explain",
    )
    explain_parser.add_argument(
        "--level",
        choices=["brief", "standard", "detailed", "technical"],
        default="standard",
        help="Explanation detail level",
    )
    explain_parser.add_argument(
        "--json",
        action="store_true",
        help="Output in JSON format",
    )

    # history subcommand
    history_parser = xai_subparsers.add_parser(
        "history",
        help="Show decision history",
        description="Browse past AI decisions and their explanations.",
    )
    history_parser.add_argument(
        "--type",
        choices=["anomaly", "cleanup", "governance", "optimization"],
        help="Filter by decision type",
    )
    history_parser.add_argument(
        "--limit",
        type=int,
        default=20,
        help="Maximum number of decisions to show",
    )
    history_parser.add_argument(
        "--json",
        action="store_true",
        help="Output in JSON format",
    )

    # audit subcommand
    audit_parser = xai_subparsers.add_parser(
        "audit",
        help="Export audit report",
        description="Generate audit report of AI decisions.",
    )
    audit_parser.add_argument(
        "--last",
        help="Time range (e.g., 24h, 7d, 30d)",
    )
    audit_parser.add_argument(
        "--output",
        help="Output file path",
    )
    audit_parser.add_argument(
        "--json",
        action="store_true",
        help="Output in JSON format",
    )

    # stats subcommand
    stats_parser = xai_subparsers.add_parser(
        "stats",
        help="Show XAI statistics",
        description="Display XAI framework statistics.",
    )
    stats_parser.add_argument(
        "--json",
        action="store_true",
        help="Output in JSON format",
    )


async def handle_xai(args: argparse.Namespace) -> int:
    """Handle xai subcommands"""

    try:
        from organs.D_Governance.organs.xai_framework import XAIFramework
    except ImportError as e:
        console.print(f"[red]Error: Could not load XAI framework: {e}[/red]")
        return 1

    xai = XAIFramework()
    await xai.initialize()

    if args.xai_cmd == "explain":
        return await _handle_explain(xai, args)
    elif args.xai_cmd == "history":
        return await _handle_history(xai, args)
    elif args.xai_cmd == "audit":
        return await _handle_audit(xai, args)
    elif args.xai_cmd == "stats":
        return await _handle_stats(xai, args)

    return 0


async def _handle_explain(xai: _XAIFrameworkLike, args: argparse.Namespace) -> int:
    """Handle explain command"""

    explanation = xai.get_explanation(args.decision_id)

    if not explanation:
        console.print(f"[red]Decision {args.decision_id} not found[/red]")
        return 1

    if args.json:
        print(json.dumps(explanation.to_dict(), indent=2))
        return 0

    # Display explanation with rich formatting
    console.print(
        Panel.fit(
            f"[bold blue]{explanation.summary}[/bold blue]\n\n"
            f"[dim]Intent:[/dim] {explanation.intent}\n"
            f"[dim]Confidence:[/dim] [bold]{'✓' if explanation.confidence > 0.7 else '⚠'}[/bold] "
            f"{explanation.confidence:.1%}",
            title=f"🤖 Decision Explanation: {explanation.decision_id[:20]}...",
            border_style="blue",
        )
    )

    # Key factors table
    if explanation.factors:
        table = Table(title="Key Factors", box=box.ROUNDED)
        table.add_column("Factor", style="cyan")
        table.add_column("Value", style="white")
        table.add_column("Importance", justify="right")
        table.add_column("Effect", style="green")

        for factor in explanation.factors[:10]:
            importance_bar = "█" * int(factor.importance * 10) + "░" * (
                10 - int(factor.importance * 10)
            )
            effect = (
                "📈"
                if factor.direction == "positive"
                else "📉"
                if factor.direction == "negative"
                else "➡️"
            )

            table.add_row(
                factor.name,
                str(factor.value)[:20],
                f"{importance_bar} {factor.importance:.0%}",
                f"{effect} {factor.contribution:+.2f}",
            )

        console.print(table)

    # Reasoning
    if args.level in ("detailed", "technical"):
        console.print(Panel(explanation.reasoning, title="Detailed Reasoning", border_style="dim"))

    # Recommendations
    if explanation.recommendations:
        console.print("\n[bold green]Recommendations:[/bold green]")
        for i, rec in enumerate(explanation.recommendations[:5], 1):
            console.print(f"  {i}. {rec}")

    # Alternatives
    if explanation.alternatives and args.level != "brief":
        console.print("\n[bold yellow]Alternative Actions:[/bold yellow]")
        for alt in explanation.alternatives[:3]:
            console.print(f"  • {alt}")

    # Audit info
    if args.level == "technical":
        console.print("\n[dim]Audit Information:[/dim]")
        for key, value in explanation.audit_info.items():
            console.print(f"  {key}: {value}")

    return 0


async def _handle_history(xai: _XAIFrameworkLike, args: argparse.Namespace) -> int:
    """Handle history command"""

    decision_type = args.type if args.type else None
    history = xai.get_decision_history(decision_type, args.limit)

    if not history:
        console.print("[yellow]No decisions found[/yellow]")
        return 0

    if args.json:
        print(json.dumps([e.to_dict() for e in history], indent=2))
        return 0

    table = Table(title=f"Decision History ({len(history)} total)", box=box.ROUNDED)
    table.add_column("Time", style="dim", width=20)
    table.add_column("ID", style="cyan", width=25)
    table.add_column("Type", style="blue")
    table.add_column("Confidence", justify="right", width=12)
    table.add_column("Summary")

    for explanation in history:
        time_str = datetime.fromtimestamp(explanation.timestamp).strftime("%Y-%m-%d %H:%M")
        conf_color = (
            "green"
            if explanation.confidence > 0.7
            else "yellow"
            if explanation.confidence > 0.4
            else "red"
        )

        table.add_row(
            time_str,
            explanation.decision_id[:22] + "...",
            explanation.intent[:20],
            f"[{conf_color}]{explanation.confidence:.0%}[/{conf_color}]",
            explanation.summary[:50],
        )

    console.print(table)
    console.print("\n[dim]Use 'bos xai explain <ID>' to see full details[/dim]")

    return 0


async def _handle_audit(xai: _XAIFrameworkLike, args: argparse.Namespace) -> int:
    """Handle audit command"""

    # Parse time range
    start_time = None
    if args.last:
        if args.last.endswith("h"):
            hours = int(args.last[:-1])
            start_time = (datetime.now() - timedelta(hours=hours)).timestamp()
        elif args.last.endswith("d"):
            days = int(args.last[:-1])
            start_time = (datetime.now() - timedelta(days=days)).timestamp()

    report = xai.export_audit_report(start_time=start_time)

    if args.json:
        output = json.dumps(report, indent=2, default=str)
        if args.output:
            with open(args.output, "w") as f:
                f.write(output)
            console.print(f"[green]Audit report saved to {args.output}[/green]")
        else:
            print(output)
    else:
        console.print(
            Panel.fit(
                f"[bold]XAI Audit Report[/bold]\n\n"
                f"Report Generated: {datetime.fromtimestamp(report['report_generated'])}\n"
                f"Total Decisions: {report['total_decisions']}\n"
                f"Average Confidence: {report['avg_confidence']:.1%}",
                border_style="green",
            )
        )

        if args.output:
            with open(args.output, "w") as f:
                json.dump(report, f, indent=2, default=str)
            console.print(f"[green]Full report saved to {args.output}[/green]")

    return 0


async def _handle_stats(xai: _XAIFrameworkLike, args: argparse.Namespace) -> int:
    """Handle stats command"""

    stats = xai.get_stats()

    if args.json:
        print(json.dumps(stats, indent=2, default=str))
        return 0

    table = Table(title="XAI Framework Statistics", box=box.ROUNDED)
    table.add_column("Metric", style="cyan")
    table.add_column("Value", style="green", justify="right")

    table.add_row("Explanations Generated", str(stats["explanations_generated"]))
    table.add_row("Cached Explanations", str(stats["cached_explanations"]))
    table.add_row("Avg Factors per Decision", f"{stats['avg_factors_per_decision']:.1f}")
    table.add_row("Framework Initialized", "✓" if stats["initialized"] else "✗")

    console.print(table)

    return 0


def handle_xai_sync(args: argparse.Namespace) -> int:
    """Synchronous wrapper for handle_xai"""
    return asyncio.run(handle_xai(args))
