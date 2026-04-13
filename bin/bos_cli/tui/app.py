"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Summary: Leviathan Command Center - Interactive Textual TUI.
---
"""

from __future__ import annotations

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


class LeviathanApp(App):
    """
    [RFC-035] SharedBrain 终极指挥中心 TUI。
    支持鼠标交互、进程干预与经济操纵。
    """

    CSS = """
    Screen {
        background: #000b1e;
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
                yield Label("📡 Swarm Gene Flow", classes="title")
                yield Static(id="gene-flow-list")
                yield Label("📈 System Load", classes="title")
                yield Sparkline(self._cpu_history, summary_function=max)
        yield Footer()

    async def on_mount(self) -> None:
        self.title = "Leviathan Command Center v9.2"
        self.sub_title = "Sovereign Control Node"
        self.set_interval(2.0, self.refresh_data)

    async def refresh_data(self) -> None:
        """从后端获取真实数据并更新 UI（P0: 同步bos_call改为后台执行）。"""
        loop = asyncio.get_event_loop()
        try:
            # P0-5: 在后台线程执行同步HTTP调用，避免阻塞UI事件循环
            task_data, gen_data, cpu_data, gene_data, market_data, wisdom_data = await asyncio.gather(
                loop.run_in_executor(None, bos_call, "bos://execution/task/list", {"limit": 10}),
                loop.run_in_executor(None, bos_call, "bos://sys/reload-status"),
                loop.run_in_executor(None, self._get_cpu_load),
                loop.run_in_executor(None, self._get_gene_flow),
                loop.run_in_executor(None, self._get_market_config),
                loop.run_in_executor(None, self._get_swarm_wisdom),
            )

            # P0-3: 刷新任务列表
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

            # 刷新代际信息 (TRK-026/027)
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

            # P0-4: 用真实CPU负载替换假Sparkline数据
            self._cpu_history = cpu_data
            self.query_one(Sparkline).data = self._cpu_history

            # 刷新基因流信息
            self.query_one("#gene-flow-list", Static).update("\n".join(gene_data))

            # [TRK-040] 刷新市场权重
            weight_rows = [
                f"• Epsilon (Exploration): [yellow]{market_data.get('epsilon', 0)}[/]",
                f"• Weight Reputation: [cyan]{market_data.get('weight_reputation', 0)}[/]",
                f"• Weight Price: [green]{market_data.get('weight_price', 0)}[/]",
            ]
            self.query_one("#market-weights", Static).update("\n".join(weight_rows))

            # [TRK-041] 刷新外部智慧
            if wisdom_data:
                rows = []
                for w in wisdom_data:
                    node = w.get("node_id", "unknown")
                    fact = w.get("fact", "")[:50]
                    score = w.get("relevance_score", 0.0)
                    rows.append(f"• [bold cyan]{node}[/]: {fact} ([yellow]{score:.2f}[/])")
                self.query_one("#wisdom-list", Static).update("\n".join(rows))
                # 触发闪烁通知 (简易模拟)
                self.sub_title = "🧠 [bold yellow]Synapse Flash: Remote Knowledge Integrated[/]"
            else:
                self.query_one("#wisdom-list", Static).update("[dim]Listening for swarm associations...[/]")
                self.sub_title = "Sovereign Control Node"


        except (AttributeError, NoMatches, RuntimeError, TooManyMatches, TypeError):
            pass

    def _get_cpu_load(self) -> list[float]:
        """获取最近8次CPU负载采样"""
        if psutil is None:
            return [0.0] * 8
        try:
            cpu = psutil.cpu_percent(interval=0.1)
            self._cpu_history.append(cpu)
            if len(self._cpu_history) > 20:
                self._cpu_history = self._cpu_history[-20:]
            return self._cpu_history[-8:]
        except (AttributeError, OSError, RuntimeError, TypeError, ValueError):
            return self._cpu_history[-8:] if self._cpu_history else [0.0] * 8

    def _get_gene_flow(self) -> list[str]:
        """模拟获取最近的基因交换记录。"""
        # 实际生产中应通过 bos_call("bos://gateway/gene/flow") 获取
        return [
            "📥 [green]Received[/]: distilled_optimizer (node-a)",
            "📤 [cyan]Sent[/]: distilled_search_v2 (node-b)",
            "📥 [green]Received[/]: distilled_hotfix (node-c)"
        ]

    def _get_market_config(self) -> dict:
        """[TRK-040] 获取当前市场权重配置。"""
        try:
            # 实际生产中应通过 bos_call("bos://sys/config/market") 获取
            from nucleus.Z_Core.L0_Genome.market_config import get_market_config
            return get_market_config().to_dict()
        except (AttributeError, ImportError, OSError, RuntimeError, TypeError, ValueError):
            return {}

    def _get_swarm_wisdom(self) -> list[dict]:
        """[TRK-041] 模拟获取最近的集群联想智慧。"""
        # 实际生产中应通过 bos_call("bos://memory/swarm/associations") 获取
        return [
            {"node_id": "node-alpha", "fact": "Found optimal LR for HotLoader sync", "relevance_score": 0.92},
            {"node_id": "node-expert", "fact": "Blocked CVE-2026-1234 in Sandbox", "relevance_score": 0.88}
        ]

    def action_kill_task(self) -> None:
        """物理干预：杀死选中的任务粒子。"""
        lv = self.query_one("#task-list", ListView)
        if not self._task_cache:
            self.notify("No tasks to kill.", title="KILL TASK")
            return
        task = self._task_cache[lv.index] if lv.index < len(self._task_cache) else self._task_cache[-1]
        task_id = task.get("id", "unknown")
        try:
            result = bos_call("bos://execution/task/kill", {"task_id": task_id})
            if result.get("status") == "success":
                self.notify(f"Killed task {task_id[:8]}...", title="KILL TASK")
                self.action_refresh()
            else:
                self.notify(f"Failed: {result.get('message', 'unknown error')}", title="KILL TASK")
        except (AttributeError, OSError, RuntimeError, TypeError, ValueError) as e:
            self.notify(f"Kill failed: {e}", title="KILL TASK")


if __name__ == "__main__":
    app = LeviathanApp()
    app.run()
