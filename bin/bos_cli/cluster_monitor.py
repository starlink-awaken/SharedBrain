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
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Cluster Monitor ≡ Monitor
# 内涵 ≝ {Cluster, Monitor}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, ClusterMonitor)}
# 功能 ⊢ {Cluster_Monitor, Init_Cluster, Validate_Monitor}
# =============================================================================

"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: "@dashboard-lead"
Layer: L0
Summary: Cluster monitoring dashboard - 集群监控可视化
Tags:
  - cli
  - cluster
  - monitoring
  - swarm
Authority: TRK-024-EVO
---

集群监控 Dashboard - 实现 `bos monitor --cluster` 命令

功能特性:
- 展示集群拓扑结构
- 显示节点健康状态
- 实时任务分布
- 集成 ConnectivityManager 状态
- 集成 SwarmLifecycleManager 节点发现
- WebSocket/轮询实时更新
"""


import argparse
import time
from typing import Any

from rich.layout import Layout
from rich.live import Live
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from .api_client import DaemonConnectionError, bos_call
from .ui import console

# =============================================================================
# 数据获取层 - Data Fetching Layer
# =============================================================================


class ClusterDataFetcher:
    """集群数据获取器 - 从Daemon获取集群状态数据"""

    def __init__(self) -> None:
        self._last_error: Exception | None = None

    def get_cluster_status(self) -> dict[str, Any]:
        """获取集群状态 - 调用 SwarmLifecycleManager.get_cluster_status()"""
        try:
            result = bos_call("bos://execution/swarm/cluster_status", {})
            if isinstance(result, dict) and result.get("status") == "success":
                return result.get("data", {})
            return {}
        except (DaemonConnectionError, OSError, ValueError) as e:
            self._last_error = e
            return {}

    def get_connectivity_status(self) -> dict[str, Any]:
        """获取连接状态 - 调用 ConnectivityManager.get_status_dict()"""
        try:
            result = bos_call("bos://gateway/connectivity/status", {})
            if isinstance(result, dict) and result.get("status") == "success":
                return result.get("data", {})
            return {}
        except (DaemonConnectionError, OSError, ValueError) as e:
            self._last_error = e
            return {}

    def get_active_workers(self) -> list[dict[str, Any]]:
        """获取活跃Worker列表"""
        try:
            result = bos_call("bos://execution/swarm/list_active", {})
            if isinstance(result, dict) and result.get("status") == "success":
                return result.get("data", {}).get("workers", [])
            return []
        except (DaemonConnectionError, OSError, ValueError):
            return []

    def get_federation_nodes(self) -> list[dict[str, Any]]:
        """获取联邦节点列表"""
        try:
            result = bos_call("bos://gateway/p2p/peers", {})
            if isinstance(result, dict) and result.get("status") == "success":
                return result.get("data", {}).get("peers", [])
            return []
        except (DaemonConnectionError, OSError, ValueError):
            return []

    def get_task_distribution(self) -> dict[str, Any]:
        """获取任务分布统计"""
        try:
            result = bos_call("bos://execution/swarm/task_stats", {})
            if isinstance(result, dict) and result.get("status") == "success":
                return result.get("data", {})
            return {}
        except (DaemonConnectionError, OSError, ValueError):
            return {}

    def get_last_error(self) -> Exception | None:
        """获取最后一次错误"""
        return self._last_error


# =============================================================================
# 面板渲染层 - Panel Rendering Layer
# =============================================================================


class ClusterMonitorPanels:
    """集群监控面板渲染器"""

    def __init__(self, fetcher: ClusterDataFetcher) -> None:
        self._fetcher = fetcher

    def _error_panel(self, title: str) -> Panel:
        """创建错误面板"""
        err = self._fetcher.get_last_error()
        msg = f"[red]Connection Error:[/] {err}" if err else "[red]Daemon Offline[/]"
        return Panel(Text(msg, justify="center"), title=title, border_style="red")

    def panel_cluster_overview(self) -> Panel:
        """集群概览面板"""
        cluster_data = self._fetcher.get_cluster_status()
        conn_data = self._fetcher.get_connectivity_status()

        if not cluster_data and not conn_data:
            return self._error_panel("[bold cyan]CLUSTER OVERVIEW[/]")

        # 构建概览表格
        grid = Table.grid(expand=True)
        grid.add_column(justify="left", style="cyan")
        grid.add_column(justify="right", style="white")

        # 连接状态
        conn_state = conn_data.get("state", "UNKNOWN")
        is_operational = conn_data.get("is_operational", False)
        is_federated = conn_data.get("is_federated", False)

        state_color = "green" if is_operational else "red"
        grid.add_row("Connectivity State", f"[{state_color}]{conn_state}[/]")

        if is_federated:
            grid.add_row("Federation Mode", "[bold green]ENABLED[/]")
        else:
            grid.add_row("Federation Mode", "[dim]STANDALONE[/]")

        # 节点统计
        active_workers = cluster_data.get("active_workers", 0)
        nodes = cluster_data.get("nodes", {})
        grid.add_row("Active Workers", f"[bold yellow]{active_workers}[/]")
        grid.add_row("Cluster Nodes", f"[bold cyan]{len(nodes)}[/]")

        # Bootstrap 节点
        bootstrap = cluster_data.get("bootstrap_nodes", [])
        if bootstrap:
            grid.add_row("Bootstrap Nodes", f"[dim]{', '.join(bootstrap[:3])}[/]")

        return Panel(grid, title="[bold cyan]CLUSTER OVERVIEW[/]", border_style="cyan")

    def panel_node_topology(self) -> Panel:
        """节点拓扑面板"""
        cluster_data = self._fetcher.get_cluster_status()
        federation_nodes = self._fetcher.get_federation_nodes()
        workers = self._fetcher.get_active_workers()

        if not cluster_data and not federation_nodes:
            return Panel(
                Text("Scanning for nodes...", style="dim italic"),
                title="[bold blue]NODE TOPOLOGY[/]",
                border_style="blue",
            )

        table = Table(box=None, expand=True)
        table.add_column("Node ID", style="bold blue")
        table.add_column("Type", style="cyan")
        table.add_column("Status", justify="center")
        table.add_column("Address", style="dim")

        # 添加联邦节点
        for node in federation_nodes[:8]:
            node_id = node.get("node_id", "unknown")[:12]
            addr = node.get("address", "N/A")
            table.add_row(f"🌐 {node_id}", "Federated", "[green]●[/]", addr)

        # 添加本地Workers
        for worker in workers[:5]:
            worker_id = worker.get("worker_id", "unknown")[:12]
            state = worker.get("state", "UNKNOWN")
            status_color = "green" if state == "ACTIVE" else "yellow"
            table.add_row(f"⚙️ {worker_id}", "Worker", f"[{status_color}]●[/]", "local")

        return Panel(table, title="[bold blue]NODE TOPOLOGY[/]", border_style="blue")

    def panel_task_distribution(self) -> Panel:
        """任务分布面板"""
        task_stats = self._fetcher.get_task_distribution()
        workers = self._fetcher.get_active_workers()

        if not task_stats and not workers:
            return Panel(
                Text("No active tasks", style="dim italic"),
                title="[bold magenta]TASK DISTRIBUTION[/]",
                border_style="magenta",
            )

        table = Table(box=None, expand=True)
        table.add_column("Worker", style="bold magenta")
        table.add_column("Running", justify="right")
        table.add_column("Completed", justify="right")
        table.add_column("Failed", justify="right")

        # 从Worker数据统计任务
        for worker in workers[:8]:
            worker_id = worker.get("worker_id", "unknown")[:16]
            running = worker.get("running_tasks", 0)
            completed = worker.get("completed_tasks", 0)
            failed = worker.get("failed_tasks", 0)

            table.add_row(
                worker_id, f"[yellow]{running}[/]", f"[green]{completed}[/]", f"[red]{failed}[/]"
            )

        return Panel(table, title="[bold magenta]TASK DISTRIBUTION[/]", border_style="magenta")

    def panel_connectivity_details(self) -> Panel:
        """连接详情面板"""
        conn_data = self._fetcher.get_connectivity_status()

        if not conn_data:
            return self._error_panel("[bold yellow]CONNECTIVITY DETAILS[/]")

        grid = Table.grid(expand=True)
        grid.add_column(justify="left", style="white")
        grid.add_column(justify="right", style="cyan")

        state = conn_data.get("state", "UNKNOWN")
        last_online = conn_data.get("last_online")
        reconnect_attempts = conn_data.get("reconnect_attempts", 0)
        seconds_in_state = conn_data.get("seconds_in_state", 0)
        seconds_since_online = conn_data.get("seconds_since_online")

        # 状态颜色映射
        state_colors = {
            "ONLINE": "green",
            "OFFLINE": "red",
            "RECONNECTING": "yellow",
            "DEGRADED": "yellow",
        }
        state_color = state_colors.get(state, "white")

        grid.add_row("State", f"[{state_color}]{state}[/]")
        grid.add_row("Reconnect Attempts", str(reconnect_attempts))
        grid.add_row("Time in State", f"{seconds_in_state}s")

        if last_online:
            grid.add_row("Last Online", str(last_online)[:19])

        if seconds_since_online is not None:
            grid.add_row("Since Offline", f"{seconds_since_online}s")

        return Panel(grid, title="[bold yellow]CONNECTIVITY DETAILS[/]", border_style="yellow")

    def panel_worker_health(self) -> Panel:
        """Worker健康面板"""
        workers = self._fetcher.get_active_workers()

        if not workers:
            return Panel(
                Text("No workers active", style="dim italic"),
                title="[bold green]WORKER HEALTH[/]",
                border_style="green",
            )

        table = Table(box=None, expand=True)
        table.add_column("Worker", style="bold green")
        table.add_column("State", justify="center")
        table.add_column("Heartbeat", justify="right")
        table.add_column("Load", justify="right")

        for worker in workers[:6]:
            worker_id = worker.get("worker_id", "unknown")[:16]
            state = worker.get("state", "UNKNOWN")
            heartbeat = worker.get("last_heartbeat", 0)
            load = worker.get("load", 0)

            state_color = "green" if state == "ACTIVE" else "red"
            load_color = "green" if load < 70 else "yellow" if load < 90 else "red"

            table.add_row(
                worker_id,
                f"[{state_color}]{state}[/]",
                f"{heartbeat:.0f}s ago",
                f"[{load_color}]{load}%[/]",
            )

        return Panel(table, title="[bold green]WORKER HEALTH[/]", border_style="green")

    def panel_cluster_events(self) -> Panel:
        """集群事件日志面板"""
        try:
            result = bos_call(
                "bos://execution/log", {"limit": 8, "filter": "swarm,cluster,federation"}
            )
            if not isinstance(result, dict) or result.get("status") != "success":
                return Panel(
                    Text("No recent events", style="dim"),
                    title="[bold white]CLUSTER EVENTS[/]",
                    border_style="white",
                )

            logs = result.get("logs", [])
            lines = []
            for entry in logs:
                lvl = entry.get("level", "INFO")
                msg = entry.get("message", "")[:50]
                color = "red" if lvl == "ERROR" else "yellow" if lvl == "WARN" else "dim"
                lines.append(f"[{color}]{lvl:5}[/] {msg}")

            return Panel(
                "\n".join(lines), title="[bold white]CLUSTER EVENTS[/]", border_style="white"
            )
        except (DaemonConnectionError, OSError):
            return self._error_panel("[bold white]CLUSTER EVENTS[/]")


# =============================================================================
# 布局构建器 - Layout Builder
# =============================================================================


class ClusterMonitorLayout:
    """集群监控布局构建器"""

    def __init__(self, fetcher: ClusterDataFetcher, panels: ClusterMonitorPanels) -> None:
        self._fetcher = fetcher
        self._panels = panels

    def build(self) -> Layout:
        """构建完整布局"""
        layout = Layout()
        layout.split_column(
            Layout(name="header", size=3),
            Layout(name="main"),
        )
        layout["main"].split_row(
            Layout(name="left", ratio=1),
            Layout(name="center", ratio=2),
            Layout(name="right", ratio=1),
        )
        layout["left"].split_column(
            Layout(name="overview", ratio=1),
            Layout(name="connectivity", ratio=1),
        )
        layout["center"].split_column(
            Layout(name="topology", ratio=2),
            Layout(name="events", ratio=1),
        )
        layout["right"].split_column(
            Layout(name="health", ratio=1),
            Layout(name="tasks", ratio=1),
        )

        # 更新各面板内容
        from datetime import datetime

        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        header = Text.assemble(
            ("🧠 B-OS Cluster Monitor  ", "bold white"),
            (f"  {now}", "dim cyan"),
            ("  [q: quit]", "dim"),
        )
        layout["header"].update(Panel(header, border_style="bright_black"))
        layout["overview"].update(self._panels.panel_cluster_overview())
        layout["connectivity"].update(self._panels.panel_connectivity_details())
        layout["topology"].update(self._panels.panel_node_topology())
        layout["events"].update(self._panels.panel_cluster_events())
        layout["health"].update(self._panels.panel_worker_health())
        layout["tasks"].update(self._panels.panel_task_distribution())

        return layout


# =============================================================================
# 命令处理 - Command Handler
# =============================================================================


def handle_cluster_monitor(args: argparse.Namespace) -> None:
    """处理 `bos monitor --cluster` 命令"""
    interval = getattr(args, "interval", 2.0)

    fetcher = ClusterDataFetcher()
    panels = ClusterMonitorPanels(fetcher)
    layout_builder = ClusterMonitorLayout(fetcher, panels)

    console.print("[bold cyan]Starting B-OS Cluster Monitor...[/]")
    console.print("[dim]Press Ctrl+C to exit[/]")

    try:
        with Live(layout_builder.build(), refresh_per_second=1, screen=True) as live:
            while True:
                time.sleep(interval)
                live.update(layout_builder.build())
    except KeyboardInterrupt:
        console.print("\n[yellow]Cluster monitor stopped.[/]")


def register_cluster_monitor_parser(subparsers: argparse._SubParsersAction) -> None:
    """注册集群监控子命令"""
    # 方式1: 作为 bos monitor 的子选项
    monitor_parser = subparsers.add_parser(
        "monitor",
        help="System monitoring dashboard",
        description="Launch various monitoring dashboards",
    )
    monitor_subparsers = monitor_parser.add_subparsers(dest="monitor_type", help="Monitor type")

    cluster_parser = monitor_subparsers.add_parser(
        "cluster",
        help="Cluster monitoring dashboard - 集群监控可视化",
        description="Display cluster topology, node health, and task distribution",
    )
    cluster_parser.add_argument(
        "--interval",
        "-i",
        type=float,
        default=2.0,
        help="Refresh interval in seconds (default: 2.0)",
    )
    cluster_parser.set_defaults(func=handle_cluster_monitor, monitor_type="cluster")
