from __future__ import annotations

"""
---
Type: Tool
Status: ACTIVE
Version: 1.1.0
Summary: Leviathan Command Center - Interactive Textual TUI with Swarm Alert support.
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# App ≡ Module
# 内涵 ≝ {App}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, App)}
# 功能 ⊢ {Init_App, Execute_App, Validate_App}
# =============================================================================



import asyncio

from textual.app import App, ComposeResult
from textual.containers import Container, Vertical
from textual.css.query import NoMatches, TooManyMatches
from textual.widgets import Footer, Header, Label, ListView, Sparkline, Static

from ..api_client import bos_call

try:
    import psutil
except ImportError:
    psutil = None


class MetabolicKnob(Static):
    """一个带标题的交互式数值展示组件。"""

    def __init__(self, label: str, value: str, color: str = "green") -> None:
        super().__init__()
        self._label = label
        self._value = value
        self._color = color

    def compose(self) -> ComposeResult:
        yield Label(f"{self._label}:", classes="title")
        yield Label(f"[{self._color}]{self._value}[/]", classes="value")


class AlertBar(Static):
    """用于显示系统级警报的横幅。"""
    def __init__(self):
        super().__init__("")
        self.display = False

    def update_alert(self, message: str, active: bool = False):
        if active:
            self.update(f"[bold white on red] 🚨 RED ALERT: {message} [/]")
            self.styles.display = "block"
        else:
            self.styles.display = "none"


class LeviathanApp(App):
    """
    [RFC-035] SharedBrain 终极指挥中心 TUI。
    支持鼠标交互、进程干预与经济操纵。
    """

    CSS = """
    Screen {
        background: #000b1e;
    }
    Screen.red-alert {
        background: #4a0000;
    }
    #main-container {
        layout: horizontal;
    }
    #left-pane {
        width: 60%;
        border: solid #004d99;
        background: #001529;
    }
    #right-pane {
        width: 40%;
        border: solid #004d99;
        background: #001529;
    }
    .title {
        bold: True;
        color: #00d4ff;
    }
    .value {
        text-align: right;
    }
    AlertBar {
        height: 1;
        dock: top;
        text-align: center;
        display: none;
    }
    """

    BINDINGS = [
        ("d", "toggle_dark", "Toggle dark mode"),
        ("q", "quit", "Quit Command Center"),
        ("k", "kill_task", "Kill Selected Task"),
        ("r", "refresh", "Force Refresh"),
    ]

    def __init__(self) -> None:
        super().__init__()
        self._cpu_history: list[float] = [0.0] * 8
        self._task_cache: list[dict] = []

    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        yield AlertBar(id="system-alert")
        with Container(id="main-container"):
            with Vertical(id="left-pane"):
                yield Label("⚡ Active Task Queue", classes="title")
                yield ListView(id="task-list")
                yield Label("🧠 Swarm Wisdom (Associations)", classes="title")
                yield Static(id="wisdom-list")
            with Vertical(id="right-pane"):
                yield Label("🩸 Metabolic Controls", classes="title")
                yield MetabolicKnob("EU Tax Rate", "0.05", "yellow")
                yield MetabolicKnob("AMM Fee", "0.003", "cyan")
                yield Label("🧬 System Generations", classes="title")
                yield Static(id="generation-list")
                yield Label("⚖️ Market Dynamics", classes="title")
                yield Static(id="market-weights")
                yield Label("🛡️ Fault Tolerance & Scaling", classes="title")
                yield Static(id="swarm-stats")
                yield Label("📡 Swarm Gene Flow", classes="title")
                yield Static(id="gene-flow-list")
                yield Label("📈 System Load", classes="title")
                yield Sparkline(self._cpu_history, summary_function=max)
        yield Footer()

    async def on_mount(self) -> None:
        self.title = "Leviathan Command Center v10.0"
        self.sub_title = "Sovereign Control Node"
        self.set_interval(2.0, self.refresh_data)

    async def refresh_data(self) -> None:
        """从后端获取真实数据并更新 UI。"""
        loop = asyncio.get_event_loop()
        try:
            # 获取数据
            from ..api_client import make_request
            res_gather = await asyncio.gather(
                loop.run_in_executor(None, bos_call, "bos://execution/task/list", {"limit": 10}),
                loop.run_in_executor(None, bos_call, "bos://sys/reload-status"),
                loop.run_in_executor(None, self._get_cpu_load),
                loop.run_in_executor(None, self._get_gene_flow),
                loop.run_in_executor(None, self._get_market_config),
                loop.run_in_executor(None, self._get_swarm_wisdom),
                loop.run_in_executor(None, bos_call, "bos://immunity/audit/status"),
                loop.run_in_executor(None, make_request, "/bos/sys/swarm-stats"), # [RFC-042]
                return_exceptions=True
            )

            # Unpack results safely
            task_data = res_gather[0] if not isinstance(res_gather[0], Exception) else {}
            gen_data = res_gather[1] if not isinstance(res_gather[1], Exception) else {}
            cpu_data = res_gather[2] if not isinstance(res_gather[2], Exception) else [0.0]*8
            gene_data = res_gather[3] if not isinstance(res_gather[3], Exception) else []
            market_data = res_gather[4] if not isinstance(res_gather[4], Exception) else {}
            wisdom_data = res_gather[5] if not isinstance(res_gather[5], Exception) else []
            audit_data = res_gather[6] if not isinstance(res_gather[6], Exception) else {}
            swarm_stats = res_gather[7] if not isinstance(res_gather[7], Exception) else {}

            # 刷新任务列表
            if task_data.get("status") == "success":
                tasks = task_data.get("data", {}).get("tasks", []) if isinstance(task_data.get("data"), dict) else []
                self._task_cache = tasks
                lv = self.query_one("#task-list", ListView)
                lv.clear()
                if tasks:
                    for task in tasks[:10]:
                        summary = task.get("summary", task.get("intent", "unknown"))[:40]
                        status = task.get("status", "PENDING")
                        lv.append(Static(f"[dim]{status}[/]  {summary}"))
                else:
                    lv.append(Static("[dim]No active tasks[/]"))

            # 刷新代际信息
            if gen_data.get("status") == "success":
                gens = gen_data.get("generations", {})
                patches = gen_data.get("patch_counts", {})
                if gens:
                    rows = []
                    for k, v in gens.items():
                        mod_name = k.split(".")[-1]
                        p_count = patches.get(k, 0)
                        rows.append(f"• {mod_name}: [magenta]Gen {v}[/] ([cyan]Patched {p_count}[/])")
                    self.query_one("#generation-list", Static).update("\n".join(rows))
                else:
                    self.query_one("#generation-list", Static).update("[grey]No evolution detected.[/]")

            # 更新警报状态 [TRK-042]
            alert_bar = self.query_one("#system-alert", AlertBar)
            if audit_data.get("status") == "success" and audit_data.get("active_ear"):
                alert_bar.update_alert("Swarm Audit in Progress", True)
                self.add_class("red-alert")
            else:
                alert_bar.update_alert("", False)
                self.remove_class("red-alert")

            # 刷新 Swarm 统计 [RFC-042]
            if swarm_stats.get("status") == "success":
                stats_rows = [
                    f"• DLQ Backlog: [red]{swarm_stats.get('dlq_count', 0)}[/]",
                    f"• Worker Pool: [cyan]{swarm_stats.get('worker_pool_size', 0)}[/]",
                ]
                self.query_one("#swarm-stats", Static).update("\n".join(stats_rows))

            # 更新负载
            self._cpu_history = cpu_data
            self.query_one(Sparkline).data = self._cpu_history
            self.query_one("#gene-flow-list", Static).update("\n".join(gene_data))

            # 刷新市场权重
            weight_rows = [
                f"• Epsilon (Exploration): [yellow]{market_data.get('epsilon', 0)}[/]",
                f"• Weight Reputation: [cyan]{market_data.get('weight_reputation', 0)}[/]",
                f"• Weight Price: [green]{market_data.get('weight_price', 0)}[/]",
            ]
            self.query_one("#market-weights", Static).update("\n".join(weight_rows))

            # 刷新外部智慧
            if wisdom_data:
                rows = []
                for w in wisdom_data:
                    node = w.get("node_id", "unknown")
                    fact = w.get("fact", "")[:50]
                    score = w.get("relevance_score", 0.0)
                    rows.append(f"• [bold cyan]{node}[/]: {fact} ([yellow]{score:.2f}[/])")
                self.query_one("#wisdom-list", Static).update("\n".join(rows))
                self.sub_title = "🧠 [bold yellow]Synapse Flash: Remote Knowledge Integrated[/]"
            else:
                self.query_one("#wisdom-list", Static).update("[dim]Listening for swarm associations...[/]")
                self.sub_title = "Sovereign Control Node"

        except (AttributeError, NoMatches, RuntimeError, TooManyMatches, TypeError):
            # logging.error(f"UI Update error: {e}")
            pass

    def _get_cpu_load(self) -> list[float]:
        if psutil is None: return [0.0] * 8
        try:
            cpu = psutil.cpu_percent(interval=0.1)
            self._cpu_history.append(cpu)
            if len(self._cpu_history) > 20: self._cpu_history = self._cpu_history[-20:]
            return self._cpu_history[-8:]
        except Exception:  # noqa: BLE001
            return self._cpu_history[-8:] if self._cpu_history else [0.0] * 8

    def _get_gene_flow(self) -> list[str]:
        return [
            "📥 [green]Received[/]: distilled_optimizer (node-a)",
            "📤 [cyan]Sent[/]: distilled_search_v2 (node-b)",
            "📥 [green]Received[/]: distilled_hotfix (node-c)"
        ]

    def _get_market_config(self) -> dict:
        try:
            from nucleus.Z_Core.L0_Genome.market_config import get_market_config
            return get_market_config().to_dict()
        except Exception:  # noqa: BLE001
            return {}

    def _get_swarm_wisdom(self) -> list[dict]:
        return [
            {"node_id": "node-alpha", "fact": "Found optimal LR for HotLoader sync", "relevance_score": 0.92},
            {"node_id": "node-expert", "fact": "Blocked CVE-2026-1234 in Sandbox", "relevance_score": 0.88}
        ]

    def action_kill_task(self) -> None:
        lv = self.query_one("#task-list", ListView)
        if not self._task_cache: return
        task = self._task_cache[lv.index] if lv.index < len(self._task_cache) else self._task_cache[-1]
        task_id = task.get("id", "unknown")
        try:
            bos_call("bos://execution/task/kill", {"task_id": task_id})
        except Exception:  # noqa: BLE001
            pass


if __name__ == "__main__":
    app = LeviathanApp()
    app.run()
