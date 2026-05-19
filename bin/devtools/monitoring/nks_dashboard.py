#!/usr/bin/env python3
from __future__ import annotations

"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: '@Builder'
Layer: L2
Constraint: "Terminal-first visualization for NKS knowledge graph"
Summary: "B-OS NKS Dashboard - TUI for call graphs, impact analysis, and code architecture"
Tags:
- nks
- dashboard
- tui
- visualization
- rich
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Nks Dashboard ≡ Dashboard
# 内涵 ≝ {Nks, Dashboard}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, NksDashboard)}
# 功能 ⊢ {Nks_Dashboard, Init_Nks, Validate_Dashboard}
# =============================================================================

"""
B-OS NKS Dashboard - Terminal User Interface for Knowledge Graph Visualization.

This dashboard provides:
1. Call Graph Visualization - Tree/Table view of call hierarchy
2. Impact Analysis View - Risk scores, affected entities
3. Code Architecture - File structure, entity list
4. Search Interface - Interactive search with results
5. Statistics Dashboard - Graph metrics, health status

Usage:
    python3 bin/devtools/nks_dashboard.py
    python3 bin/devtools/nks_dashboard.py --view call-graph --entity process_request
    python3 bin/devtools/nks_dashboard.py --db /path/to/nks.db

Controls:
    Tab/Arrow Keys    - Navigate between views
    1-5               - Quick switch to view
    q                 - Quit
    /                 - Focus search
    Enter             - Select/Drill down
    Esc               - Go back
    r                 - Refresh data
    e                 - Export current view
"""

import argparse
import json
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

# Setup paths
ROOT = Path(__file__).parent.parent.parent

# [PB-5] Canonical imports — no more sys.path hacks.
from organs.D_Memory.organs.nks.graph_store import Entity, GraphStore, Relation
from organs.D_Memory.organs.nks.query_engine import CentralityScore, GraphQueryEngine

try:
    from rich import box
    from rich.align import Align
    from rich.console import Console
    from rich.layout import Layout
    from rich.live import Live
    from rich.panel import Panel
    from rich.progress import BarColumn, Progress, TextColumn
    from rich.table import Table
    from rich.text import Text
    from rich.tree import Tree

    _RICH_AVAILABLE = True
except ImportError:  # pragma: no cover
    _RICH_AVAILABLE = False
    box = None  # type: ignore[assignment]
    Align = Console = Layout = Live = Panel = None  # type: ignore[assignment,misc]
    BarColumn = Progress = TextColumn = None  # type: ignore[assignment,misc]
    Table = Text = Tree = None  # type: ignore[assignment,misc]


@dataclass
class ViewState:
    """State management for dashboard views."""

    current_view: str = "search"
    selected_entity: str | None = None
    search_query: str = ""
    filter_functions: bool = True
    filter_classes: bool = True
    filter_variables: bool = False
    impact_files: list[str] = field(default_factory=list)
    cursor_position: int = 0
    scroll_offset: int = 0
    message: str = ""
    message_time: float = 0.0


class NKSDashboard:
    """
    B-OS NKS Terminal User Interface Dashboard.

    Provides rich terminal visualization for:
    - Call graph exploration
    - Impact analysis
    - Code architecture browsing
    - Entity search
    - Graph statistics
    """

    VIEWS = ["search", "call_graph", "impact", "files", "stats"]

    def __init__(
        self,
        graph_store: GraphStore,
        query_engine: GraphQueryEngine,
        initial_view: str = "search",
        initial_entity: str | None = None,
    ):
        self.console = Console()
        self.store = graph_store
        self.engine = query_engine
        self.state = ViewState(
            current_view=initial_view if initial_view in self.VIEWS else "search",
            selected_entity=initial_entity,
        )
        self.running = False
        self.last_refresh = 0.0
        self.refresh_interval = 5.0
        self._cached_stats: dict | None = None

    def _get_read_model_method(self, method_name: str) -> Any | None:
        """Return an injected read-model method when available."""
        read_model = getattr(self, "read_model", None)
        method = getattr(read_model, method_name, None)
        return method if callable(method) else None

    def run(self) -> None:
        """Main TUI loop with keyboard handling."""
        self.running = True
        self._show_message("Press 'q' to quit, '1-5' to switch views, '/' to search")

        with Live(
            self.render(),
            console=self.console,
            refresh_per_second=4,
            screen=True,
        ) as live:
            while self.running:
                # Auto-refresh stats periodically
                if time.time() - self.last_refresh > self.refresh_interval:
                    self._cached_stats = None
                    self.last_refresh = time.time()

                # Check for input (non-blocking)
                if self.console.input:
                    try:
                        # Use a short timeout to not block the UI
                        import select

                        if select.select([sys.stdin], [], [], 0.1)[0]:
                            key = self.console.input.read(1)
                            self._handle_input(key)
                    except (OSError, ImportError):
                        pass

                live.update(self.render())
                time.sleep(0.1)

    def _handle_input(self, key: str) -> None:
        """Handle keyboard input."""
        if key == "q":
            self.running = False
        elif key == "\t":
            self._next_view()
        elif key in "12345":
            idx = int(key) - 1
            if idx < len(self.VIEWS):
                self.state.current_view = self.VIEWS[idx]
                self.state.cursor_position = 0
        elif key == "/":
            self.state.current_view = "search"
            self._show_message("Search mode active - type to search")
        elif key == "r":
            self._cached_stats = None
            self._show_message("Data refreshed")
        elif key == "e":
            self._export_current_view()
        elif key == "\x1b":  # Escape
            self.state.selected_entity = None
            self._show_message("Cleared selection")

    def _next_view(self) -> None:
        """Switch to next view."""
        idx = self.VIEWS.index(self.state.current_view)
        self.state.current_view = self.VIEWS[(idx + 1) % len(self.VIEWS)]
        self.state.cursor_position = 0
        self._show_message(f"Switched to {self.state.current_view}")

    def _show_message(self, msg: str) -> None:
        """Show a temporary message."""
        self.state.message = msg
        self.state.message_time = time.time()

    def _export_current_view(self) -> None:
        """Export current view to JSON file."""
        timestamp = int(time.time())
        filename = f"nks_export_{self.state.current_view}_{timestamp}.json"
        try:
            data = self._get_export_data()
            with open(filename, "w") as f:
                json.dump(data, f, indent=2, default=str)
            self._show_message(f"Exported to {filename}")
        except (json.JSONDecodeError, ValueError, OSError) as e:
            self._show_message(f"Export failed: {e}")

    def _get_export_data(self) -> dict:
        """Get data for export based on current view."""
        if self.state.current_view == "stats":
            return self._get_graph_stats()
        elif self.state.current_view == "search":
            return {"query": self.state.search_query, "results": self._search_entities()}
        elif self.state.current_view == "call_graph" and self.state.selected_entity:
            return self._get_call_graph_data(self.state.selected_entity)
        return {"view": self.state.current_view, "state": self.state.__dict__}

    def render(self) -> Layout:
        """Render the dashboard layout."""
        layout = Layout()
        layout.split_column(
            Layout(name="header", size=3),
            Layout(name="main"),
            Layout(name="footer", size=3),
        )
        layout["main"].split_row(
            Layout(name="sidebar", size=35),
            Layout(name="content"),
        )

        layout["header"].update(self._render_header())
        layout["sidebar"].update(self._render_sidebar())
        layout["content"].update(self._render_content())
        layout["footer"].update(self._render_footer())

        return layout

    def _render_header(self) -> Panel:
        """Render dashboard header."""
        health_status = self._get_health_status()
        health_color = (
            "green"
            if health_status == "Healthy"
            else "yellow"
            if health_status == "Degraded"
            else "red"
        )

        header_text = Text()
        header_text.append("🧠 B-OS NKS Dashboard", style="bold cyan")
        header_text.append("    ")
        header_text.append("[Status: ", style="dim")
        header_text.append(f"● {health_status}", style=f"bold {health_color}")
        header_text.append("]", style="dim")

        return Panel(
            Align.center(header_text),
            box=box.ROUNDED,
            border_style="cyan",
            padding=(0, 1),
        )

    def _render_sidebar(self) -> Panel:
        """Render navigation sidebar."""
        content = Text()

        # Navigation menu
        content.append("\n[bold white]Navigation[/]\n", style="underline")
        for i, view in enumerate(self.VIEWS, 1):
            is_active = view == self.state.current_view
            style = "bold green" if is_active else "dim"
            icon = "▶" if is_active else " "
            view_name = view.replace("_", " ").title()
            content.append(f"{icon} [{i}] {view_name}\n", style=style)

        # Separator
        content.append("\n" + "─" * 25 + "\n", style="dim")

        # Current selection
        content.append("\n[bold white]Selection[/]\n", style="underline")
        if self.state.selected_entity:
            content.append("Entity:\n", style="dim")
            content.append(f"{self.state.selected_entity[:28]}\n", style="cyan")
        else:
            content.append("None\n", style="dim italic")

        # Separator
        content.append("\n" + "─" * 25 + "\n", style="dim")

        # Filters
        content.append("\n[bold white]Filters[/]\n", style="underline")
        filters = [
            ("Functions", self.state.filter_functions),
            ("Classes", self.state.filter_classes),
            ("Variables", self.state.filter_variables),
        ]
        for name, enabled in filters:
            icon = "[x]" if enabled else "[ ]"
            style = "green" if enabled else "dim"
            content.append(f"{icon} {name}\n", style=style)

        # Search query if in search mode
        if self.state.current_view == "search":
            content.append("\n" + "─" * 25 + "\n", style="dim")
            content.append("\n[bold white]Query[/]\n", style="underline")
            query = self.state.search_query or "(empty)"
            content.append(f"> {query[:25]}\n", style="yellow")

        return Panel(
            content,
            title="[bold blue]Menu[/]",
            box=box.ROUNDED,
            border_style="blue",
            padding=(0, 1),
        )

    def _render_content(self) -> Panel:
        """Render main content area based on current view."""
        if self.state.current_view == "search":
            return self._render_search_view()
        elif self.state.current_view == "call_graph":
            return self._render_call_graph_view()
        elif self.state.current_view == "impact":
            return self._render_impact_view()
        elif self.state.current_view == "files":
            return self._render_files_view()
        elif self.state.current_view == "stats":
            return self._render_stats_view()
        else:
            return Panel("Unknown view", title="Error")

    def _render_search_view(self) -> Panel:
        """Render search interface."""
        # Search results table
        table = Table(
            title="Search Results",
            box=box.ROUNDED,
            border_style="cyan",
            expand=True,
        )
        table.add_column("Type", style="cyan", width=12)
        table.add_column("Name", style="green")
        table.add_column("File", style="dim", overflow="fold")
        table.add_column("Score", style="yellow", justify="right", width=8)

        results = self._search_entities()
        for i, result in enumerate(results[:50]):  # Limit to 50 results
            entity_type = result.get("type", "unknown")
            name = result.get("name", "Unknown")
            file_path = result.get("file", "-")
            score = result.get("score", 0)

            # Truncate long names
            display_name = name[:40] + "..." if len(name) > 40 else name
            display_file = file_path[:30] + "..." if len(file_path) > 30 else file_path

            # Highlight selected
            style = "bold" if i == self.state.cursor_position else None
            table.add_row(entity_type, display_name, display_file, f"{score:.2f}", style=style)

        if not results:
            table.add_row("", "[dim]No results found", "", "")

        return Panel(table, title="[bold]Search Entities[/]", box=box.ROUNDED, border_style="cyan")

    def _render_call_graph_view(self) -> Panel:
        """Render call graph visualization."""
        if not self.state.selected_entity:
            # Show placeholder with instructions
            text = Text()
            text.append("\n\n", style="")
            text.append("    No entity selected\n\n", style="dim")
            text.append("    Go to Search view and select an entity\n", style="dim")
            text.append("    to visualize its call graph.\n\n", style="dim")
            text.append("    Press [1] for Search view\n", style="cyan")
            return Panel(
                Align.center(text),
                title="[bold]Call Graph[/]",
                box=box.ROUNDED,
                border_style="cyan",
            )

        # Build call graph tree
        entity_name = self.state.selected_entity
        tree = Tree(f"[bold cyan]{entity_name}[/]")

        # Get call graph data
        call_data = self._get_call_graph_data(entity_name)
        callees = call_data.get("callees", [])
        callers = call_data.get("callers", [])

        # Add outgoing calls (callees)
        if callees:
            outgoing = tree.add("[dim]calls →[/]")
            for callee in callees[:20]:  # Limit for display
                callee_name = callee.get("name", "Unknown")
                callee_type = callee.get("type", "function")
                icon = "📦" if callee_type == "class" else "⚡"
                outgoing.add(f"{icon} [green]{callee_name}[/]")

        # Add incoming calls (callers)
        if callers:
            incoming = tree.add("[dim]← called by[/]")
            for caller in callers[:20]:
                caller_name = caller.get("name", "Unknown")
                caller_type = caller.get("type", "function")
                icon = "📦" if caller_type == "class" else "⚡"
                incoming.add(f"{icon} [yellow]{caller_name}[/]")

        # Create layout with tree and stats side by side
        stats_text = Text()
        stats_text.append("\n[bold]Call Graph Stats[/]\n\n", style="underline")
        stats_text.append(f"Total Callees: {len(callees)}\n", style="green")
        stats_text.append(f"Total Callers: {len(callers)}\n", style="yellow")
        stats_text.append(f"Fan-out: {len(callees)}\n", style="dim")
        stats_text.append(f"Fan-in: {len(callers)}\n", style="dim")

        # Centrality info if available
        try:
            centrality = self._get_centrality(entity_name)
            if centrality:
                stats_text.append("\n[bold]Centrality[/]\n\n", style="underline")
                stats_text.append(f"Degree: {centrality.total_degree}\n", style="cyan")
                stats_text.append(
                    f"In: {centrality.in_degree} / Out: {centrality.out_degree}\n", style="dim"
                )
        except sqlite3.Error:
            pass

        # Combine tree and stats
        content = Table.grid(expand=True)
        content.add_column(ratio=2)
        content.add_column(ratio=1)
        content.add_row(
            Panel(tree, title="Hierarchy", box=box.ROUNDED),
            Panel(stats_text, title="Metrics", box=box.ROUNDED),
        )

        return Panel(
            content,
            title=f"[bold]Call Graph: {entity_name[:40]}[/]",
            box=box.ROUNDED,
            border_style="cyan",
        )

    def _render_impact_view(self) -> Panel:
        """Render impact analysis view."""
        if not self.state.impact_files:
            # Show placeholder
            text = Text()
            text.append("\n\n", style="")
            text.append("    No impact analysis running\n\n", style="dim")
            text.append("    Select files to analyze impact.\n\n", style="dim")
            return Panel(
                Align.center(text),
                title="[bold]Impact Analysis[/]",
                box=box.ROUNDED,
                border_style="yellow",
            )

        # Impact analysis table
        table = Table(
            title="Impact Analysis Results",
            box=box.ROUNDED,
            border_style="yellow",
            expand=True,
        )
        table.add_column("File", style="cyan", overflow="fold")
        table.add_column("Risk", style="yellow", width=10)
        table.add_column("Affected", style="green", width=10)
        table.add_column("Tests", style="blue", width=8)
        table.add_column("Score", style="red", justify="right", width=8)

        # Calculate impact for each file
        for file_path in self.state.impact_files:
            impact = self._calculate_impact(file_path)
            risk_level = impact.get("risk_level", "LOW")
            risk_color = {"HIGH": "red", "MEDIUM": "yellow", "LOW": "green"}.get(
                risk_level, "white"
            )
            affected = impact.get("affected_count", 0)
            tests = impact.get("test_count", 0)
            score = impact.get("score", 0.0)

            table.add_row(
                file_path,
                f"[{risk_color}]{risk_level}[/{risk_color}]",
                str(affected),
                str(tests),
                f"{score:.2f}",
            )

        # Summary panel
        summary = self._render_impact_summary()

        content = Table.grid(expand=True)
        content.add_column()
        content.add_row(table)
        content.add_row(summary)

        return Panel(
            content,
            title="[bold]Impact Analysis[/]",
            box=box.ROUNDED,
            border_style="yellow",
        )

    def _render_impact_summary(self) -> Panel:
        """Render impact summary panel."""
        total_files = len(self.state.impact_files)
        total_affected = sum(
            self._calculate_impact(f).get("affected_count", 0) for f in self.state.impact_files
        )

        text = Text()
        text.append("[bold]Impact Summary[/]\n\n", style="underline")
        text.append(f"Files Analyzed: {total_files}\n", style="cyan")
        text.append(f"Total Affected: {total_affected}\n", style="yellow")
        text.append("Risk Threshold: 0.5\n", style="dim")

        return Panel(text, title="Summary", box=box.ROUNDED, border_style="dim")

    def _render_files_view(self) -> Panel:
        """Render file architecture view."""
        # Get file structure
        files = self._get_file_structure()

        # Create file tree
        tree = Tree("[bold cyan]B-OS Codebase[/]")

        # Group by directory
        dir_map: dict[str, Any] = {}
        for file_info in files[:100]:  # Limit for display
            file_path = file_info.get("path", "")
            parts = file_path.split("/")

            current = tree
            for _i, part in enumerate(parts[:-1]):
                if part not in dir_map:
                    dir_map[part] = current.add(f"[dim]{part}/[/]")
                current = dir_map[part]

            # Add file with entity count
            entity_count = file_info.get("entity_count", 0)
            file_name = parts[-1] if parts else file_path
            icon = "🐍" if file_name.endswith(".py") else "📄"
            current.add(f"{icon} {file_name} ([dim]{entity_count}[/])")

        # File details panel
        details = Text()
        details.append("[bold]File Statistics[/]\n\n", style="underline")
        details.append(f"Total Files: {len(files)}\n", style="cyan")
        details.append(
            f"Python Files: {sum(1 for f in files if f.get('path', '').endswith('.py'))}\n",
            style="green",
        )
        details.append(
            f"Total Entities: {sum(f.get('entity_count', 0) for f in files)}\n", style="yellow"
        )

        # Combine tree and details
        content = Table.grid(expand=True)
        content.add_column(ratio=2)
        content.add_column(ratio=1)
        content.add_row(
            Panel(tree, title="Structure", box=box.ROUNDED),
            Panel(details, title="Details", box=box.ROUNDED),
        )

        return Panel(
            content,
            title="[bold]Code Architecture[/]",
            box=box.ROUNDED,
            border_style="green",
        )

    def _render_stats_view(self) -> Panel:
        """Render statistics dashboard."""
        stats = self._get_graph_stats()

        # Main stats table
        table = Table(
            title="Graph Metrics",
            box=box.ROUNDED,
            border_style="magenta",
            expand=True,
        )
        table.add_column("Metric", style="cyan")
        table.add_column("Value", style="green", justify="right")
        table.add_column("Trend", style="dim", width=8)

        table.add_row("Total Entities", f"{stats.get('entity_count', 0):,}", "→")
        table.add_row("Total Relations", f"{stats.get('relation_count', 0):,}", "→")
        table.add_row("Candidate Entities", f"{stats.get('candidate_count', 0):,}", "→")
        table.add_row("Files Indexed", f"{stats.get('file_count', 0):,}", "→")
        table.add_row("Avg Entities/File", f"{stats.get('avg_entities_per_file', 0):.1f}", "→")

        # Health indicators
        health_grid = Table.grid(expand=True)
        health_grid.add_column()
        health_grid.add_column()

        # Entity distribution
        entity_types = stats.get("entity_types", {})
        type_table = Table(title="Entity Types", box=box.SIMPLE)
        type_table.add_column("Type", style="cyan")
        type_table.add_column("Count", style="green", justify="right")
        for etype, count in sorted(entity_types.items(), key=lambda x: x[1], reverse=True)[:10]:
            type_table.add_row(etype, str(count))

        # Relation distribution
        relation_types = stats.get("relation_types", {})
        rel_table = Table(title="Relation Types", box=box.SIMPLE)
        rel_table.add_column("Type", style="cyan")
        rel_table.add_column("Count", style="yellow", justify="right")
        for rtype, count in sorted(relation_types.items(), key=lambda x: x[1], reverse=True)[:10]:
            rel_table.add_row(rtype, str(count))

        health_grid.add_row(type_table, rel_table)

        # Progress bars for coverage
        coverage = stats.get("coverage", {})
        progress = Progress(
            TextColumn("[bold]{task.description}"),
            BarColumn(bar_width=30),
            TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
            expand=True,
        )
        progress.add_task("Code Coverage", completed=coverage.get("code", 0), total=100)
        progress.add_task("Doc Coverage", completed=coverage.get("docs", 0), total=100)

        # Combine all stats
        content = Table.grid(expand=True)
        content.add_column()
        content.add_row(table)
        content.add_row(health_grid)
        content.add_row(Panel(progress, title="Coverage", box=box.ROUNDED))

        return Panel(
            content,
            title="[bold]Statistics Dashboard[/]",
            box=box.ROUNDED,
            border_style="magenta",
        )

    def _render_footer(self) -> Panel:
        """Render footer with controls and status."""
        # Controls
        controls = Text()
        controls.append("[1-5]", style="bold cyan")
        controls.append(" Views ", style="dim")
        controls.append("[Tab]", style="bold cyan")
        controls.append(" Next ", style="dim")
        controls.append("[/]", style="bold cyan")
        controls.append(" Search ", style="dim")
        controls.append("[r]", style="bold cyan")
        controls.append(" Refresh ", style="dim")
        controls.append("[e]", style="bold cyan")
        controls.append(" Export ", style="dim")
        controls.append("[q]", style="bold cyan")
        controls.append(" Quit", style="dim")

        # Status/message area
        status = Text()
        if self.state.message and time.time() - self.state.message_time < 5:
            status.append(self.state.message, style="yellow")
        else:
            status.append(f"View: {self.state.current_view.replace('_', ' ').title()}", style="dim")
            if self.state.selected_entity:
                status.append(f" | Entity: {self.state.selected_entity[:20]}", style="cyan")

        # Combine in table
        grid = Table.grid(expand=True)
        grid.add_column()
        grid.add_row(controls)
        grid.add_row(status)

        return Panel(grid, box=box.ROUNDED, border_style="dim", padding=(0, 1))

    # =============================================================================
    # Data Access Methods
    # =============================================================================

    def _get_health_status(self) -> str:
        """Get system health status based on real metrics."""
        try:
            stats = self._get_graph_stats()
            # DB error: system cannot function
            if stats.get("error"):
                return "Error"
            entity_count = stats.get("entity_count", 0)
            candidate_count = stats.get("candidate_count", 0)
            # High candidate ratio suggests heavy ingestion pipeline active
            if entity_count > 0 and candidate_count > entity_count * 0.5:
                return "Processing"
            # Zero entities: system hasn't started indexing yet
            elif entity_count == 0:
                return "Initializing"
            else:
                return "Healthy"
        except sqlite3.Error:
            return "Error"

    def _get_graph_stats(self) -> dict:
        """Get graph statistics from store."""
        if self._cached_stats is not None:
            return self._cached_stats

        get_graph_stats = self._get_read_model_method("get_graph_stats")
        if get_graph_stats is not None:
            self._cached_stats = get_graph_stats()
            return self._cached_stats

        try:
            with self.store._get_connection() as conn:
                # Entity count
                row = conn.execute(
                    "SELECT COUNT(*) FROM entities WHERE is_canonical = 1"
                ).fetchone()
                entity_count = row[0] if row else 0

                # Relation count
                row = conn.execute(
                    "SELECT COUNT(*) FROM relations WHERE is_canonical = 1"
                ).fetchone()
                relation_count = row[0] if row else 0

                # Candidate count
                row = conn.execute("SELECT COUNT(*) FROM candidate_entities").fetchone()
                candidate_count = row[0] if row else 0

                # File count (unique source files)
                row = conn.execute(
                    "SELECT COUNT(DISTINCT source_file) FROM candidate_entities"
                ).fetchone()
                file_count = row[0] if row else 0

                # Entity types
                entity_types = {}
                for row in conn.execute(
                    "SELECT json_extract(properties, '$.type'), COUNT(*) "
                    "FROM entities WHERE is_canonical = 1 GROUP BY json_extract(properties, '$.type')"
                ):
                    if row[0]:
                        entity_types[row[0]] = row[1]

                # Relation types
                relation_types = {}
                for row in conn.execute(
                    "SELECT relation_type, COUNT(*) FROM relations WHERE is_canonical = 1 GROUP BY relation_type"
                ):
                    relation_types[row[0]] = row[1]

                self._cached_stats = {
                    "entity_count": entity_count,
                    "relation_count": relation_count,
                    "candidate_count": candidate_count,
                    "file_count": file_count,
                    "avg_entities_per_file": entity_count / max(file_count, 1),
                    "entity_types": entity_types,
                    "relation_types": relation_types,
                    "coverage": {"code": 75, "docs": 60},  # Placeholder
                }
        except sqlite3.Error as e:
            self._cached_stats = {
                "entity_count": 0,
                "relation_count": 0,
                "error": str(e),
                "entity_types": {},
                "relation_types": {},
                "coverage": {"code": 0, "docs": 0},
            }

        return self._cached_stats

    def _search_entities(self) -> list[dict]:
        """Search entities by query."""
        query = self.state.search_query

        search_entities = self._get_read_model_method("search_entities")
        if search_entities is not None:
            return search_entities(query)

        if not query:
            # Return recent entities
            try:
                with self.store._get_connection() as conn:
                    results = []
                    for row in conn.execute(
                        "SELECT entity_id, name, properties, source_files FROM entities "
                        "WHERE is_canonical = 1 ORDER BY created_at DESC LIMIT 20"
                    ):
                        props = json.loads(row[2]) if row[2] else {}
                        sources = json.loads(row[3]) if row[3] else []
                        results.append(
                            {
                                "id": row[0],
                                "name": row[1],
                                "type": props.get("type", "unknown"),
                                "file": sources[0] if sources else "-",
                                "score": 1.0,
                            }
                        )
                    return results
            except sqlite3.Error:
                return []

        # Search by name
        try:
            with self.store._get_connection() as conn:
                results = []
                pattern = f"%{query}%"
                for row in conn.execute(
                    "SELECT entity_id, name, properties, source_files FROM entities "
                    "WHERE is_canonical = 1 AND name LIKE ? ORDER BY name LIMIT 50",
                    (pattern,),
                ):
                    props = json.loads(row[2]) if row[2] else {}
                    sources = json.loads(row[3]) if row[3] else []
                    # Simple relevance score
                    name = row[1]
                    score = 1.0 if query.lower() in name.lower() else 0.5
                    results.append(
                        {
                            "id": row[0],
                            "name": name,
                            "type": props.get("type", "unknown"),
                            "file": sources[0] if sources else "-",
                            "score": score,
                        }
                    )
                return sorted(results, key=lambda x: x["score"], reverse=True)
        except sqlite3.Error:
            return []

    def _get_call_graph_data(self, entity_name: str) -> dict:
        """Get call graph data for an entity."""
        get_call_graph_data = self._get_read_model_method("get_call_graph_data")
        if get_call_graph_data is not None:
            return get_call_graph_data(entity_name)

        try:
            # Find entity by name
            with self.store._get_connection() as conn:
                row = conn.execute(
                    "SELECT entity_id FROM entities WHERE name = ? AND is_canonical = 1 LIMIT 1",
                    (entity_name,),
                ).fetchone()

                if not row:
                    return {"callees": [], "callers": []}

                entity_id = row[0]

                # Get outgoing calls (callees)
                callees = []
                for rel_row in conn.execute(
                    "SELECT r.target_id, e.name, json_extract(e.properties, '$.type') "
                    "FROM relations r JOIN entities e ON r.target_id = e.entity_id "
                    "WHERE r.source_id = ? AND r.relation_type = 'calls'",
                    (entity_id,),
                ):
                    callees.append(
                        {"id": rel_row[0], "name": rel_row[1], "type": rel_row[2] or "function"}
                    )

                # Get incoming calls (callers)
                callers = []
                for rel_row in conn.execute(
                    "SELECT r.source_id, e.name, json_extract(e.properties, '$.type') "
                    "FROM relations r JOIN entities e ON r.source_id = e.entity_id "
                    "WHERE r.target_id = ? AND r.relation_type = 'calls'",
                    (entity_id,),
                ):
                    callers.append(
                        {"id": rel_row[0], "name": rel_row[1], "type": rel_row[2] or "function"}
                    )

                return {"callees": callees, "callers": callers}
        except sqlite3.Error:
            return {"callees": [], "callers": []}

    def _get_centrality(self, entity_name: str) -> CentralityScore | None:
        """Get centrality metrics for an entity."""
        get_centrality = self._get_read_model_method("get_centrality")
        if get_centrality is not None:
            return get_centrality(entity_name)

        try:
            with self.store._get_connection() as conn:
                row = conn.execute(
                    "SELECT entity_id FROM entities WHERE name = ? AND is_canonical = 1 LIMIT 1",
                    (entity_name,),
                ).fetchone()

                if not row:
                    return None

                entity_id = row[0]

                # Count degrees
                in_degree = conn.execute(
                    "SELECT COUNT(*) FROM relations WHERE target_id = ?", (entity_id,)
                ).fetchone()[0]

                out_degree = conn.execute(
                    "SELECT COUNT(*) FROM relations WHERE source_id = ?", (entity_id,)
                ).fetchone()[0]

                return CentralityScore(
                    entity_id=entity_id,
                    entity_name=entity_name,
                    in_degree=in_degree,
                    out_degree=out_degree,
                    total_degree=in_degree + out_degree,
                    degree_centrality=(in_degree + out_degree) / 100.0,  # Normalized
                )
        except sqlite3.Error:
            return None

    def _calculate_impact(self, file_path: str) -> dict:
        """Calculate impact metrics for a file."""
        try:
            with self.store._get_connection() as conn:
                # Count entities in file
                entity_count = conn.execute(
                    "SELECT COUNT(*) FROM candidate_entities WHERE source_file = ?",
                    (file_path,),
                ).fetchone()[0]

                # Count relations involving those entities
                relation_count = conn.execute(
                    "SELECT COUNT(*) FROM candidate_relations WHERE source_file = ?",
                    (file_path,),
                ).fetchone()[0]

                # Calculate impact score
                score = min(1.0, (entity_count * 0.1 + relation_count * 0.05))

                # Determine risk level
                if score > 0.7:
                    risk_level = "HIGH"
                elif score > 0.4:
                    risk_level = "MEDIUM"
                else:
                    risk_level = "LOW"

                return {
                    "score": score,
                    "risk_level": risk_level,
                    "affected_count": entity_count + relation_count,
                    "test_count": max(1, int(entity_count * 0.3)),  # Estimated
                }
        except (sqlite3.Error, ValueError, TypeError):
            return {"score": 0.0, "risk_level": "LOW", "affected_count": 0, "test_count": 0}

    def _get_file_structure(self) -> list[dict]:
        """Get file structure with entity counts."""
        try:
            with self.store._get_connection() as conn:
                files = {}
                for row in conn.execute(
                    "SELECT source_file, COUNT(*) FROM candidate_entities GROUP BY source_file"
                ):
                    files[row[0]] = {"path": row[0], "entity_count": row[1]}

                return sorted(files.values(), key=lambda x: x["path"])
        except (sqlite3.Error, KeyError, AttributeError):
            return []


def create_demo_dashboard() -> NKSDashboard:
    """Create a demo dashboard with sample data."""
    # Create temporary database with sample data
    import tempfile

    db_path = tempfile.mktemp(suffix=".db")

    store = GraphStore(db_path)

    # Add sample entities
    sample_entities = [
        Entity(
            entity_id="func_001",
            name="process_request",
            properties={"type": "function", "line": 42},
            source_files=["nucleus/Z-Microkernel/organs/cognitive_bus.py"],
        ),
        Entity(
            entity_id="func_002",
            name="validate_input",
            properties={"type": "function", "line": 55},
            source_files=["nucleus/Z-Microkernel/organs/cognitive_bus.py"],
        ),
        Entity(
            entity_id="func_003",
            name="query_database",
            properties={"type": "function", "line": 78},
            source_files=["organs/D-Memory/organs/graph_store.py"],
        ),
        Entity(
            entity_id="func_004",
            name="format_response",
            properties={"type": "function", "line": 92},
            source_files=["nucleus/Z-Microkernel/organs/cognitive_bus.py"],
        ),
        Entity(
            entity_id="func_005",
            name="render_template",
            properties={"type": "function", "line": 110},
            source_files=["organs/D-Execution/organs/template_engine.py"],
        ),
        Entity(
            entity_id="class_001",
            name="CognitiveBus",
            properties={"type": "class", "line": 25},
            source_files=["nucleus/Z-Microkernel/organs/cognitive_bus.py"],
        ),
        Entity(
            entity_id="class_002",
            name="GraphStore",
            properties={"type": "class", "line": 30},
            source_files=["organs/D-Memory/organs/graph_store.py"],
        ),
    ]

    for entity in sample_entities:
        store.add_entity(entity)

    # Add sample relations
    sample_relations = [
        Relation(
            relation_id="rel_001",
            source_id="func_001",
            target_id="func_002",
            relation_type="calls",
        ),
        Relation(
            relation_id="rel_002",
            source_id="func_001",
            target_id="func_003",
            relation_type="calls",
        ),
        Relation(
            relation_id="rel_003",
            source_id="func_001",
            target_id="func_004",
            relation_type="calls",
        ),
        Relation(
            relation_id="rel_004",
            source_id="func_004",
            target_id="func_005",
            relation_type="calls",
        ),
        Relation(
            relation_id="rel_005",
            source_id="class_001",
            target_id="func_001",
            relation_type="contains",
        ),
    ]

    for relation in sample_relations:
        store.add_relation(relation)

    engine = GraphQueryEngine(store)
    return NKSDashboard(store, engine)


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="B-OS NKS Dashboard - Terminal UI for knowledge graph visualization",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Controls:
  1-5              Switch to view (Search, Call Graph, Impact, Files, Stats)
  Tab              Next view
  /                Focus search
  q                Quit
  r                Refresh data
  e                Export current view
  Esc              Clear selection
        """,
    )
    parser.add_argument(
        "--db",
        type=str,
        default=None,
        help="Path to NKS database (default: auto-detect)",
    )
    parser.add_argument(
        "--view",
        type=str,
        choices=NKSDashboard.VIEWS,
        default="search",
        help="Initial view (default: search)",
    )
    parser.add_argument(
        "--entity",
        type=str,
        default=None,
        help="Initial entity to focus on",
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Run with demo data",
    )

    args = parser.parse_args()

    console = Console()

    if args.demo:
        console.print("[yellow]Starting NKS Dashboard with demo data...[/]")
        dashboard = create_demo_dashboard()
        if args.entity:
            dashboard.state.selected_entity = args.entity
    else:
        # Find database
        db_path = args.db
        if not db_path:
            # Try to find default database using Genomic Path Resolution
            from nucleus.Z_Core.L0_Genome.path_resolver import PathResolver

            possible_paths = [
                Path(PathResolver.resolve_db("memory", "nks_graph.db")),
                ROOT / "data" / "nks_graph.db",
            ]
            for path in possible_paths:
                if path.exists():
                    db_path = str(path)
                    break

        if not db_path or not Path(db_path).exists():
            console.print("[red]Error: Could not find NKS database.[/]")
            console.print(f"[dim]Searched:[/] {[str(p) for p in possible_paths]}")
            console.print("\n[yellow]Options:[/]")
            console.print("  1. Specify database path: --db /path/to/nks.db")
            console.print("  2. Run with demo data: --demo")
            console.print("  3. Initialize NKS first by running the knowledge system")
            sys.exit(1)

        console.print(f"[green]Connecting to NKS database: {db_path}[/]")

        try:
            store = GraphStore(db_path)
            engine = GraphQueryEngine(store)
            dashboard = NKSDashboard(store, engine, args.view, args.entity)
        except (sqlite3.Error, OSError, ValueError) as e:
            console.print(f"[red]Error initializing dashboard: {e}[/]")
            sys.exit(1)

    try:
        dashboard.run()
    except KeyboardInterrupt:
        console.print("\n[dim]Dashboard stopped.[/]")
    finally:
        if args.demo:
            # Clean up temp database
            import os

            try:
                os.unlink(dashboard.store.db_path)
            except OSError:
                pass


if __name__ == "__main__":
    main()
