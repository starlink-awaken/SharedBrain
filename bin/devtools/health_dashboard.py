from textual.app import App, ComposeResult
from textual.widgets import Header, Footer, Static, DataTable, Log, Label
from textual.containers import Container, Horizontal, Vertical
from textual.reactive import reactive
import psutil
import os
import time
import sqlite3
from datetime import datetime

class BOSDashboard(App):
    """
    SharedBrain B-OS 全息生命体征面板 (TUI)。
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
    #eu-stat {
        height: 5;
        color: #ffff00;
    }
    #immune-log {
        height: 1fr;
    }
    #trace-stream {
        height: 1fr;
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
            with Vertical(id="main-content"):
                yield Static("⚡ ENERGY METABOLISM (EU)", classes="title")
                yield Static("Current Balance: Loading...", id="eu-stat", classes="panel")
                yield Static("🛡️ IMMUNE DEFENSE MONITOR", classes="title")
                yield Log(id="immune-log", classes="panel")
                yield Static("🧠 NEURAL TRACE STREAM", classes="title")
                yield Log(id="trace-stream", classes="panel")
        yield Footer()

    def on_mount(self) -> None:
        """应用启动时启动定时器"""
        self.start_time = time.time()
        self.set_interval(1.0, self.update_stats)
        self.set_interval(2.0, self.refresh_data)

    def update_stats(self) -> None:
        """更新系统级指标"""
        uptime = int(time.time() - self.start_time)
        self.query_one("#uptime-info").update(f"Uptime: {uptime}s")
        
        cpu = psutil.cpu_percent()
        mem = psutil.virtual_memory().percent
        self.query_one("#cpu-mem-info").update(f"CPU: {cpu}%\nMEM: {mem}%")

    def refresh_data(self) -> None:
        """从数据库刷新业务数据"""
        root = os.environ.get("BOS_ROOT", ".")
        
        # 1. 刷新 EU 余额
        try:
            db_path = os.path.join(root, "organs/D-Economy/data/ACT-metabolic.db")
            if os.path.exists(db_path):
                conn = sqlite3.connect(db_path)
                cursor = conn.execute("SELECT balance_after FROM eu_ledger ORDER BY id DESC LIMIT 1")
                row = cursor.fetchone()
                if row:
                    self.query_one("#eu-stat").update(f"Current Balance: {row[0]:.2f} EU")
                conn.close()
        except Exception as e:
            self.query_one("#eu-stat").update(f"EU Error: {str(e)}")

        # 2. 刷新免疫日志
        try:
            db_path = os.path.join(root, "organs/D-Immunity/data/audit_log.db")
            if os.path.exists(db_path):
                conn = sqlite3.connect(db_path)
                # 只获取最新的 5 条
                rows = conn.execute("SELECT timestamp, agent_id, event, threat_level FROM audit_logs ORDER BY id DESC LIMIT 5").fetchall()
                log_widget = self.query_one("#immune-log")
                # 为简化，每次清空并重新添加（实际应增量）
                # log_widget.clear() 
                for row in reversed(rows):
                    t = datetime.fromtimestamp(row[0]).strftime("%H:%M:%S")
                    log_widget.write(f"[{t}] TL{row[3]} | {row[1]} -> {row[2]}")
                conn.close()
        except Exception:
            pass

if __name__ == "__main__":
    app = BOSDashboard()
    app.run()
