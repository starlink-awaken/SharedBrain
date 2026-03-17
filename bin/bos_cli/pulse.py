"""
---
Type: Tool
Status: ACTIVE
Version: 2.0.0
Owner: "@Prime"
Layer: L0
Summary: Real-time BOS-URI pulse monitor & system dashboard.
---
"""
import time
from collections.abc import Mapping

from rich.console import Group
from rich.layout import Layout
from rich.live import Live
from rich.panel import Panel

from .api_client import DaemonConnectionError, bos_call
from .ui import console, create_table


def _panel_for_daemon_error(title: str, prefix: str, error: Exception) -> Panel:
    return Panel(f"[red]{prefix}: {error}[/]", title=title)


def register_pulse_parser(subparsers):
    # bos pulse
    parser = subparsers.add_parser(
        "pulse",
        help="Real-time BOS-URI holographic pulse monitor",
        description="Monitor BOS-URI calls, trace IDs, and metabolic costs in real-time.",
    )
    parser.add_argument("--limit", type=int, default=20, help="Number of recent pulses to show")
    parser.add_argument("--follow", "-f", action="store_true", help="Follow the pulse stream")
    parser.add_argument("--interval", type=float, default=2.0, help="Refresh interval in seconds")

    # bos monitor (alias/enhanced version of pulse --follow)
    monitor_p = subparsers.add_parser(
        "monitor",
        help="Pulse TUI - Real-time system monitoring dashboard",
        description="Live dashboard showing Trace Flow, EU Consumption, and System Health.",
    )
    monitor_p.add_argument("--interval", type=float, default=1.0, help="Refresh interval")


def get_pulse_table(limit: int = 20) -> Panel:
    """Fetch recent logs and return a populated table."""
    try:
        result = bos_call("bos://execution/log", {"limit": limit})
    except (DaemonConnectionError, OSError, ValueError) as error:
        return _panel_for_daemon_error("BOS-URI Pulse Stream", "Pulse Error", error)

    if not isinstance(result, Mapping) or result.get("status") != "success":
        message = result.get("message", "unknown error") if isinstance(result, Mapping) else "invalid response"
        return Panel(f"[red]Error fetching logs: {message}[/]", title="BOS-URI Pulse Stream")

    logs = result.get("logs", [])
    if not logs:
        return Panel("[yellow]No pulses detected yet...[/]", title="BOS-URI Pulse Stream")

    logs.sort(key=lambda x: x.get("timestamp", 0))
    table = create_table(
        "",
        ["Timestamp", "Trace ID", "URI", "Status", "EU Cost"],
        box_style="SIMPLE",
    )

    for entry in logs:
        ts = time.strftime("%H:%M:%S", time.localtime(entry.get("timestamp", 0)))
        params = entry.get("params", {}) or {}
        trace_ctx = params.get("_trace_context", {}) if isinstance(params, dict) else {}
        trace_id = trace_ctx.get("trace_id", "—")[:8]
        uri = entry.get("uri", "—")
        status = entry.get("status", "unknown")
        status_fmt = f"[green]{status}[/]" if status == "success" else f"[red]{status}[/]"
        res_data = entry.get("result", {}) or {}
        eu_cost = (
            f"{res_data['eu_consumed']:.4f}"
            if isinstance(res_data, dict) and "eu_consumed" in res_data
            else "—"
        )
        table.add_row(ts, trace_id, uri, status_fmt, eu_cost)

    return Panel(table, title="[bold cyan]BOS-URI Pulse Stream", border_style="cyan")


def get_economy_panel() -> Panel:
    """Fetch system motivation and economy status via EgoEngine."""
    try:
        res = bos_call("bos://genesis/ego/sense", {})
    except (DaemonConnectionError, OSError, ValueError) as error:
        return _panel_for_daemon_error("Homeostasis", "Homeostasis Error", error)

    if not isinstance(res, Mapping) or res.get("status") != "success":
        message = res.get("message", "unknown error") if isinstance(res, Mapping) else "invalid response"
        return Panel(f"[red]EgoEngine unreachable: {message}[/]", title="Homeostasis")

    data = res.get("state", {})
    motivation = res.get("motivation", "UNKNOWN")
    eu_balance = data.get("eu_balance", 0.0)
    failed_count = data.get("failed_tasks_count", 0)

    # Color coding for motivation
    mot_color = "green"
    if motivation == "SURVIVE":
        mot_color = "red"
    elif motivation == "HEAL":
        mot_color = "magenta"
    elif motivation == "EXPLORE":
        mot_color = "cyan"

    content = Group(
        f"💰 [bold]Balance:[/]  [green]{eu_balance:.2f} EU[/]",
        f"🧠 [bold]Motivation:[/] [{mot_color}]{motivation}[/]",
        f"🩹 [bold]Failures:[/]   [red]{failed_count}[/]",
        "🚦 [bold]Status:[/]     [green]ACTIVE[/]",
    )
    return Panel(content, title="[bold yellow]Homeostasis", border_style="yellow")


def get_topology_panel() -> Panel:
    """Fetch neural topology facts and render ASCII graph."""
    try:
        res = bos_call("bos://gateway/p2p/query_facts", {"pred": "depends_on"})
        facts = res.get("results", []) if isinstance(res, dict) else []
        
        if not facts:
            return Panel("[dim italic]Discovery in progress...[/]", title="Neural Topology")

        lines = []
        for f in facts[:5]:
            lines.append(f" {f.get('sub')} ➔ {f.get('obj')}")
        
        return Panel("\n".join(lines), title="[bold blue]Neural Topology", border_style="blue")
    except (DaemonConnectionError, OSError, ValueError):
        return Panel("[red]Topology Offline[/]", title="Neural Topology")


def make_layout() -> Layout:
    layout = Layout()
    layout.split_column(
        Layout(name="header", size=3),
        Layout(name="main"),
    )
    layout["main"].split_row(
        Layout(name="pulse", ratio=3),
        Layout(name="sidebar", ratio=1),
    )
    layout["sidebar"].split_column(
        Layout(name="homeostasis", ratio=1),
        Layout(name="topology", ratio=1),
    )
    return layout


def handle_pulse(args) -> None:
    """Handle 'bos pulse' or 'bos monitor'."""
    if getattr(args, "command", "") == "monitor" or args.follow:
        # Run TUI
        layout = make_layout()
        layout["header"].update(
            Panel("[bold cyan]SharedBrain B-OS System Monitor[/]", border_style="blue")
        )

        with Live(layout, refresh_per_second=4, screen=True):
            try:
                while True:
                    layout["pulse"].update(get_pulse_table())
                    layout["sidebar"]["homeostasis"].update(get_economy_panel())
                    layout["sidebar"]["topology"].update(get_topology_panel())
                    time.sleep(getattr(args, "interval", 1.0))
            except KeyboardInterrupt:
                pass
    else:
        # Single shot
        panel = get_pulse_table(args.limit)
        console.print(panel)
