"""
---
Type: Tool
Status: ACTIVE
Version: 2.1.0
Owner: "@Prime"
Layer: L0
Summary: Real-time BOS-URI pulse monitor & system dashboard with Neuro-Viz.
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Pulse ≡ Module
# 内涵 ≝ {Pulse}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, Pulse)}
# 功能 ⊢ {Init_Pulse, Execute_Pulse, Validate_Pulse}
# =============================================================================


import argparse
import time
from collections import Counter
from collections.abc import Mapping

from rich.console import Group
from rich.layout import Layout
from rich.live import Live
from rich.panel import Panel

from .api_client import DaemonConnectionError, bos_call
from .ui import console, create_table


def _panel_for_daemon_error(title: str, prefix: str, error: Exception) -> Panel:
    return Panel(f"[red]{prefix}: {error}[/]", title=title)


def register_pulse_parser(subparsers: argparse._SubParsersAction) -> None:
    # bos pulse
    parser = subparsers.add_parser(
        "pulse",
        help="Primary live observability stream for BOS-URI activity",
        description=(
            "Primary live observability surface for BOS-URI calls, trace IDs, "
            "metabolic costs, and live follow mode."
        ),
    )
    parser.add_argument("--limit", type=int, default=20, help="Number of recent pulses to show")
    parser.add_argument("--follow", "-f", action="store_true", help="Follow the pulse stream")
    parser.add_argument("--interval", type=float, default=2.0, help="Refresh interval in seconds")
    parser.add_argument(
        "--metrics", "-m", action="store_true", help="Show Prometheus metrics summary"
    )
    parser.add_argument("--slo", action="store_true", help="Show SLO compliance status")
    parser.add_argument(
        "--export-grafana", action="store_true", help="Export Grafana dashboard JSON"
    )
    parser.set_defaults(func=handle_pulse)

    # bos monitor (alias/enhanced version of pulse --follow)
    monitor_p = subparsers.add_parser(
        "monitor",
        help="Compatibility alias for bos pulse --follow",
        description=(
            "Compatibility alias for bos pulse --follow. Keep using this for "
            "older operator workflows, but prefer bos pulse as the canonical "
            "live observability surface."
        ),
    )
    monitor_p.add_argument("--interval", type=float, default=1.0, help="Refresh interval")
    monitor_p.add_argument(
        "--cluster", "-c", action="store_true", help="Launch cluster monitoring dashboard"
    )

    # Import cluster monitor handler
    try:
        from .cluster_monitor import handle_cluster_monitor

        monitor_p.set_defaults(
            func=lambda args: (
                handle_cluster_monitor(args)
                if getattr(args, "cluster", False)
                else handle_pulse(args)
            )
        )
    except ImportError:
        # Fallback if cluster_monitor module is not available
        monitor_p.set_defaults(func=handle_pulse)


def get_pulse_table(limit: int = 20) -> tuple[Panel, Counter]:
    """Fetch recent logs and return (table_panel, node_call_counter)."""
    node_counter = Counter()
    try:
        result = bos_call("bos://execution/log", {"limit": limit})
    except (DaemonConnectionError, OSError, ValueError) as error:
        return _panel_for_daemon_error("BOS-URI Pulse Stream", "Pulse Error", error), node_counter

    if not isinstance(result, Mapping) or result.get("status") != "success":
        message = (
            result.get("message", "unknown error")
            if isinstance(result, Mapping)
            else "invalid response"
        )
        return Panel(
            f"[red]Error fetching logs: {message}[/]", title="BOS-URI Pulse Stream"
        ), node_counter

    logs = result.get("logs", [])
    if not logs:
        return Panel(
            "[yellow]No pulses detected yet...[/]", title="BOS-URI Pulse Stream"
        ), node_counter
    if not isinstance(logs, list):
        return Panel(
            "[red]Error fetching logs: invalid logs payload[/]", title="BOS-URI Pulse Stream"
        ), node_counter

    log_entries = [entry for entry in logs if isinstance(entry, dict)]
    if not log_entries:
        return Panel(
            "[yellow]No pulses detected yet...[/]", title="BOS-URI Pulse Stream"
        ), node_counter

    log_entries.sort(key=lambda x: x.get("timestamp", 0))
    table = create_table("", ["Timestamp", "Trace ID", "URI", "Status", "EU Cost"])

    for entry in log_entries:
        ts = time.strftime("%H:%M:%S", time.localtime(entry.get("timestamp", 0)))
        params = entry.get("params", {}) or {}
        trace_ctx = params.get("_trace_context", {}) if isinstance(params, dict) else {}
        trace_id = trace_ctx.get("trace_id", "—")[:8]
        uri = entry.get("uri", "—")
        status = entry.get("status", "unknown")

        # [Evolution V4] Detect Healing Pulses
        is_healing = False
        if uri == "bos://gateway/p2p/broadcast":
            facts = params.get("facts", [])
            if any(f.get("pred") == "healed_by" for f in facts):
                is_healing = True

        status_fmt = f"[green]{status}[/]" if status == "success" else f"[red]{status}[/]"
        if is_healing:
            status_fmt = "[bold reverse green] HEALING [/]"

        res_data = entry.get("result", {}) or {}
        eu_cost = (
            f"{res_data['eu_consumed']:.4f}"
            if isinstance(res_data, dict) and "eu_consumed" in res_data
            else "—"
        )
        table.add_row(ts, trace_id, uri, status_fmt, eu_cost)

        # Extract target domain for topology
        if "bos://" in uri:
            domain = uri.split("://")[1].split("/")[0]
            node_counter[domain] += 1

    return Panel(table, title="[bold cyan]BOS-URI Pulse Stream", border_style="cyan"), node_counter


def get_economy_panel() -> Panel:
    """Fetch system motivation and economy status via EgoEngine."""
    try:
        res = bos_call("bos://genesis/ego/sense", {})
    except (DaemonConnectionError, OSError, ValueError) as error:
        return _panel_for_daemon_error("Homeostasis", "Homeostasis Error", error)

    if not isinstance(res, Mapping) or res.get("status") != "success":
        return Panel("[red]EgoEngine unreachable[/]", title="Homeostasis")

    data = res.get("state", {})
    motivation = res.get("motivation", "UNKNOWN")
    eu_balance = data.get("eu_balance", 0.0)
    failed_count = data.get("failed_tasks_count", 0)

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


def get_topology_panel(node_counter: Counter) -> Panel:
    """Render a heatmap-based Neuro-Topology."""
    core_domains = ["gateway", "execution", "memory", "genesis", "economy", "immunity"]

    lines = []
    lines.append("[bold white]Nucleus Central[/]")
    lines.append("   │")

    for domain in core_domains:
        count = node_counter.get(domain, 0)
        # Heatmap logic
        color = "dim white"
        if count > 10:
            color = "bold red"
        elif count > 5:
            color = "bold yellow"
        elif count > 0:
            color = "bold green"

        indicator = "◈" if count > 0 else "◇"
        lines.append(
            f"   └── [{color}]{indicator} {domain.upper():<10}[/] [dim]({count} pulses)[/]"
        )

    return Panel("\n".join(lines), title="[bold blue]Neuro-Topology Heatmap", border_style="blue")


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
        Layout(name="topology", ratio=2),
    )
    return layout


def get_metrics_panel() -> Panel:
    """Fetch Prometheus metrics and render as a table panel."""
    try:
        result = bos_call("bos://execution/metrics_snapshot", {})
    except (DaemonConnectionError, OSError, ValueError) as error:
        return _panel_for_daemon_error("Prometheus Metrics", "Metrics Error", error)

    if not isinstance(result, dict):
        return Panel("[yellow]No metrics available[/]", title="Prometheus Metrics")

    data = result.get("metrics", {})
    lines = ["[bold cyan]Key Metrics[/]", ""]

    # EU metrics
    eu = data.get("eu", {})
    lines.append(f"💰 [bold]EU Balance:[/]  [green]{eu.get('balance', 0.0):.2f}[/]")
    lines.append(f"   [dim]EU Spent Total: {eu.get('spent_total', 0.0):.2f}[/]")

    # Health
    health = data.get("health", {})
    status = health.get("status", "unknown")
    status_color = "green" if status == "healthy" else "yellow" if status == "degraded" else "red"
    lines.append(f"🚦 [bold]Health:[/]    [{status_color}]{status}[/]")

    # Uptime
    uptime_s = data.get("uptime_seconds", 0.0)
    lines.append(f"⏱  [bold]Uptime:[/]   [cyan]{uptime_s:.0f}s[/]")

    # LLM Quota
    llm_quota = data.get("llm_quota", {})
    if llm_quota:
        qs = llm_quota.get("status", "unknown")
        qc = "green" if qs == "healthy" else "yellow"
        models = llm_quota.get("model_list", [])
        model_str = ", ".join(models[:5]) if models else ""
        if model_str:
            lines.append(f"🤖 [bold]LLM Quota:[/] [{qc}]{qs}[/] · {model_str}")

    control_plane = data.get("control_plane", {})
    gate = control_plane.get("gate", {})
    approval = control_plane.get("approval", {})
    continuity = control_plane.get("continuity", {})
    dispatch = control_plane.get("dispatch", {})
    if control_plane:
        lines.append("")
        lines.append("[bold cyan]Control Plane Evidence[/]")
        lines.append(
            f"🛡️ [bold]Gate Block Rate:[/] [yellow]{gate.get('block_rate', 0.0):.2%}[/]"
        )
        lines.append(
            "✅ [bold]Approval Submissions:[/] "
            f"[green]{approval.get('submissions_total', 0.0):.0f}[/]"
        )
        lines.append(
            "🔁 [bold]Continuity Dispatch Success:[/] "
            f"[cyan]{continuity.get('dispatch_succeeded_total', 0.0):.0f}[/]"
        )
        lines.append(
            f"🚚 [bold]Dispatch Total:[/] [magenta]{dispatch.get('total', 0.0):.0f}[/]"
        )

    return Panel("\n".join(lines), title="[bold cyan]Prometheus Metrics", border_style="cyan")


def get_slo_panel() -> Panel:
    """Fetch SLO status and render as a compliance panel."""
    try:
        result = bos_call("bos://monitoring/slo_status", {})
    except (DaemonConnectionError, OSError, ValueError) as error:
        return _panel_for_daemon_error("SLO Status", "SLO Error", error)

    if not isinstance(result, dict):
        return Panel("[yellow]No SLO data available[/]", title="SLO Compliance")

    lines = ["[bold yellow]SLO Compliance Status[/]", ""]
    slo_data = result.get("slo", {})

    for endpoint, status in slo_data.items():
        compliance = status.get("compliance_pct", 0.0)
        color = "green" if compliance >= 99 else "yellow" if compliance >= 90 else "red"
        lines.append(f"{endpoint[:30]:<30} [{color}]{compliance:.2f}%[/]")

    return Panel("\n".join(lines), title="[bold yellow]SLO Compliance", border_style="yellow")


def handle_export_grafana() -> None:
    """Export Grafana dashboard JSON to stdout."""
    import sys

    try:
        from importlib import import_module

        mod = import_module("organs.D_Monitoring.organs.grafana_exporter")
        GrafanaExporter = mod.GrafanaExporter
        exporter = GrafanaExporter()
        print(exporter.export_json(indent=2))
    except ImportError:
        console.print("[red]GrafanaExporter module not found[/]")
        sys.exit(1)
    except AttributeError:
        console.print("[red]GrafanaExporter class not found in module[/]")
        sys.exit(1)


def handle_pulse(args: argparse.Namespace) -> None:
    """Handle 'bos pulse' or 'bos monitor'."""

    # Handle standalone export-grafana
    if getattr(args, "export_grafana", False):
        handle_export_grafana()
        return

    if getattr(args, "metrics", False):
        console.print(get_metrics_panel())
        return

    if getattr(args, "slo", False):
        console.print(get_slo_panel())
        return

    if getattr(args, "command", "") == "monitor" or getattr(args, "follow", False):
        layout = make_layout()
        layout["header"].update(
            Panel("[bold cyan]SharedBrain B-OS Sovereign Evolution Monitor[/]", border_style="blue")
        )

        with Live(layout, refresh_per_second=4, screen=True):
            try:
                while True:
                    pulse_panel, node_counter = get_pulse_table()
                    layout["pulse"].update(pulse_panel)
                    layout["sidebar"]["homeostasis"].update(get_economy_panel())
                    layout["sidebar"]["topology"].update(get_topology_panel(node_counter))
                    time.sleep(getattr(args, "interval", 1.0))
            except KeyboardInterrupt:
                pass
    else:
        panel, _ = get_pulse_table(args.limit)
        console.print(panel)
