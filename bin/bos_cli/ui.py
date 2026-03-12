"""
---
Type: Tool
Status: ACTIVE
Version: 1.1.0
Owner: "@Builder"
Layer: L0
Summary: Rich-based terminal UI helpers for the B-OS CLI (console, tables, status messages).
Tags:
  - cli
  - ui
  - rich
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Ui ≡ Module
# 内涵 ≝ {Ui}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, Ui)}
# 功能 ⊢ {Init_Ui, Execute_Ui, Validate_Ui}
# =============================================================================
from rich.console import Console
from rich.table import Table
from rich.theme import Theme

custom_theme = Theme({
    "info": "cyan",
    "warning": "yellow",
    "danger": "bold red",
    "success": "bold green"
})

console = Console(theme=custom_theme)

def print_error(msg: str):
    console.print(f"[danger]❌ ERROR:[/danger] {msg}", )

def print_warning(msg: str):
    console.print(f"[warning]⚠️ WARNING:[/warning] {msg}")

def print_success(msg: str):
    console.print(f"[success]✅ SUCCESS:[/success] {msg}")

def print_info(msg: str):
    console.print(f"[info]ℹ️ INFO:[/info] {msg}")

def create_table(title: str, columns: list) -> Table:
    table = Table(title=title, title_style="bold magenta", show_header=True, header_style="bold cyan")
    for col in columns:
        table.add_column(col)
    return table
