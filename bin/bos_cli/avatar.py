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

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from pathlib import Path

import click


def list_roles():
    roles_dir = Path(__file__).parent.parent / "config" / "roles"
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
