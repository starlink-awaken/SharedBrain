"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Summary: Leviathan Command Center - Interactive Textual TUI.
---
"""

from __future__ import annotations

from textual.app import App, ComposeResult
from textual.containers import Container, Vertical
from textual.css.query import NoMatches, TooManyMatches
from textual.widgets import Footer, Header, Label, ListView, Sparkline, Static

from ..api_client import bos_call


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

    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        with Container(id="main-container"):
            with Vertical(id="left-pane"):
                yield Label("⚡ Active Task Queue", classes="title")
                yield ListView(id="task-list")
            with Vertical(id="right-pane"):
                yield Label("🩸 Metabolic Controls", classes="title")
                yield MetabolicKnob("EU Tax Rate", "0.05", "yellow")
                yield MetabolicKnob("AMM Fee", "0.003", "cyan")
                yield Label("🧬 System Generations", classes="title")
                yield Static(id="generation-list")
                yield Label("📈 System Load", classes="title")
                yield Sparkline([1, 4, 3, 8, 2, 9, 5, 7], summary_function=max)
        yield Footer()

    async def on_mount(self) -> None:
        self.title = "Leviathan Command Center v9.2"
        self.sub_title = "Sovereign Control Node"
        self.set_interval(2.0, self.refresh_data)

    async def refresh_data(self) -> None:
        """从后端获取真实数据并更新 UI。"""
        try:
            # 刷新任务列表
            res = bos_call("bos://execution/task/list", {"limit": 10})
            if res.get("status") == "success":
                # ... 任务列表逻辑 ...
                pass

            # 刷新代际信息 (TRK-026/027)
            gen_res = bos_call("bos://sys/reload-status")
            if gen_res.get("status") == "success":
                gens = gen_res.get("generations", {})
                patches = gen_res.get("patch_counts", {})
                if gens:
                    rows = []
                    for k, v in gens.items():
                        mod_name = k.split(".")[-1]
                        p_count = patches.get(k, 0)
                        rows.append(f"• {mod_name}: [magenta]Gen {v}[/] ([cyan]Patched {p_count}[/])")

                    self.query_one("#generation-list", Static).update("\n".join(rows))
                else:
                    self.query_one("#generation-list", Static).update("[grey]No evolution detected.[/]")

        except (AttributeError, NoMatches, RuntimeError, TooManyMatches, TypeError):
            pass

    def action_kill_task(self) -> None:
        """物理干预：杀死选中的任务粒子。"""
        self.notify("Executing physical kill signal...", title="COMMAND ISSUED")
        # 实际逻辑将调用 bos://execution/task/kill


if __name__ == "__main__":
    app = LeviathanApp()
    app.run()
