from __future__ import annotations

"""
---
Type: Command
Status: ACTIVE
Layer: L3
Domain: D-Execution
Owner: '@Prime'
Created: '2026-03-09'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Avatar ≡ Module
# 内涵 ≝ {Avatar}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, Avatar)}
# 功能 ⊢ {Init_Avatar, Execute_Avatar, Validate_Avatar}
# =============================================================================



import click

try:
    from .bootstrap import PROJECT_ROOT
except ImportError:  # pragma: no cover - standalone script fallback
    from bin.bos_cli.bootstrap import PROJECT_ROOT


def list_roles() -> list[str]:
    roles_dir = PROJECT_ROOT / "config" / "roles"
    if not roles_dir.exists():
        click.echo("No roles directory found")
        return []
    return [f.stem for f in roles_dir.glob("*.md")]


def run_avatar_select() -> None:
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
            click.echo(f"\n>>> 🎭 Possessing avatar: {selected}")
            click.echo(">>> Type /exit to leave possession mode\n")

            try:
                while True:
                    user_input = click.prompt(
                        f"[{selected}]",
                        prompt_suffix=" > ",
                        default="",
                        show_default=False,
                    )
                    if not user_input:
                        continue
                    if user_input.strip() in ("/exit", "/quit", "/q"):
                        click.echo(">>> Releasing avatar.")
                        break
                    # Echo acknowledgment — real LLM routing goes through bos://execution/intent
                    click.echo(f"  [{selected}] Acknowledged: {user_input}")
            except (KeyboardInterrupt, EOFError):
                click.echo("\n>>> Avatar released.")
        else:
            click.echo("Invalid selection")
    except (ValueError, KeyboardInterrupt):
        click.echo("\nCancelled")


if __name__ == "__main__":
    run_avatar_select()
