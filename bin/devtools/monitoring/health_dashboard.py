from __future__ import annotations

"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for health_dashboard.py'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Health Dashboard ≡ Dashboard
# 内涵 ≝ {Health, Dashboard}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, HealthDashboard)}
# 功能 ⊢ {Health_Dashboard, Init_Health, Validate_Dashboard}
# =============================================================================
# ---------------------------------------------------------------------------
# Early --help handling (before heavy TUI imports so it works without deps)
# ---------------------------------------------------------------------------
import argparse as _argparse
import sys as _sys

from nucleus.Z_Microkernel.organs.paths import ProjectPaths

if "--help" in _sys.argv or "-h" in _sys.argv:
    _p = _argparse.ArgumentParser(
        description=(
            "SharedBrain B-OS Holographic Dashboard — live TUI showing metabolism, "
            "immune log, and neural traces."
        ),
        formatter_class=_argparse.RawDescriptionHelpFormatter,
        epilog="""
Requires: textual, plotext, psutil  (pip install textual plotext psutil)

The dashboard reads from three SQLite databases (using ProjectPaths):
  - data/db/organs/economy/metabolic.db      (EU balance & metabolism)
  - data/db/organs/immunity/audit_log.db     (immune / threat events)
  - data/db/organs/memory/traces.db          (neural trace stream)

Examples:
  python bin/devtools/health_dashboard.py
  python bin/devtools/health_dashboard.py --db-path /Volumes/Model/Workspace/SharedBrain
  BOS_ROOT=/custom/path python bin/devtools/health_dashboard.py
""",
    )
    _p.add_argument(
        "--db-path",
        default=None,
        metavar="PATH",
        help=(
            "Override the BOS root path used to locate organ databases "
            "(default: $BOS_ROOT env var, then current working directory)"
        ),
    )
    _p.parse_args()  # triggers help + exit

# ---------------------------------------------------------------------------
# Heavy TUI imports (only reached when not --help)
# ---------------------------------------------------------------------------
import os
import sqlite3
import time
from datetime import datetime

import plotext as plt
import psutil
from textual.app import App, ComposeResult
from textual.containers import Horizontal, Vertical
from textual.widgets import Footer, Header, Label, Log, Static


class Plot(Static):
    """一个简单的绘图组件，包装 plotext"""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.data_points = []

    def update_plot(self, new_val: float):
        self.data_points.append(new_val)
        if len(self.data_points) > 50:
            self.data_points.pop(0)

        plt.clf()
        plt.theme("dark")
        plt.plot(self.data_points, color="yellow")
        plt.title("EU Consumption Trend")
        # 强制设置输出尺寸以匹配组件
        plt.plotsize(self.size.width - 4, self.size.height - 4)
        self.update(plt.build())


class BOSDashboard(App):
    """
    SharedBrain B-OS 全息生命体征面板 (TUI v2)。
    """

    TITLE = "SharedBrain B-OS: Holographic Dashboard"
    CSS = """
    Screen {
        background: #0a0a0a;
    }
    #sidebar {
        width: 30;
        background: #1a1a1a;
        border-right: solid #333;
        padding: 1;
    }
    #main-content {
        padding: 1;
    }
    .panel {
        border: solid #444;
        background: #111;
        margin-bottom: 1;
        padding: 1;
    }
    .title {
        color: #00ff00;
        text-style: bold;
    }
    #eu-plot {
        height: 15;
        color: #ffff00;
    }
    #immune-log, #trace-stream {
        height: 1fr;
        font-size: 80%;
    }
    """

    def compose(self) -> ComposeResult:
        yield Header()
        with Horizontal():
            with Vertical(id="sidebar"):
                yield Label("SYSTEM STATUS", classes="title")
                yield Label("Node: [LOCALHOST]", id="node-info")
                yield Label("Uptime: 0s", id="uptime-info")
                yield Static("", classes="panel", id="cpu-mem-info")
                yield Static("🔋 ENERGY BAL", classes="title")
                yield Label("0.00 EU", id="eu-balance-label")
            with Vertical(id="main-content"):
                yield Static("⚡ METABOLISM CHART", classes="title")
                yield Plot(id="eu-plot", classes="panel")

                with Horizontal():
                    with Vertical():
                        yield Static("🛡️ IMMUNE LOG", classes="title")
                        yield Log(id="immune-log", classes="panel")
                    with Vertical():
                        yield Static("🧠 NEURAL TRACES", classes="title")
                        yield Log(id="trace-stream", classes="panel")
        yield Footer()

    def on_mount(self) -> None:
        self.start_time = time.time()
        self.last_immune_id = 0
        self.last_trace_id = 0
        self.set_interval(1.0, self.update_stats)
        self.set_interval(2.0, self.refresh_data)

    def update_stats(self) -> None:
        uptime = int(time.time() - self.start_time)
        self.query_one("#uptime-info").update(f"Uptime: {uptime}s")
        cpu = psutil.cpu_percent()
        mem = psutil.virtual_memory().percent
        self.query_one("#cpu-mem-info").update(f"CPU: {cpu}%\nMEM: {mem}%")

    def refresh_data(self) -> None:
        root = os.environ.get("BOS_ROOT", ".")

        # 1. 刷新 EU 与 绘图
        try:
            db_path = os.path.join(root, str(ProjectPaths.get_db_path("economy", "metabolic.db")))
            if os.path.exists(db_path):
                conn = sqlite3.connect(db_path)
                row = conn.execute(
                    "SELECT balance_after, amount FROM eu_ledger ORDER BY id DESC LIMIT 1"
                ).fetchone()
                if row:
                    self.query_one("#eu-balance-label").update(f"{row[0]:.2f} EU")
                    # 更新折线图（使用消耗增量）
                    self.query_one("#eu-plot").update_plot(abs(row[1]))
                conn.close()
        except (sqlite3.Error, OSError):
            self.query_one("#eu-balance-label").update("[red]⚠ DB Error[/]")

        # 2. 刷新免疫日志 (增量)
        try:
            db_path = os.path.join(root, str(ProjectPaths.get_db_path("immunity", "audit_log.db")))
            if os.path.exists(db_path):
                conn = sqlite3.connect(db_path)
                rows = conn.execute(
                    "SELECT id, timestamp, agent_id, event, threat_level FROM audit_logs WHERE id > ? ORDER BY id ASC",
                    (self.last_immune_id,),
                ).fetchall()
                log_widget = self.query_one("#immune-log")
                for row in rows:
                    t = datetime.fromtimestamp(row[1]).strftime("%H:%M:%S")
                    color = "red" if row[4] >= 4 else "yellow" if row[4] >= 3 else "white"
                    log_widget.write(f"[{t}] [bold {color}]TL{row[4]}[/] {row[2]} -> {row[3]}")
                    self.last_immune_id = row[0]
                conn.close()
        except (sqlite3.Error, OSError):
            self.query_one("#immune-log").write("[red]⚠ DB connection failed[/]")
            self.query_one("#immune-log").write("[dim]Check: data/db/immunity/audit_log.db[/]")

        # 3. 刷新 Trace 流 (增量)
        try:
            db_path = os.path.join(root, str(ProjectPaths.get_db_path("memory", "traces.db")))
            if os.path.exists(db_path):
                conn = sqlite3.connect(db_path)
                rows = conn.execute(
                    "SELECT id, timestamp, uri, duration_ms, status FROM neural_traces WHERE id > ? ORDER BY id ASC",
                    (self.last_trace_id,),
                ).fetchall()
                trace_widget = self.query_one("#trace-stream")
                for row in rows:
                    t = datetime.fromtimestamp(row[1]).strftime("%H:%M:%S")
                    status_icon = "✅" if row[4] == "success" else "❌"
                    trace_widget.write(f"[{t}] {status_icon} {row[2]} ({row[3]:.1f}ms)")
                    self.last_trace_id = row[0]
                conn.close()
        except (sqlite3.Error, OSError):
            self.query_one("#trace-stream").write("[red]⚠ DB connection failed[/]")
            self.query_one("#trace-stream").write("[dim]Check: data/db/memory/traces.db[/]")


def main(argv=None):
    """CLI entry point for the BOSDashboard TUI."""
    import argparse

    parser = argparse.ArgumentParser(
        description=(
            "SharedBrain B-OS Holographic Dashboard — live TUI showing metabolism, "
            "immune log, and neural traces."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Requires the 'textual', 'plotext', and 'psutil' packages.

The dashboard reads from three SQLite databases relative to $BOS_ROOT:
  - data/db/organs/economy/metabolic.db       (EU balance & metabolism)
  - data/db/organs/immunity/audit_log.db      (immune / threat events)
  - data/db/organs/memory/traces.db           (neural trace stream)

Examples:
  python bin/devtools/health_dashboard.py
  python bin/devtools/health_dashboard.py --db-path /Volumes/Model/Workspace/SharedBrain
  BOS_ROOT=/custom/path python bin/devtools/health_dashboard.py
""",
    )
    parser.add_argument(
        "--db-path",
        default=None,
        metavar="PATH",
        help=(
            "Override the BOS root path used to locate organ databases "
            "(default: $BOS_ROOT env var, then current working directory)"
        ),
    )
    args = parser.parse_args(argv)

    if args.db_path:
        os.environ["BOS_ROOT"] = args.db_path

    app = BOSDashboard()
    app.run()


if __name__ == "__main__":
    main()
