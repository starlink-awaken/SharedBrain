"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Dashboard Tui ≡ Dashboard
# 内涵 ≝ {Dashboard, Tui}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, DashboardTui)}
# 功能 ⊢ {Dashboard_Tui, Init_Dashboard, Validate_Tui}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: infrastructure
# status: active
# ---
# Type: Infrastructure
# Status: ACTIVE
# Layer: L1
# Domain: Nucleus
"""
B-OS Dashboard TUI - 终端实时监控面板

使用 rich 库提供的终端 UI 实时显示系统状态。
零依赖外部服务，直接访问数据库获取实时数据。
"""

import sqlite3
import time
from datetime import datetime
from pathlib import Path

from rich.align import Align
from rich.console import Console
from rich.layout import Layout
from rich.live import Live
from rich.panel import Panel
from rich.table import Table

console = Console()

# 数据库路径
DB_REGISTRY = Path("nucleus/Z-Microkernel/data/synapse_registry.db")
DB_TASKS = Path("data/db/organs/execution/tasks.db")


def get_db_stats() -> dict:
    """获取数据库统计"""
    stats = {
        "workers": {"online": 0, "offline": 0, "total": 0},
        "tasks": {"pending": 0, "dispatched": 0, "completed": 0, "failed": 0},
        "visions": {"total": 0, "pending": 0, "decomposed": 0},
    }

    try:
        if DB_REGISTRY.exists():
            conn = sqlite3.connect(f"file:{DB_REGISTRY}?mode=ro", uri=True, timeout=2.0)
            cursor = conn.cursor()
            cursor.execute("SELECT status, COUNT(*) FROM synapses GROUP BY status")
            for row in cursor.fetchall():
                status, count = row[0], row[1]
                stats["workers"]["total"] += count
                if status.lower() == "healthy":
                    stats["workers"]["online"] = count
                else:
                    stats["workers"]["offline"] += count
            conn.close()
    except sqlite3.Error:
        pass

    try:
        if DB_TASKS.exists():
            conn = sqlite3.connect(f"file:{DB_TASKS}?mode=ro", uri=True, timeout=2.0)
            cursor = conn.cursor()

            cursor.execute("SELECT status, COUNT(*) FROM tasks GROUP BY status")
            for row in cursor.fetchall():
                status, count = row[0], row[1]
                status_lower = status.lower() if status else "unknown"
                if status_lower in stats["tasks"]:
                    stats["tasks"][status_lower] = count

            cursor.execute("SELECT status, COUNT(*) FROM visions GROUP BY status")
            for row in cursor.fetchall():
                status, count = row[0], row[1]
                stats["visions"]["total"] += count
                if status == "PENDING":
                    stats["visions"]["pending"] = count
                elif status == "DECOMPOSED":
                    stats["visions"]["decomposed"] = count

            conn.close()
    except sqlite3.Error:
        pass

    return stats


def get_workers(limit: int = 8) -> list:
    """获取 Workers 列表"""
    workers = []
    try:
        if DB_REGISTRY.exists():
            conn = sqlite3.connect(f"file:{DB_REGISTRY}?mode=ro", uri=True, timeout=2.0)
            cursor = conn.cursor()
            cursor.execute(
                "SELECT synapse_id, cost_class, status, last_heartbeat FROM synapses ORDER BY last_heartbeat DESC LIMIT ?",
                (limit,),
            )
            for row in cursor.fetchall():
                workers.append(
                    {
                        "id": row[0],
                        "persona": row[1] or "Unknown",
                        "status": row[2] or "UNKNOWN",
                        "last_seen": row[3] or 0,
                    }
                )
            conn.close()
    except sqlite3.Error:
        pass
    return workers


def get_tasks(limit: int = 10) -> list:
    """获取 Tasks 列表"""
    tasks = []
    try:
        if DB_TASKS.exists():
            conn = sqlite3.connect(f"file:{DB_TASKS}?mode=ro", uri=True, timeout=2.0)
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id, summary, status, assigned_worker, created_at FROM tasks ORDER BY created_at DESC LIMIT ?",
                (limit,),
            )
            for row in cursor.fetchall():
                tasks.append(
                    {
                        "id": row[0] or "",
                        "summary": row[1] or "No description",
                        "status": row[2] or "UNKNOWN",
                        "assigned_to": row[3] or "Unassigned",
                        "created_at": row[4] or 0,
                    }
                )
            conn.close()
    except sqlite3.Error:
        pass
    return tasks


def format_time(timestamp: float) -> str:
    """格式化时间戳"""
    if not timestamp:
        return "-"
    diff = time.time() - timestamp
    if diff < 60:
        return f"{int(diff)}s ago"
    if diff < 3600:
        return f"{int(diff / 60)}m ago"
    return datetime.fromtimestamp(timestamp).strftime("%H:%M:%S")


def status_color(status: str) -> str:
    """获取状态颜色"""
    status = status.upper()
    colors = {
        "ONLINE": "[green]",
        "OFFLINE": "[red]",
        "PENDING": "[yellow]",
        "DISPATCHED": "[blue]",
        "COMPLETED": "[green]",
        "FAILED": "[red]",
        "DECOMPOSED": "[cyan]",
        "UNKNOWN": "[dim]",
    }
    return colors.get(status, "[white]")


def create_stats_panel(stats: dict) -> Panel:
    """创建统计面板"""
    w = stats["workers"]
    t = stats["tasks"]
    v = stats["visions"]

    stats_text = f"""
[bold cyan]Workers:[/bold cyan] {w["online"]} online / {w["total"]} total
[bold cyan]Tasks:[/bold cyan] {t["pending"]} pending | {t["dispatched"]} dispatched | {t["completed"]} completed
[bold cyan]Visions:[/bold cyan] {v["total"]} total ({v["decomposed"]} decomposed)
"""
    return Panel(
        Align.center(stats_text, vertical="middle"),
        title="[bold]B-OS System Stats[/bold]",
        border_style="bright_blue",
        padding=(1, 2),
    )


def create_workers_table(workers: list) -> Panel:
    """创建 Workers 表格"""
    table = Table(show_header=True, header_style="bold magenta", box=None)
    table.add_column("Worker ID", style="cyan", width=20)
    table.add_column("Persona", style="white", width=25)
    table.add_column("Status", width=12)
    table.add_column("Last Seen", style="dim", width=12)

    for w in workers:
        status_col = f"{status_color(w['status'])}{w['status']}[/]"
        table.add_row(
            w["id"][:20] + "..." if len(w["id"]) > 20 else w["id"],
            w["persona"][:25] + "..." if len(w["persona"]) > 25 else w["persona"],
            status_col,
            format_time(w["last_seen"]),
        )

    return Panel(
        table,
        title="[bold]Active Workers[/bold]",
        border_style="bright_magenta",
    )


def create_tasks_table(tasks: list) -> Panel:
    """创建 Tasks 表格"""
    table = Table(show_header=True, header_style="bold yellow", box=None)
    table.add_column("Task ID", style="cyan", width=16)
    table.add_column("Summary", style="white", width=40)
    table.add_column("Status", width=12)
    table.add_column("Assigned", style="dim", width=15)

    for t in tasks:
        status_col = f"{status_color(t['status'])}{t['status']}[/]"
        summary = t["summary"][:40] + "..." if len(t["summary"]) > 40 else t["summary"]
        assigned = t["assigned_to"][:15] + "..." if len(t["assigned_to"]) > 15 else t["assigned_to"]

        table.add_row(
            t["id"][:16] + "..." if len(t["id"]) > 16 else t["id"],
            summary,
            status_col,
            assigned,
        )

    return Panel(
        table,
        title="[bold]Recent Tasks[/bold]",
        border_style="bright_yellow",
    )


def create_header() -> Panel:
    """创建头部"""
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    header = f"[bold cyan]B-OS Dashboard TUI[/bold cyan] [dim]Last update: {now}[/dim]"
    return Panel(
        Align.center(header),
        style="on #0f1419",
        border_style="bright_cyan",
    )


def create_layout() -> Layout:
    """创建布局"""
    layout = Layout()
    layout.split_column(
        Layout(name="header", size=3),
        Layout(name="stats", size=7),
        Layout(name="main", ratio=1),
    )
    layout["main"].split_row(
        Layout(name="workers"),
        Layout(name="tasks"),
    )
    return layout


def update_layout(layout: Layout):
    """更新布局内容"""
    stats = get_db_stats()
    workers = get_workers(10)
    tasks = get_tasks(15)

    layout["header"].update(create_header())
    layout["stats"].update(create_stats_panel(stats))
    layout["workers"].update(create_workers_table(workers))
    layout["tasks"].update(create_tasks_table(tasks))


def main():
    """主函数 - 实时刷新 TUI"""
    layout = create_layout()

    try:
        with Live(layout, console=console, refresh_per_second=1, screen=True):
            while True:
                update_layout(layout)
                time.sleep(2)  # 2秒刷新间隔
    except KeyboardInterrupt:
        console.print("\n[bold green]Dashboard stopped. Goodbye![/bold green]")


if __name__ == "__main__":
    console.print("[bold cyan]Starting B-OS Dashboard TUI...[/bold cyan]")
    console.print("[dim]Press Ctrl+C to exit[/dim]\n")
    main()
