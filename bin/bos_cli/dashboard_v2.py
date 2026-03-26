"""
---
Type: Tool
Status: ACTIVE
Version: 2.0.0
Owner: "@Prime"
Layer: L0
Summary: B-OS Dashboard v2.0 - Unified monitoring and control center
Tags: [dashboard, tui, monitoring, cli, v2]
Authority: bin/bos_cli/AGENTS.md
---

B-OS Dashboard v2.0 - 统一监控与控制中心

功能特性:
- 多视图模式: Overview | Extensions | Federation | Economy | Security | Evolution
- 实时数据刷新
- 键盘快捷键导航
- 详细面板信息
- 集成所有 B-OS 子系统状态
"""

from __future__ import annotations

import datetime
import time
from collections import Counter
from typing import Any

from rich.align import Align
from rich.console import Group
from rich.layout import Layout
from rich.live import Live
from rich.panel import Panel
from rich.progress import BarColumn, Progress, TextColumn
# Sparkline may not be available in all rich versions
try:
    from rich.sparkline import Sparkline
    _HAS_SPARKLINE = True
except ImportError:
    _HAS_SPARKLINE = False
    Sparkline = None
from rich.table import Table
from rich.text import Text

from .api_client import DaemonConnectionError, bos_call, make_request


class DashboardV2:
    """B-OS Dashboard v2.0 - 统一监控中心"""

    # 视图模式
    VIEWS = ["overview", "extensions", "federation", "economy", "security", "evolution"]
    
    def __init__(self) -> None:
        self._current_view = "overview"
        self._view_index = 0
        self._eu_history: list[float] = []
        self._nectar_history: list[float] = []
        self._latency_history: list[float] = []
        self._refresh_count = 0
        self._last_data: dict[str, Any] = {}
        
    def _safe_bos_call(self, uri: str, params: dict | None = None) -> dict:
        """安全调用 BOS-URI，失败时返回空字典"""
        try:
            result = bos_call(uri, params or {})
            if isinstance(result, dict) and result.get("status") == "success":
                return result.get("data", result)
            return result if isinstance(result, dict) else {}
        except (DaemonConnectionError, OSError, ValueError):
            return {}
    
    # ==========================================================================
    # 数据获取层
    # ==========================================================================
    
    def _fetch_system_status(self) -> dict[str, Any]:
        """获取系统状态"""
        try:
            status_data = make_request("/health")
        except DaemonConnectionError:
            status_data = {"status": "OFFLINE"}
        return status_data
    
    def _fetch_economy_data(self) -> dict[str, Any]:
        """获取经济数据"""
        eu_raw = self._safe_bos_call("bos://economy/ledger/balance")
        return eu_raw if isinstance(eu_raw, dict) else {}
    
    def _fetch_immunity_data(self) -> dict[str, Any]:
        """获取安全/隔离数据"""
        return self._safe_bos_call("bos://immunity/status")
    
    def _fetch_federation_data(self) -> dict[str, Any]:
        """获取联邦数据"""
        return self._safe_bos_call("bos://gateway/p2p/status")
    
    def _fetch_extension_data(self) -> dict[str, Any]:
        """获取扩展数据"""
        # 从 extension_manager 获取
        result = self._safe_bos_call("bos://execution/extension/list")
        return {"extensions": result if isinstance(result, list) else []}
    
    def _fetch_evolution_data(self) -> dict[str, Any]:
        """获取进化数据"""
        return self._safe_bos_call("bos://genesis/ego/sense")
    
    def _fetch_task_data(self) -> dict[str, Any]:
        """获取任务数据"""
        return self._safe_bos_call("bos://execution/task/list", {"limit": 10})
    
    def _fetch_metrics_data(self) -> dict[str, Any]:
        """获取指标数据"""
        return self._safe_bos_call("bos://execution/metrics_snapshot")
    
    # ==========================================================================
    # 面板渲染 - 概览视图
    # ==========================================================================
    
    def _panel_header(self) -> Panel:
        """渲染头部面板"""
        now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # 视图指示器
        view_indicators = []
        for i, view in enumerate(self.VIEWS):
            if i == self._view_index:
                view_indicators.append(f"[bold cyan][{view.upper()}][/]")
            else:
                view_indicators.append(f"[dim]{view}[/]")
        
        header_text = Text.assemble(
            ("🧠 B-OS Dashboard v2.0  ", "bold white"),
            (f"{now}  ", "dim cyan"),
            (" | ", "dim"),
            ("Views: ", "dim"),
            (" | ".join(view_indicators), ""),
            ("  [1-6:切换 q:退出]", "dim"),
        )
        return Panel(header_text, border_style="bright_black")
    
    def _panel_vitals(self, status_data: dict, immunity_data: dict) -> Panel:
        """渲染 vitals 面板"""
        table = Table.grid(expand=True)
        table.add_column(justify="left", style="cyan")
        table.add_column(justify="right", style="white")
        
        status = status_data.get("status", "OFFLINE")
        color = "green" if status == "healthy" else "yellow" if status == "degraded" else "red"
        table.add_row("System Status", f"[{color}]{status.upper()}[/]")
        table.add_row("Version", str(status_data.get("version", "unknown")))
        
        # 隔离信息
        q_count = immunity_data.get("quarantined_count", 0)
        q_color = "green" if q_count == 0 else "red"
        table.add_row("Quarantine", f"[{q_color}]{q_count}[/]")
        
        # 安全模式
        if immunity_data.get("safe_mode"):
            table.add_row("🛡️ SAFE MODE", "[bold yellow]ACTIVE[/]")
        
        # 组件状态
        comps = status_data.get("components", {})
        for name, info in list(comps.items())[:4]:  # 限制显示数量
            c_status = info.get("status", "unknown")
            c_color = "green" if c_status in ("healthy", "ok") else "red"
            table.add_row(f" • {name.capitalize()}", f"[{c_color}]{c_status}[/]")
        
        return Panel(table, title="[bold cyan]VITALS[/]", border_style="cyan")
    
    def _panel_economy(self, eu_data: dict) -> Panel:
        """渲染经济面板"""
        balance = float(eu_data.get("balance", 0))
        price = float(eu_data.get("nectar_price", 1.0))
        
        # 更新历史数据
        self._eu_history.append(balance)
        self._nectar_history.append(price)
        if len(self._eu_history) > 40:
            self._eu_history.pop(0)
        if len(self._nectar_history) > 40:
            self._nectar_history.pop(0)
        
        table = Table.grid(expand=True)
        table.add_row(f"💰 EU Balance: [bold yellow]{balance:.2f}[/]")
        table.add_row(f"🍯 Nectar Price: [bold green]{price:.4f}[/] EU/N")
        
        # Sparkline (if available)
        if _HAS_SPARKLINE and len(self._eu_history) > 1 and Sparkline:
            try:
                spark = Sparkline(self._eu_history[-20:], width=20)
                table.add_row(f"EU Trend: {spark}")
            except Exception:
                pass
        
        return Panel(table, title="[bold yellow]ECONOMY[/]", border_style="yellow")
    
    def _panel_extensions(self) -> Panel:
        """渲染扩展面板"""
        ext_data = self._fetch_extension_data()
        extensions = ext_data.get("extensions", [])
        
        if not extensions:
            return Panel(
                Text("No extensions installed\nRun: bos ext list", style="dim"),
                title="[bold magenta]EXTENSIONS[/]",
                border_style="magenta"
            )
        
        table = Table(box=None, expand=True)
        table.add_column("ID", style="bold magenta")
        table.add_column("Version", style="dim")
        table.add_column("State", justify="center")
        
        for ext in extensions[:5]:
            state = ext.get("state", "unknown")
            state_color = "green" if state == "active" else "yellow" if state == "installed" else "red"
            table.add_row(
                ext.get("id", "?")[:20],
                ext.get("version", "?"),
                f"[{state_color}]{state}[/]"
            )
        
        if len(extensions) > 5:
            table.add_row(f"[dim]... and {len(extensions) - 5} more[/]", "", "")
        
        return Panel(table, title=f"[bold magenta]EXTENSIONS ({len(extensions)})[/]", border_style="magenta")
    
    def _panel_federation(self) -> Panel:
        """渲染联邦面板"""
        fed_data = self._fetch_federation_data()
        
        if not fed_data.get("online"):
            return Panel(
                Text("Federation Offline\nRun: bos federation status", style="dim"),
                title="[bold blue]FEDERATION[/]",
                border_style="blue"
            )
        
        table = Table.grid(expand=True)
        node_count = fed_data.get("node_count", 0)
        node_id = fed_data.get("node_id", "?")[:12]
        
        table.add_row("Status", "[bold green]ONLINE[/]")
        table.add_row("Node Count", f"[cyan]{node_count}[/]")
        table.add_row("Node ID", f"[dim]{node_id}...[/]")
        
        return Panel(table, title="[bold blue]FEDERATION[/]", border_style="blue")
    
    def _panel_tasks(self) -> Panel:
        """渲染任务面板"""
        tasks_data = self._fetch_task_data()
        tasks = tasks_data if isinstance(tasks_data, list) else tasks_data.get("tasks", [])
        
        if not tasks:
            return Panel(
                Text("No active tasks", style="dim"),
                title="[bold green]TASKS[/]",
                border_style="green"
            )
        
        table = Table(box=None, expand=True)
        table.add_column("Task", style="bold green")
        table.add_column("Status", justify="center")
        
        for task in tasks[:6]:
            status = task.get("status", "PENDING")
            color = "green" if status == "COMPLETED" else "yellow" if status == "IN_PROGRESS" else "dim"
            summary = task.get("summary", task.get("intent", "unknown"))[:25]
            table.add_row(summary, f"[{color}]{status}[/]")
        
        return Panel(table, title=f"[bold green]TASKS ({len(tasks)})[/]", border_style="green")
    
    def _panel_logs(self) -> Panel:
        """渲染日志面板"""
        try:
            logs_raw = bos_call("bos://execution/log", {"limit": 8})
            log_entries = logs_raw.get("logs", []) if isinstance(logs_raw, dict) else []
        except (DaemonConnectionError, OSError):
            log_entries = []
        
        lines = []
        for entry in log_entries:
            lvl = entry.get("level", "INFO")
            msg = entry.get("message", "")[:50]
            color = "red" if lvl == "ERROR" else "yellow" if lvl == "WARN" else "dim"
            lines.append(f"[{color}]{lvl:5}[/] {msg}")
        
        if not lines:
            lines.append("[dim]No recent logs[/]")
        
        return Panel("\n".join(lines), title="[bold white]LOGS[/]", border_style="white")
    
    # ==========================================================================
    # 面板渲染 - 扩展视图
    # ==========================================================================
    
    def _panel_extension_details(self) -> Panel:
        """渲染扩展详情面板"""
        ext_data = self._fetch_extension_data()
        extensions = ext_data.get("extensions", [])
        
        if not extensions:
            return Panel(
                "No extensions installed\n\n"
                "[dim]Install extensions with:[/]\n"
                "  bos ext install <market-id>\n"
                "  bos ext install <git-url>\n"
                "  bos ext install federation://node/ext",
                title="[bold magenta]EXTENSION DETAILS[/]",
                border_style="magenta"
            )
        
        table = Table(expand=True)
        table.add_column("ID", style="bold")
        table.add_column("Name", style="cyan")
        table.add_column("Version")
        table.add_column("Source")
        table.add_column("State")
        table.add_column("EU Cost", justify="right")
        
        for ext in extensions:
            state = ext.get("state", "unknown")
            state_color = {
                "active": "green",
                "installed": "dim",
                "paused": "yellow",
                "error": "red"
            }.get(state, "white")
            
            table.add_row(
                ext.get("id", "?")[:20],
                ext.get("name", "-")[:20],
                ext.get("version", "?"),
                ext.get("source", "?"),
                f"[{state_color}]{state}[/]",
                f"{ext.get('eu_cost', 0):.1f}"
            )
        
        return Panel(table, title=f"[bold magenta]INSTALLED EXTENSIONS ({len(extensions)})[/]", border_style="magenta")
    
    def _panel_extension_sources(self) -> Panel:
        """渲染扩展来源面板"""
        table = Table.grid(expand=True)
        table.add_column(style="bold cyan")
        table.add_column()
        
        table.add_row("Market", "https://market.sharedbrain.io")
        table.add_row("Git", "config/extensions/git_sources")
        table.add_row("Federation", "P2P peer sharing")
        table.add_row("Local", "config/extensions/")
        
        return Panel(table, title="[bold blue]EXTENSION SOURCES[/]", border_style="blue")
    
    # ==========================================================================
    # 面板渲染 - 联邦视图
    # ==========================================================================
    
    def _panel_federation_nodes(self) -> Panel:
        """渲染联邦节点面板"""
        fed_data = self._fetch_federation_data()
        
        if not fed_data.get("online"):
            return Panel(
                "Federation is currently offline\n\n"
                "[dim]Enable in config/federation.yaml:[/]\n"
                "  federation:\n"
                "    enabled: true",
                title="[bold blue]FEDERATION NODES[/]",
                border_style="blue"
            )
        
        # 获取节点列表
        peers_data = self._safe_bos_call("bos://gateway/p2p/peers")
        peers = peers_data.get("peers", []) if isinstance(peers_data, dict) else []
        
        if not peers:
            return Panel(
                "No peers discovered yet\n\n"
                "[dim]Add bootstrap nodes in config/federation.yaml[/]",
                title="[bold blue]FEDERATION NODES[/]",
                border_style="blue"
            )
        
        table = Table(expand=True)
        table.add_column("Node ID", style="bold")
        table.add_column("Address", style="dim")
        table.add_column("Latency", justify="right")
        table.add_column("Reputation", justify="right")
        
        for peer in peers[:8]:
            rep = peer.get("reputation", 0.5)
            rep_color = "green" if rep >= 0.8 else "yellow" if rep >= 0.5 else "red"
            table.add_row(
                peer.get("node_id", "?")[:16],
                peer.get("address", "N/A"),
                f"{peer.get('latency', 0):.1f}ms",
                f"[{rep_color}]{rep:.2f}[/]"
            )
        
        return Panel(table, title=f"[bold blue]PEER NODES ({len(peers)})[/]", border_style="blue")
    
    def _panel_federation_stats(self) -> Panel:
        """渲染联邦统计面板"""
        fed_data = self._fetch_federation_data()
        
        table = Table.grid(expand=True)
        table.add_column(style="cyan")
        table.add_column(justify="right")
        
        node_count = fed_data.get("node_count", 0)
        is_online = fed_data.get("online", False)
        
        table.add_row("Status", "[green]ONLINE[/]" if is_online else "[red]OFFLINE[/]")
        table.add_row("Connected Nodes", str(node_count))
        table.add_row("Node ID", fed_data.get("node_id", "?")[:20])
        
        return Panel(table, title="[bold cyan]FEDERATION STATS[/]", border_style="cyan")
    
    # ==========================================================================
    # 面板渲染 - 经济视图
    # ==========================================================================
    
    def _panel_economy_details(self, eu_data: dict) -> Panel:
        """渲染经济详情面板"""
        balance = float(eu_data.get("balance", 0))
        spent = float(eu_data.get("spent_total", 0))
        price = float(eu_data.get("nectar_price", 1.0))
        
        table = Table.grid(expand=True)
        table.add_column(style="cyan")
        table.add_column(justify="right")
        
        table.add_row("EU Balance", f"[bold yellow]{balance:.2f}[/]")
        table.add_row("EU Spent (Total)", f"[dim]{spent:.2f}[/]")
        table.add_row("Nectar Price", f"[green]{price:.4f}[/] EU/N")
        table.add_row("Est. Nectar Value", f"[cyan]{balance / price:.2f}[/] N")
        
        return Panel(table, title="[bold yellow]ECONOMY DETAILS[/]", border_style="yellow")
    
    def _panel_economy_history(self) -> Panel:
        """渲染经济历史面板"""
        if len(self._eu_history) < 2:
            return Panel(
                "Collecting data...",
                title="[bold yellow]EU HISTORY[/]",
                border_style="yellow"
            )
        
        content = []
        
        # Sparkline
        try:
            spark = Sparkline(self._eu_history[-30:], width=40)
            content.append(f"Balance Trend: {spark}")
        except Exception:
            pass
        
        # 统计数据
        recent = self._eu_history[-10:]
        if recent:
            avg = sum(recent) / len(recent)
            content.append(f"")
            content.append(f"Recent Avg: [cyan]{avg:.2f}[/] EU")
            content.append(f"Current: [yellow]{self._eu_history[-1]:.2f}[/] EU")
        
        return Panel("\n".join(content), title="[bold yellow]EU HISTORY[/]", border_style="yellow")
    
    # ==========================================================================
    # 面板渲染 - 安全视图
    # ==========================================================================
    
    def _panel_security_status(self, immunity_data: dict) -> Panel:
        """渲染安全状态面板"""
        q_count = immunity_data.get("quarantined_count", 0)
        safe_mode = immunity_data.get("safe_mode", False)
        threat_level = immunity_data.get("threat_level", 0)
        
        table = Table.grid(expand=True)
        table.add_column(style="cyan")
        table.add_column(justify="right")
        
        # 威胁等级颜色
        threat_colors = {0: "green", 1: "green", 2: "yellow", 3: "yellow", 4: "red", 5: "red"}
        threat_color = threat_colors.get(threat_level, "white")
        
        table.add_row("Threat Level", f"[{threat_color}]TL{threat_level}[/]")
        table.add_row("Quarantined", f"[red]{q_count}[/]" if q_count > 0 else f"[green]{q_count}[/]")
        table.add_row("Safe Mode", "[bold yellow]ACTIVE[/]" if safe_mode else "[dim]Inactive[/]")
        
        return Panel(table, title="[bold red]SECURITY STATUS[/]", border_style="red")
    
    def _panel_security_events(self) -> Panel:
        """渲染安全事件面板"""
        try:
            logs_raw = bos_call("bos://execution/log", {"limit": 6, "filter": "security,immunity,quarantine"})
            logs = logs_raw.get("logs", []) if isinstance(logs_raw, dict) else []
        except (DaemonConnectionError, OSError):
            logs = []
        
        if not logs:
            return Panel(
                "[dim]No security events[/]",
                title="[bold red]SECURITY EVENTS[/]",
                border_style="red"
            )
        
        lines = []
        for entry in logs:
            lvl = entry.get("level", "INFO")
            msg = entry.get("message", "")[:45]
            color = "red" if lvl == "ERROR" else "yellow" if lvl == "WARN" else "dim"
            lines.append(f"[{color}]{lvl:5}[/] {msg}")
        
        return Panel("\n".join(lines), title="[bold red]SECURITY EVENTS[/]", border_style="red")
    
    # ==========================================================================
    # 面板渲染 - 进化视图
    # ==========================================================================
    
    def _panel_evolution_status(self, evolution_data: dict) -> Panel:
        """渲染进化状态面板"""
        state = evolution_data.get("state", {})
        motivation = evolution_data.get("motivation", "UNKNOWN")
        
        # 动机颜色
        mot_colors = {
            "SURVIVE": "red",
            "HEAL": "magenta",
            "EXPLORE": "cyan",
            "GROW": "green"
        }
        mot_color = mot_colors.get(motivation, "white")
        
        table = Table.grid(expand=True)
        table.add_column(style="cyan")
        table.add_column(justify="right")
        
        table.add_row("Motivation", f"[{mot_color}]{motivation}[/]")
        table.add_row("EU Balance", f"[yellow]{state.get('eu_balance', 0):.2f}[/]")
        table.add_row("Failed Tasks", f"[red]{state.get('failed_tasks_count', 0)}[/]")
        
        return Panel(table, title="[bold green]EVOLUTION STATUS[/]", border_style="green")
    
    def _panel_evolution_metrics(self) -> Panel:
        """渲染进化指标面板"""
        # 获取进化指标
        try:
            from pathlib import Path
            archetypes_dir = Path("nucleus/Z-Spore/archetypes")
            adr_dir = Path("docs/90-internal/governance/adr")
            
            archetype_count = sum(1 for p in archetypes_dir.rglob("*") if p.is_file()) if archetypes_dir.exists() else 0
            adr_count = sum(1 for p in adr_dir.glob("*.md")) if adr_dir.exists() else 0
        except Exception:
            archetype_count = 0
            adr_count = 0
        
        table = Table.grid(expand=True)
        table.add_column(style="cyan")
        table.add_column(justify="right")
        
        table.add_row("Archetypes", f"[cyan]{archetype_count}[/]")
        table.add_row("ADRs", f"[cyan]{adr_count}[/]")
        table.add_row("Evolution Gen", "[dim]N/A[/]")  # 需要更多数据
        
        return Panel(table, title="[bold green]EVOLUTION METRICS[/]", border_style="green")
    
    # ==========================================================================
    # 布局构建
    # ==========================================================================
    
    def _build_overview_layout(self, data: dict) -> Layout:
        """构建概览视图布局"""
        layout = Layout()
        layout.split(
            Layout(name="header", size=3),
            Layout(name="body"),
        )
        layout["body"].split_row(
            Layout(name="left", ratio=1),
            Layout(name="center", ratio=2),
            Layout(name="right", ratio=1),
        )
        layout["left"].split(
            Layout(name="vitals"),
            Layout(name="economy"),
            Layout(name="federation"),
        )
        layout["center"].split(
            Layout(name="extensions"),
            Layout(name="tasks"),
        )
        layout["right"].split(
            Layout(name="logs"),
        )
        
        # 更新内容
        status_data = data.get("status", {})
        immunity_data = data.get("immunity", {})
        eu_data = data.get("economy", {})
        
        layout["header"].update(self._panel_header())
        layout["vitals"].update(self._panel_vitals(status_data, immunity_data))
        layout["economy"].update(self._panel_economy(eu_data))
        layout["federation"].update(self._panel_federation())
        layout["extensions"].update(self._panel_extensions())
        layout["tasks"].update(self._panel_tasks())
        layout["logs"].update(self._panel_logs())
        
        return layout
    
    def _build_extensions_layout(self, data: dict) -> Layout:
        """构建扩展视图布局"""
        layout = Layout()
        layout.split(
            Layout(name="header", size=3),
            Layout(name="main"),
        )
        layout["main"].split_row(
            Layout(name="details", ratio=3),
            Layout(name="sidebar", ratio=1),
        )
        layout["sidebar"].split(
            Layout(name="sources"),
            Layout(name="help"),
        )
        
        layout["header"].update(self._panel_header())
        layout["details"].update(self._panel_extension_details())
        layout["sources"].update(self._panel_extension_sources())
        layout["help"].update(Panel(
            "[dim]Commands:[/]\n"
            "  bos ext list\n"
            "  bos ext install <id>\n"
            "  bos ext update all\n"
            "  bos ext remove <id>",
            title="[bold cyan]QUICK HELP[/]",
            border_style="cyan"
        ))
        
        return layout
    
    def _build_federation_layout(self, data: dict) -> Layout:
        """构建联邦视图布局"""
        layout = Layout()
        layout.split(
            Layout(name="header", size=3),
            Layout(name="main"),
        )
        layout["main"].split_row(
            Layout(name="nodes", ratio=3),
            Layout(name="stats", ratio=1),
        )
        
        layout["header"].update(self._panel_header())
        layout["nodes"].update(self._panel_federation_nodes())
        layout["stats"].update(self._panel_federation_stats())
        
        return layout
    
    def _build_economy_layout(self, data: dict) -> Layout:
        """构建经济视图布局"""
        layout = Layout()
        layout.split(
            Layout(name="header", size=3),
            Layout(name="main"),
        )
        layout["main"].split_row(
            Layout(name="details", ratio=1),
            Layout(name="history", ratio=2),
        )
        
        eu_data = data.get("economy", {})
        
        layout["header"].update(self._panel_header())
        layout["details"].update(self._panel_economy_details(eu_data))
        layout["history"].update(self._panel_economy_history())
        
        return layout
    
    def _build_security_layout(self, data: dict) -> Layout:
        """构建安全视图布局"""
        layout = Layout()
        layout.split(
            Layout(name="header", size=3),
            Layout(name="main"),
        )
        layout["main"].split_row(
            Layout(name="status", ratio=1),
            Layout(name="events", ratio=2),
        )
        
        immunity_data = data.get("immunity", {})
        
        layout["header"].update(self._panel_header())
        layout["status"].update(self._panel_security_status(immunity_data))
        layout["events"].update(self._panel_security_events())
        
        return layout
    
    def _build_evolution_layout(self, data: dict) -> Layout:
        """构建进化视图布局"""
        layout = Layout()
        layout.split(
            Layout(name="header", size=3),
            Layout(name="main"),
        )
        layout["main"].split_row(
            Layout(name="status", ratio=1),
            Layout(name="metrics", ratio=1),
        )
        
        evolution_data = data.get("evolution", {})
        
        layout["header"].update(self._panel_header())
        layout["status"].update(self._panel_evolution_status(evolution_data))
        layout["metrics"].update(self._panel_evolution_metrics())
        
        return layout
    
    def build_layout(self) -> Layout:
        """根据当前视图构建布局"""
        # 获取数据
        data = {
            "status": self._fetch_system_status(),
            "economy": self._fetch_economy_data(),
            "immunity": self._fetch_immunity_data(),
            "federation": self._fetch_federation_data(),
            "evolution": self._fetch_evolution_data(),
        }
        self._last_data = data
        self._refresh_count += 1
        
        # 根据当前视图选择布局
        builders = {
            "overview": self._build_overview_layout,
            "extensions": self._build_extensions_layout,
            "federation": self._build_federation_layout,
            "economy": self._build_economy_layout,
            "security": self._build_security_layout,
            "evolution": self._build_evolution_layout,
        }
        
        builder = builders.get(self._current_view, self._build_overview_layout)
        return builder(data)
    
    def switch_view(self, direction: int) -> None:
        """切换视图"""
        self._view_index = (self._view_index + direction) % len(self.VIEWS)
        self._current_view = self.VIEWS[self._view_index]
    
    def set_view(self, view_name: str) -> bool:
        """设置特定视图"""
        if view_name in self.VIEWS:
            self._current_view = view_name
            self._view_index = self.VIEWS.index(view_name)
            return True
        return False


def run_dashboard_v2(view: str | None = None, interval: float = 2.0) -> None:
    """运行 Dashboard v2.0"""
    import sys
    import tty
    import termios
    import select
    
    db = DashboardV2()
    
    # 设置初始视图
    if view and not db.set_view(view):
        print(f"Unknown view: {view}")
        print(f"Available views: {', '.join(DashboardV2.VIEWS)}")
        return
    
    print("[cyan]Starting B-OS Dashboard v2.0...[/]")
    print("[dim]Press 1-6 to switch views, q to quit[/]")
    
    # 保存终端设置
    old_settings = None
    try:
        fd = sys.stdin.fileno()
        old_settings = termios.tcgetattr(fd)
        tty.setcbreak(fd)
    except (ImportError, OSError, AttributeError):
        pass  # 非 Unix 系统或无法设置
    
    try:
        with Live(db.build_layout(), refresh_per_second=2, screen=True) as live:
            running = True
            while running:
                # 更新显示
                live.update(db.build_layout())
                
                # 检查键盘输入（非阻塞）
                try:
                    if old_settings and select.select([sys.stdin], [], [], 0)[0]:
                        char = sys.stdin.read(1)
                        if char == 'q':
                            running = False
                        elif char == '1':
                            db.set_view("overview")
                        elif char == '2':
                            db.set_view("extensions")
                        elif char == '3':
                            db.set_view("federation")
                        elif char == '4':
                            db.set_view("economy")
                        elif char == '5':
                            db.set_view("security")
                        elif char == '6':
                            db.set_view("evolution")
                        elif char == 'n':  # next
                            db.switch_view(1)
                        elif char == 'p':  # previous
                            db.switch_view(-1)
                except (ImportError, OSError):
                    pass  # 无法读取输入
                
                time.sleep(interval)
                
    except KeyboardInterrupt:
        pass
    finally:
        # 恢复终端设置
        if old_settings:
            try:
                termios.tcsetattr(sys.stdin.fileno(), termios.TCSADRAIN, old_settings)
            except (OSError, AttributeError):
                pass
        print("\n[yellow]Dashboard stopped.[/]")


if __name__ == "__main__":
    run_dashboard_v2()
