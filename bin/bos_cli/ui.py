from __future__ import annotations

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


import json
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from rich.console import Console
    from rich.table import Table

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Ui ≡ Module
# 内涵 ≝ {Ui}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, Ui)}
# 功能 ⊢ {Init_Ui, Execute_Ui, Validate_Ui}
# =============================================================================
_console: Console | None = None


class _FallbackConsole:
    def print(
        self, *objects: object, justify: str | None = None, **kwargs: object
    ) -> None:  # noqa: ARG002
        print(*objects)

    def rule(self, title: str = "", **kwargs: object) -> None:  # noqa: ARG002
        if title:
            print(f"--- {title} ---")
        else:
            print("-" * 40)

    def print_json(self, *, data: object = None, **kwargs: object) -> None:  # noqa: ARG002
        print(json.dumps(data, indent=2, ensure_ascii=False))


class _FallbackTable:
    def __init__(self, title: str):
        self.title = title
        self.columns: list[str] = []
        self.rows: list[list[str]] = []

    def add_column(self, name: str) -> None:
        self.columns.append(name)

    def add_row(self, *values: object) -> None:
        self.rows.append([str(v) for v in values])

    def __str__(self) -> str:
        lines = [self.title, " | ".join(self.columns)]
        for row in self.rows:
            lines.append(" | ".join(row))
        return "\n".join(lines)


def get_console() -> Console:
    global _console
    if _console is None:
        try:
            from rich.console import Console
            from rich.theme import Theme

            custom_theme = Theme(
                {"info": "cyan", "warning": "yellow", "danger": "bold red", "success": "bold green"}
            )
            _console = Console(theme=custom_theme)
        except ImportError:
            _console = _FallbackConsole()  # type: ignore[assignment]
    return _console


# Backward compatibility proxy
class _ConsoleProxy:
    def __getattr__(self, name: str) -> Any:
        return getattr(get_console(), name)

    def __repr__(self) -> str:
        return repr(get_console())


console = _ConsoleProxy()


def print_error(msg: str) -> None:
    console.print(f"[danger]❌ ERROR:[/danger] {msg}")


def print_warning(msg: str) -> None:
    console.print(f"[warning]⚠️ WARNING:[/warning] {msg}")


def print_success(msg: str) -> None:
    console.print(f"[success]✅ SUCCESS:[/success] {msg}")


def print_info(msg: str) -> None:
    console.print(f"[info]ℹ️ INFO:[/info] {msg}")


def format_error_payload(payload: dict[str, object], context: str = "Operation failed") -> str:
    """[REQ-G3] Standardized BOS Error Schema formatter."""
    err_data = payload.get("error", {})
    if not isinstance(err_data, dict):
        # Fallback for plain string errors
        return f"[bold red]{context}:[/] {payload.get('message', 'Unknown error')}"

    code = err_data.get("code", "unknown_error").upper()
    msg = payload.get("message") or err_data.get("message", "No details provided")
    comp = err_data.get("component", "B-OS")
    hint = err_data.get("hint")

    formatted = f"[bold red]{context}[/] [[bold yellow]{code}[/]]\n"
    formatted += f"  [dim]Source:[/] {comp}\n"
    formatted += f"  [red]Detail:[/] {msg}"
    if hint:
        formatted += f"\n  [green]💡 Hint:[/] {hint}"
    return formatted


def print_error_payload(payload: dict[str, object], context: str = "Operation failed") -> None:
    """[REQ-G3] Print Standardized Error Schema."""
    console.print(format_error_payload(payload, context))


def create_table(title: str, columns: list[str]) -> Table:
    try:
        from rich.table import Table

        table = Table(
            title=title, title_style="bold magenta", show_header=True, header_style="bold cyan"
        )
        for col in columns:
            table.add_column(col)
        return table
    except ImportError:
        table = _FallbackTable(title)
        for col in columns:
            table.add_column(col)
        return table  # type: ignore[return-value]
