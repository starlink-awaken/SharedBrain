from __future__ import annotations

"""
---
Type: Tool
Status: ACTIVE
Version: 1.1.0
Owner: "@Builder"
Layer: L0
Summary: bos help — Contextual help system with grouped commands and quick-start guide.
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Help Cmd ≡ Module
# 内涵 ≝ {Help, Cmd}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, HelpCmd)}
# 功能 ⊢ {Help_Cmd, Init_Help, Validate_Cmd}
# =============================================================================



import argparse

# ── ISC-7/8: Command groups for grouped help display ────────────────────────

COMMAND_GROUPS = {
    "Getting Started": [
        ("init", "Initialize workspace with guided wizard"),
        ("doctor", "Run automated system diagnostics"),
        ("ecosystem", "Compare and inspect manifest-backed ecosystem onboarding paths"),
        ("help", "Discover capability entrypoints and the canonical next surfaces"),
        ("federation guide", "Explain the safe federation default path before promotion"),
        ("federation doctor", "Check federation readiness and the next safe command"),
        ("approval guide", "Explain the preferred approval review and submit journey"),
        ("approval doctor", "Check approval readiness and the next review command"),
        ("knowledge guide", "Route to the right memory or knowledge first hop"),
        ("knowledge doctor", "Check knowledge readiness and the next best first hop"),
        ("health", "Verify CLI dependencies (offline)"),
        ("status", "Display system health dashboard (offline)"),
    ],
    "Swarm & Execution": [
        ("task", "Submit, list, or query tasks"),
        ("swarm radar", "Show active workers and EU usage"),
        ("swarm nodes", "List discovered P2P peer nodes"),
        ("dashboard", "Launch Dashboard v2.0 (6 views: overview, extensions, federation, economy, security, evolution)"),
        ("pulse", "Real-time BOS-URI pulse monitor with metrics"),
        ("monitor", "System monitoring with cluster mode"),
        ("vision", "Submit high-level goal to swarm"),
    ],
    "Interaction": [
        (
            "approval",
            "Preferred approval journey surface; federation approval-* are compatibility aliases",
        ),
        ("ask", "Natural language interface to B-OS"),
        ("possess", "Load a soul/role and activate it"),
        ("unpossess", "Exit current role possession"),
        ("learn", "Interactive tutorial system"),
    ],
    "System Management": [
        ("daemon", "Start / stop / restart the daemon"),
        ("migrate", "Manage SQLite schema migrations"),
        ("doctor", "Full 21-point system self-diagnosis"),
        ("version", "Print B-OS version and phase info"),
    ],
    "Data & Memory": [
        ("memory", "Query the FactGraph knowledge base"),
        ("results", "Browse execution results"),
    ],
    "Domain Commands": [
        ("economy", "EU economy and Nectar market"),
        ("ext", "Manage extensions (market, git, federation)"),
        ("immunity", "Agent security and quarantine"),
        ("genesis", "Archetype, ego, spore management"),
        ("logos", "Fault tolerance and documentation"),
        ("monitoring", "Topology and metrics"),
        ("gateway", "P2P, federation, swarm, healing"),
        ("federation", "P2P node management"),
    ],
    "Advanced": [
        ("call", "Make direct BOS-URI call"),
        ("ext", "Extension framework (modern alternative to plugin)"),
        ("mcp", "Model Context Protocol server"),
        ("plugin", "Manage SynapsePlugin extensions (legacy)"),
        ("workflow", "Execution strategies and thinking paths"),
        ("conductor", "Cycle management and gate reviews"),
        ("genesis", "Genesis system management"),
        ("tenant", "Multi-tenant EU quota management"),
        ("harness", "Maturity radar and test coverage"),
        ("roles", "Agent role registry"),
        ("committee", "Governance committees"),
    ],
}

QUICK_START_COMMANDS = [
    ("bos init --wizard", "Guided step-by-step setup (first time only)"),
    ("bos doctor", "Check the local environment before entering the runtime path"),
    ("bos daemon start", "Start the runtime core control plane"),
    (
        'bos task submit --intent "Summarise the current repository status" --yes',
        "Submit work into the main task journey",
    ),
    ("bos task status <task_id>", "Check the latest task state and see the next follow-up command"),
    ("bos results show <task_id>", "Read the final or failed output once the task finishes"),
    ("bos pulse --follow", "Watch the live runtime event stream while work is executing"),
    ("bos mcp start", "Open the first builder growth path with the MCP bridge"),
    ("bos mcp status", "Confirm the MCP bridge is healthy before attaching clients"),
    ("bos ecosystem list", "Compare plugin, MCP, and federation onboarding paths"),
    ("bos federation guide", "Learn the single-node federation default path before promotion"),
    ("bos federation doctor", "Check federation readiness and the next safe command"),
    ("bos approval guide", "See the preferred approval review/submit journey"),
    ("bos approval doctor", "Check approval readiness and the next review command"),
    ("bos knowledge guide --goal find-facts", "Route to the right memory or knowledge first hop"),
    ("bos knowledge doctor --goal find-facts", "Check knowledge readiness before the first query"),
    ("bos status", "Monitor system health (offline, no daemon needed)"),
    ("bos help", "This guide — full command reference"),
]


def register_help_parser(subparsers: argparse._SubParsersAction) -> None:
    help_parser = subparsers.add_parser(
        "help",
        help="Show detailed help, discover capability entrypoints, and the quick-start guide",
    )
    help_parser.add_argument("topic", nargs="?", help="Command to show detailed help for")
    help_parser.add_argument(
        "--group",
        dest="show_group",
        type=str,
        default=None,
        help="Filter commands by group name (e.g. 'Getting Started')",
    )


def handle_help(
    parser: argparse.ArgumentParser,
    subparsers: argparse._SubParsersAction,
    args: argparse.Namespace,
) -> int:
    """Show grouped help with quick-start guide or detailed help for a specific command."""
    from rich.console import Console
    from rich.table import Table

    from .ui import print_error

    console_help = Console()

    # ── ISC-8: Quick-start guide when no topic specified ────────────────────
    if args.topic is None and getattr(args, "show_group", None) is None:
        # Quick-start banner
        console_help.rule("[bold cyan]B-OS Quick-Start Guide[/]")
        console_help.print()
        console_help.print("[bold]5 commands to get started:[/]")
        console_help.print()

        table = Table(box=None, show_header=False, pad_edge=False)
        table.add_column("Command", style="green", no_wrap=True)
        table.add_column("Description", style="dim")
        for cmd, desc in QUICK_START_COMMANDS:
            table.add_row(f"  {cmd}", desc)
        console_help.print(table)
        console_help.print()

        # ISC-7: Grouped commands
        console_help.rule("[bold cyan]All Commands by Group[/]")
        console_help.print()

        for group_name, commands in COMMAND_GROUPS.items():
            console_help.print(f"[bold yellow]{group_name}:[/]")
            for cmd, desc in commands:
                console_help.print(f"  [green]{cmd:<22}[/] [dim]{desc}[/]")
            console_help.print()

        console_help.print("[dim]Run [cyan]bos <command> --help[dim] for detailed options.[/]")
        console_help.print(
            "[dim]Run [cyan]bos help --group 'Getting Started'[dim] to filter by group.[/]"
        )
        return 0

    # Filter by group
    if getattr(args, "show_group", None) is not None:
        group_name = args.show_group
        if group_name not in COMMAND_GROUPS:
            print_error(f"Unknown group: '{group_name}'")
            available = ", ".join(sorted(COMMAND_GROUPS.keys()))
            console_help.print(f"[dim]Available groups: {available}[/]")
            return 1
        commands = COMMAND_GROUPS[group_name]
        console_help.print(f"[bold yellow]Group: {group_name}[/]")
        console_help.print()
        table = Table(box=None, show_header=False, pad_edge=False)
        table.add_column("Command", style="green", no_wrap=True)
        table.add_column("Description", style="dim")
        for cmd, desc in commands:
            table.add_row(f"  {cmd}", desc)
        console_help.print(table)
        return 0

    # ISC-7: Show detailed help for specific command
    if args.topic:
        # Handle top-level commands
        if args.topic in subparsers.choices:
            subparsers.choices[args.topic].print_help()
        else:
            print_error(f"Unknown command: '{args.topic}'")
            console_help.print("[dim]Run [cyan]bos help[dim] to see all available commands.[/]")
            return 1
    else:
        parser.print_help()
    return 0
