from __future__ import annotations

"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: "@Builder"
Layer: L0
Summary: "bos roles subcommands: list, info."
Authority: bin/bos_cli/AGENTS.md
Tags:
  - cli
  - roles
  - m5-extensibility
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Roles ≡ Module
# 内涵 ≝ {handle_roles_list, handle_roles_info, register_roles_parser}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, Roles)}
# 功能 ⊢ {List_Roles, Show_Role_Info, Register_Parser}
# =============================================================================
import argparse
import sys
from importlib import import_module
from typing import Any

import click

from .bootstrap import PROJECT_ROOT

# ---------------------------------------------------------------------------
# Optional rich console (graceful fallback for bare environments)
# ---------------------------------------------------------------------------

try:
    from rich.console import Console

    console: Any = Console()
    _RICH = True
except ImportError:
    _RICH = False
    console = None

# ---------------------------------------------------------------------------
def _get_role_registry_class() -> type[object]:
    try:
        module = import_module("nucleus.Z_Spore.interfaces.role_registry")
    except ImportError as exc:  # pragma: no cover
        raise ImportError(f"Cannot import role_registry: {exc}") from exc
    return module.RoleRegistry


# ---------------------------------------------------------------------------
# Handlers
# ---------------------------------------------------------------------------


def handle_roles_list(args: argparse.Namespace) -> None:
    """List all available roles in a table: role_id / persona / capabilities."""
    # Build registry pointing at the correct built-in dir
    built_in_dir = PROJECT_ROOT / "config" / "roles"
    RoleRegistry = _get_role_registry_class()
    registry = RoleRegistry(built_in_dir=built_in_dir)
    registry.load()
    roles = registry.list_all()

    if not roles:
        _print("No roles found.")
        return

    if _RICH and console is not None:
        from rich.table import Table

        table = Table(title="Available Agent Roles", show_lines=True)
        table.add_column("Role ID", style="bold cyan", no_wrap=True)
        table.add_column("Persona", style="white")
        table.add_column("Capabilities", style="dim")
        table.add_column("EU Budget", justify="right", style="green")

        for role in roles:
            caps = ", ".join(role.capabilities) if role.capabilities else "—"
            table.add_row(
                role.role_id,
                role.persona,
                caps,
                f"{role.eu_budget:.0f}",
            )
        console.print(table)
    else:
        # Fallback plain-text output
        click.echo(f"{'ROLE ID':<25} {'EU':>6}  PERSONA")
        click.echo("-" * 70)
        for role in roles:
            click.echo(f"{role.role_id:<25} {role.eu_budget:>6.0f}  {role.persona}")


def handle_roles_info(args: argparse.Namespace) -> None:
    """Show full role details: ``bos roles info <role_id>``."""
    built_in_dir = PROJECT_ROOT / "config" / "roles"
    RoleRegistry = _get_role_registry_class()
    registry = RoleRegistry(built_in_dir=built_in_dir)
    registry.load()

    role_id: str = args.role_id
    role = registry.get(role_id)

    if role is None:
        _print_error(f"Role '{role_id}' not found.")
        sys.exit(1)

    if _RICH and console is not None:
        from rich.panel import Panel

        lines: list[str] = [
            f"[bold]Role ID:[/]       {role.role_id}",
            f"[bold]Version:[/]       {role.version}",
            f"[bold]Persona:[/]       {role.persona}",
            f"[bold]EU Budget:[/]     {role.eu_budget:.0f}",
            "",
            f"[bold]Specialty:[/]     {', '.join(role.specialty) or '—'}",
            "",
            "[bold]Capabilities:[/]",
        ]
        for cap in role.capabilities:
            lines.append(f"  • {cap}")
        lines.append("")
        lines.append("[bold]Constraints:[/]")
        for con in role.constraints:
            lines.append(f"  • {con}")
        lines.append("")
        lines.append("[bold]Success Criteria:[/]")
        for sc in role.success_criteria:
            lines.append(f"  • {sc}")
        if role.source_path:
            lines.append("")
            lines.append(f"[dim]Source: {role.source_path}[/]")

        console.print(Panel("\n".join(lines), title=f"[bold cyan]{role.role_id}[/]", expand=False))
    else:
        click.echo(f"Role:     {role.role_id}")
        click.echo(f"Version:  {role.version}")
        click.echo(f"Persona:  {role.persona}")
        click.echo(f"EU Budget:{role.eu_budget:.0f}")
        click.echo(f"Specialty:{', '.join(role.specialty)}")
        click.echo("Capabilities:")
        for cap in role.capabilities:
            click.echo(f"  - {cap}")
        click.echo("Constraints:")
        for con in role.constraints:
            click.echo(f"  - {con}")
        click.echo("Success Criteria:")
        for sc in role.success_criteria:
            click.echo(f"  - {sc}")


def handle_roles_create(args: argparse.Namespace) -> None:
    """Create a new role: ``bos roles create <role_id>``."""

    role_id: str = args.role_id
    name: str = args.name or role_id
    persona: str = args.persona or f"{name} role"
    level: int = args.level
    eu_budget: int = args.eu_budget

    built_in_dir = PROJECT_ROOT / "config" / "roles"
    role_file = built_in_dir / f"{role_id}.md"

    if role_file.exists():
        _print_error(f"Role '{role_id}' already exists at {role_file}")
        sys.exit(1)

    # Create role YAML in .md format (for compatibility)
    role_yaml = f"""---
role_id: {role_id}
version: "1.0.0"
persona: "{persona}"
specialty: ["general"]
capabilities:
  - bos_uri_routing
  - knowledge_graph
  - memory_access
constraints:
  - obey_sovereign_contract
eu_budget: {eu_budget}
---

# {name}

Auto-generated digital avatar role. Level {level}, EU Budget {eu_budget}
"""

    with open(role_file, "w") as f:
        f.write(role_yaml)

    _print(f"✅ Created role '{role_id}' at {role_file}")

    # Offer to possess
    _print(f"\nTo possess this role: ./bin/possess {role_id}")


def handle_roles_delete(args: argparse.Namespace) -> None:
    """Delete a role: ``bos roles delete <role_id>``."""
    import os

    role_id: str = args.role_id
    force: bool = args.force

    built_in_dir = PROJECT_ROOT / "config" / "roles"
    # 支持 .md 和 .yaml 格式
    role_file = None
    for ext in (".md", ".yaml"):
        candidate = built_in_dir / f"{role_id}{ext}"
        if candidate.exists():
            role_file = candidate
            break

    if role_file is None:
        _print_error(f"Role '{role_id}' not found")
        sys.exit(1)

    if not force:
        click.echo(f"Delete role '{role_id}'? (y/n)")
        confirm = input("> ")
        if confirm.lower() not in ("y", "yes"):
            _print("Cancelled.")
            return

    os.remove(role_file)
    _print(f"✅ Deleted role '{role_id}'")


def handle_roles_possess(args: argparse.Namespace) -> None:
    """Possess a role: ``bos roles possess <role_id>``."""
    import subprocess

    role_id: str = args.role_id

    # Use the possess script
    result = subprocess.run(
        [
            "python3",
            str(PROJECT_ROOT / "bin" / "bos_cli.py"),
            "possess",
            str(PROJECT_ROOT / "config" / "roles" / f"{role_id}.yaml"),
        ],
        cwd=str(PROJECT_ROOT),
    )
    sys.exit(result.returncode)

    if role is None:
        _print_error(f"Role '{role_id}' not found.")
        sys.exit(1)

    if _RICH and console is not None:
        from rich.panel import Panel

        lines: list[str] = [
            f"[bold]Role ID:[/]       {role.role_id}",
            f"[bold]Version:[/]       {role.version}",
            f"[bold]Persona:[/]       {role.persona}",
            f"[bold]EU Budget:[/]     {role.eu_budget:.0f}",
            "",
            f"[bold]Specialty:[/]     {', '.join(role.specialty) or '—'}",
            "",
            "[bold]Capabilities:[/]",
        ]
        for cap in role.capabilities:
            lines.append(f"  • {cap}")
        lines.append("")
        lines.append("[bold]Constraints:[/]")
        for con in role.constraints:
            lines.append(f"  • {con}")
        lines.append("")
        lines.append("[bold]Success Criteria:[/]")
        for sc in role.success_criteria:
            lines.append(f"  • {sc}")
        if role.source_path:
            lines.append("")
            lines.append(f"[dim]Source: {role.source_path}[/]")

        console.print(Panel("\n".join(lines), title=f"[bold cyan]{role.role_id}[/]", expand=False))
    else:
        click.echo(f"Role:     {role.role_id}")
        click.echo(f"Version:  {role.version}")
        click.echo(f"Persona:  {role.persona}")
        click.echo(f"EU Budget:{role.eu_budget:.0f}")
        click.echo(f"Specialty:{', '.join(role.specialty)}")
        click.echo("Capabilities:")
        for cap in role.capabilities:
            click.echo(f"  - {cap}")
        click.echo("Constraints:")
        for con in role.constraints:
            click.echo(f"  - {con}")
        click.echo("Success Criteria:")
        for sc in role.success_criteria:
            click.echo(f"  - {sc}")


# ---------------------------------------------------------------------------
# Parser registration
# ---------------------------------------------------------------------------


def register_roles_parser(
    subparsers: argparse._SubParsersAction[argparse.ArgumentParser],
) -> None:
    """Register the ``roles`` subcommand and its sub-subcommands."""
    roles_parser = subparsers.add_parser("roles", help="Manage and inspect agent role definitions")
    roles_subparsers = roles_parser.add_subparsers(dest="roles_cmd", required=True)

    # bos roles list
    roles_subparsers.add_parser("list", help="List all available roles")

    # bos roles info <role_id>
    info_parser = roles_subparsers.add_parser("info", help="Show full details for a specific role")
    info_parser.add_argument("role_id", help="The role ID to inspect (e.g. engineer)")

    # bos roles create <role_id>
    create_parser = roles_subparsers.add_parser("create", help="Create a new digital avatar role")
    create_parser.add_argument("role_id", help="The role ID to create (e.g. laowang)")
    create_parser.add_argument("--name", help="Display name for the role", default="")
    create_parser.add_argument("--persona", help="Persona description", default="")
    create_parser.add_argument("--level", type=int, help="Starting level", default=1)
    create_parser.add_argument("--eu-budget", type=int, help="EU budget", default=1000)

    # bos roles delete <role_id>
    delete_parser = roles_subparsers.add_parser("delete", help="Delete a role")
    delete_parser.add_argument("role_id", help="The role ID to delete")
    delete_parser.add_argument("--force", action="store_true", help="Skip confirmation")

    # bos roles possess <role_id>
    possess_parser = roles_subparsers.add_parser("possess", help="Possess a role (shortcut)")
    possess_parser.add_argument("role_id", help="The role ID to possess")


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------


def _print(msg: str) -> None:
    if _RICH and console is not None:
        console.print(msg)
    else:
        click.echo(msg)


def _print_error(msg: str) -> None:
    if _RICH and console is not None:
        console.print(f"[bold red]Error:[/] {msg}")
    else:
        click.echo(f"[ERROR] {msg}", err=True)
