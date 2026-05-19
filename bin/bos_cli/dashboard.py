from __future__ import annotations

"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: "@Builder"
Layer: L0
Summary: Advanced TUI Dashboard for B-OS lifecycle visualization.
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Dashboard ≡ Dashboard
# 内涵 ≝ {Dashboard}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, Dashboard)}
# 功能 ⊢ {Init_Dashboard, Execute_Dashboard, Validate_Dashboard}
# =============================================================================



import datetime
import time

try:
    from rich.layout import Layout
    from rich.live import Live
    from rich.panel import Panel
    from rich.table import Table
    from rich.text import Text
except ImportError:  # pragma: no cover - optional rich dependency for lightweight envs
    class Text(str):
        def __new__(cls, value: str = "", style: str | None = None):  # noqa: ARG003
            return super().__new__(cls, value)

        @staticmethod
        def assemble(*parts: tuple[str, str]) -> str:
            return "".join(part for part, _style in parts)

    class Panel:
        def __init__(self, renderable: object, title: str = "", border_style: str = "") -> None:
            self.renderable = renderable
            self.title = title
            self.border_style = border_style

    class Table:
        def __init__(self, box: object = None, expand: bool = False) -> None:  # noqa: ARG002
            self.columns: list[str] = []
            self.rows: list[tuple[object, ...]] = []

        @classmethod
        def grid(cls, expand: bool = False) -> Table:  # noqa: ARG003
            return cls(expand=expand)

        def add_column(self, name: str = "", **kwargs: object) -> None:  # noqa: ARG002
            self.columns.append(name)

        def add_row(self, *values: object) -> None:
            self.rows.append(values)

    class Layout:
        def __init__(self, name: str | None = None, size: int | None = None, ratio: int | None = None) -> None:  # noqa: ARG002
            self.name = name or ""
            self.renderable: object | None = None
            self._children: dict[str, Layout] = {}

        def split(self, *layouts: Layout) -> None:
            for layout in layouts:
                if layout.name:
                    self._children[layout.name] = layout

        def split_row(self, *layouts: Layout) -> None:
            self.split(*layouts)

        def update(self, renderable: object) -> None:
            self.renderable = renderable

        def __getitem__(self, key: str) -> Layout:
            if key in self._children:
                return self._children[key]
            for child in self._children.values():
                try:
                    return child[key]
                except KeyError:
                    continue
            raise KeyError(key)

    class Live:
        def __init__(self, *_args: object, **_kwargs: object) -> None:
            pass

        def __enter__(self) -> Live:
            return self

        def __exit__(self, _exc_type: object, _exc: object, _tb: object) -> bool:
            return False

        def update(self, _layout: object) -> None:
            return None

from .api_client import DaemonConnectionError, bos_call, make_request


class Dashboard:
    def __init__(self) -> None:
        self._eu_history: list[float] = []
        self._nectar_history: list[float] = []
        self._vision_cache: list[dict] = []

    def _panel_vitals(self, status_data: dict, immunity_data: dict) -> Panel:
        table = Table.grid(expand=True)
        table.add_column(justify="left", style="cyan")
        table.add_column(justify="right", style="white")

        status = status_data.get("status", "OFFLINE")
        color = "green" if status == "healthy" else "yellow" if status == "degraded" else "red"

        table.add_row("System Status", f"[{color}]{status.upper()}[/]")
        table.add_row("Version", status_data.get("version", "unknown"))

        # [RFC-004] Immunity Summary
        q_count = immunity_data.get("quarantined_count", 0)
        q_color = "green" if q_count == 0 else "red"
        table.add_row("Quarantine", f"[{q_color}]{q_count}[/]")

        if immunity_data.get("safe_mode"):
            table.add_row("🛡️ SAFE MODE", "[bold yellow]ACTIVE[/]")

        comps = status_data.get("components", {})
        for name, info in comps.items():
            c_status = info.get("status", "unknown")
            c_color = "green" if c_status in ("healthy", "ok") else "red"
            table.add_row(f" • {name.capitalize()}", f"[{c_color}]{c_status}[/]")

        return Panel(table, title="[bold cyan]VITALS[/]", border_style="cyan")

    def _panel_vision_pipeline(self) -> Panel:
        """[PROD-08] Vision to Task dynamic chain visualization."""
        try:
            # Fetch latest visions and their tasks
            res = bos_call("bos://execution/task/list", {"limit": 5})
            tasks = res.get("data", []) if isinstance(res, dict) else []

            table = Table(box=None, expand=True)
            table.add_column("Vision/Task", style="bold magenta")
            table.add_column("Status", justify="center")
            table.add_column("Progress", justify="right")

            for t in tasks[:6]:
                status = t.get("status", "PENDING")
                color = (
                    "green"
                    if status == "COMPLETED"
                    else "yellow"
                    if status == "IN_PROGRESS"
                    else "dim"
                )
                # Simple tree-like indent for tasks
                prefix = "🔭 " if t.get("type") == "vision" else "  ↳ ⚙️ "
                table.add_row(
                    f"{prefix}{t.get('summary', t.get('intent', 'unknown'))[:30]}",
                    f"[{color}]{status}[/]",
                    f"{t.get('progress', 0)}%",
                )

            if not tasks:
                return Panel(
                    Text("(No active visions)", style="dim"),
                    title="[bold magenta]VISION PIPELINE[/]",
                    border_style="magenta",
                )

            return Panel(table, title="[bold magenta]VISION PIPELINE[/]", border_style="magenta")
        except DaemonConnectionError:
            return Panel(
                Text("Pipeline Unavailable", style="red"),
                title="[bold magenta]VISION PIPELINE[/]",
                border_style="magenta",
            )

    def _panel_economics(self, eu_data: dict) -> Panel:
        """[PROD-09] Dynamic EU and Nectar Price visualization."""
        balance = float(eu_data.get("balance", 0))
        price = float(eu_data.get("nectar_price", 1.0))

        self._eu_history.append(balance)
        self._nectar_history.append(price)
        if len(self._eu_history) > 40:
            self._eu_history.pop(0)
        if len(self._nectar_history) > 40:
            self._nectar_history.pop(0)

        table = Table.grid(expand=True)
        table.add_row(f"EU Balance: [bold yellow]{balance:.2f}[/]")
        table.add_row(f"Nectar Price: [bold green]{price:.4f} EU/N[/]")

        # Simple text-based sparkline simulation
        def get_spark(hist: list[float]) -> str:
            if not hist:
                return ""
            chars = " ▂▃▄▅▆▇█"
            m = max(hist) if max(hist) > 0 else 1
            return "".join(chars[int((v / m) * 7)] for v in hist[-20:])

        table.add_row(f"EU Trend: [yellow]{get_spark(self._eu_history)}[/]")
        table.add_row(f"Price Trend: [green]{get_spark(self._nectar_history)}[/]")

        return Panel(table, title="[bold yellow]METABOLIC ECONOMY[/]", border_style="yellow")

    def _panel_topology(self) -> Panel:
        """[REQ-G2] Real-time P2P Network Topology visualization."""
        try:
            bos_call("bos://gateway/p2p/query_facts", {"pred": "implements"})
            # Alternatively use a more direct peer list if available
            # For now, let's try bos://gateway/swarm/nodes (if it exists)
            peer_res = bos_call("bos://gateway/swarm/nodes")
            peers = peer_res.get("nodes", []) if isinstance(peer_res, dict) else []

            if not peers:
                # Fallback to local discovery check
                return Panel(
                    Text("Swarm Discovery Active...\n(Scanning for peers)", style="dim italic"),
                    title="[bold blue]NETWORK MESH[/]",
                    border_style="blue",
                )

            table = Table(box=None, expand=True)
            table.add_column("Node ID", style="bold blue")
            table.add_column("Address", style="dim")
            table.add_column("Latency", justify="right")

            for p in peers[:5]:
                table.add_row(
                    f"🌐 {p.get('node_id', 'unknown')[:12]}",
                    f"{p.get('address')}:{p.get('port')}",
                    f"{p.get('latency', 0):.1f}ms",
                )

            return Panel(table, title="[bold blue]NETWORK MESH[/]", border_style="blue")
        except (DaemonConnectionError, OSError, TypeError, ValueError):
            return Panel(
                Text("Mesh Offline", style="red"),
                title="[bold blue]NETWORK MESH[/]",
                border_style="blue",
            )

    def _panel_logs(self) -> Panel:
        try:
            logs_raw = bos_call("bos://execution/log", {"limit": 10})
            log_entries = logs_raw.get("logs", []) if isinstance(logs_raw, dict) else []

            lines = []
            for entry in log_entries:
                lvl = entry.get("level", "INFO")
                msg = entry.get("message", "")[:60]
                color = "red" if lvl == "ERROR" else "yellow" if lvl == "WARN" else "dim"
                lines.append(f"[{color}]{lvl:5}[/] {msg}")

            return Panel("\n".join(lines), title="[bold white]AUDIT LOG[/]", border_style="white")
        except DaemonConnectionError:
            return Panel("Logs Unavailable", title="[bold white]AUDIT LOG[/]", border_style="white")

    def _panel_federated_memory(self) -> Panel:
        """[RFC-015] Federated Memory status visualization."""
        try:
            res = bos_call("bos://memory/fact/digest")
            if not isinstance(res, dict) or res.get("status") != "success":
                return Panel(
                    Text("Memory Offline", style="dim"),
                    title="[bold magenta]FEDERATED MEMORY[/]",
                    border_style="magenta",
                )

            stats = res.get("stats", {})
            table = Table.grid(expand=True)
            table.add_row(f"Local Facts: [bold cyan]{stats.get('total_count', 0)}[/]")
            table.add_row(f"Max Lamport: [bold green]{stats.get('max_lamport', 0)}[/]")

            # Simple health check based on facts
            status = "Synced" if stats.get("total_count", 0) > 0 else "Empty"
            color = "green" if status == "Synced" else "yellow"
            table.add_row(f"Sync Status: [{color}]{status}[/]")

            return Panel(table, title="[bold magenta]FEDERATED MEMORY[/]", border_style="magenta")
        except DaemonConnectionError:
            return Panel(
                Text("Memory Unavailable", style="red"),
                title="[bold magenta]FEDERATED MEMORY[/]",
                border_style="magenta",
            )

    def build_layout(self) -> Layout:
        try:
            status_data = make_request("/health")
        except DaemonConnectionError:
            status_data = {"status": "OFFLINE"}

        try:
            eu_raw = bos_call("bos://economy/ledger/balance")
            eu_data = eu_raw.get("data", eu_raw) if isinstance(eu_raw, dict) else {}
        except DaemonConnectionError:
            eu_data = {}

        try:
            immunity_data = bos_call("bos://immunity/status")
            if not isinstance(immunity_data, dict):
                immunity_data = {}
        except DaemonConnectionError:
            immunity_data = {}

        layout = Layout()
        layout.split(
            Layout(name="header", size=3),
            Layout(name="body"),
        )
        layout["body"].split_row(
            Layout(name="left", ratio=1),
            Layout(name="right", ratio=2),
        )
        layout["left"].split(
            Layout(name="vitals", ratio=1),
            Layout(name="topology", ratio=1),
            Layout(name="econ", ratio=1),
            Layout(name="memory", ratio=1),
        )
        layout["right"].split(
            Layout(name="pipeline", ratio=3),
            Layout(name="logs", ratio=2),
        )

        now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        header_text = Text.assemble(
            ("🧠 SharedBrain B-OS Dashboard  ", "bold white"),
            (f"  {now}", "dim cyan"),
            ("  [q: quit]", "dim"),
        )

        layout["header"].update(Panel(header_text, border_style="bright_black"))
        layout["vitals"].update(self._panel_vitals(status_data, immunity_data))
        layout["topology"].update(self._panel_topology())
        layout["econ"].update(self._panel_economics(eu_data))
        layout["memory"].update(self._panel_federated_memory())
        layout["pipeline"].update(self._panel_vision_pipeline())
        layout["logs"].update(self._panel_logs())

        return layout


def run_dashboard() -> None:
    db = Dashboard()
    with Live(db.build_layout(), refresh_per_second=2, screen=True) as live:
        try:
            while True:
                time.sleep(0.5)
                live.update(db.build_layout())
        except KeyboardInterrupt:
            pass
