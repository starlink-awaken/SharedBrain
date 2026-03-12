"""
---
Type: Command
Status: ACTIVE
Layer: L3
Domain: D-Execution
Owner: '@Prime'
Created: '2026-03-09'
---
"""
from __future__ import annotations

import click

try:
    from .bootstrap import PROJECT_ROOT, ensure_project_root_on_sys_path
except ImportError:  # pragma: no cover - standalone script fallback
    from bin.bos_cli.bootstrap import PROJECT_ROOT, ensure_project_root_on_sys_path

ensure_project_root_on_sys_path()


def list_roles():
    roles_dir = PROJECT_ROOT / "config" / "roles"
    if not roles_dir.exists():
        click.echo("No roles directory found")
        return []
    return [f.stem for f in roles_dir.glob("*.md")]


def run_avatar_select():
    roles = list_roles()
    if not roles:
        click.echo("No roles available")
        return

    click.echo("Available avatars:")
    for i, role in enumerate(roles, 1):
        click.echo(f"  {i}. {role}")

    try:
        choice = input("\nSelect avatar (number): ").strip()
        idx = int(choice) - 1
        if 0 <= idx < len(roles):
            selected = roles[idx]
            click.echo(f"\n>>> Possessing avatar: {selected}")
            click.echo("[TODO: Launch TUI with ContextInjector]")
        else:
            click.echo("Invalid selection")
    except (ValueError, KeyboardInterrupt):
        click.echo("\nCancelled")


if __name__ == "__main__":
    run_avatar_select()
