import sys
from rich.console import Console
from rich.theme import Theme
from rich.table import Table
from rich.panel import Panel
from rich.text import Text

custom_theme = Theme({
    "info": "cyan",
    "warning": "yellow",
    "danger": "bold red",
    "success": "bold green"
})

console = Console(theme=custom_theme)

def print_error(msg: str):
    console.print(f"[danger]❌ ERROR:[/danger] {msg}", file=sys.stderr)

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
