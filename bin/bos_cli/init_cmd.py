"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: "@Builder"
Layer: L0
Summary: bos init — Interactive B-OS onboarding wizard (PRD-003).
Tags:
  - cli
  - onboarding
  - init
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""

from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# InitCmd ≡ Module
# 功能 ⊢ {Handle_Init, Detect_Context, Print_Banner, Write_Marker}
# Target: first "wow" moment ≤60 seconds
# =============================================================================
import json
import os
import time
from pathlib import Path

import click

# ---------------------------------------------------------------------------
# Module-level root / marker — tests may monkeypatch these
# ---------------------------------------------------------------------------
PROJECT_ROOT: Path = Path(os.environ.get("BOS_ROOT", Path(__file__).resolve().parents[2]))
MARKER_FILE: Path = PROJECT_ROOT / "config" / ".bos_initialized"


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------


def _detect_project_context(root: Path | None = None) -> dict:
    """Detect domains, roles, and plugins present in the project tree.

    Parameters
    ----------
    root:
        Override project root (useful in tests).  Defaults to
        the module-level ``PROJECT_ROOT``.
    """
    root = root or PROJECT_ROOT

    # Domains: organs/D-* directories
    organs_dir = root / "organs"
    if organs_dir.exists():
        domains = sorted(
            d.name for d in organs_dir.iterdir() if d.is_dir() and d.name.startswith("D-")
        )
    else:
        domains = []

    # Roles: config/roles/*.md and *.yaml
    roles_dir = root / "config" / "roles"
    if roles_dir.exists():
        roles = list(roles_dir.glob("*.md")) + list(roles_dir.glob("*.yaml"))
    else:
        roles = []

    # Plugins: config/plugins/ entries
    plugins_dir = root / "config" / "plugins"
    if plugins_dir.exists():
        plugins = list(plugins_dir.iterdir())
    else:
        plugins = []

    return {
        "domains": domains,
        "domain_count": len(domains),
        "role_count": len(roles),
        "plugin_count": len(plugins),
    }


def _print_welcome_banner() -> None:
    """Print the B-OS ASCII welcome banner with vision statement."""
    width = 62
    click.echo()
    click.echo("=" * width)
    click.echo("  🧠  B-OS — Your AI Cognitive Operating System")
    click.echo("=" * width)
    click.echo()
    click.echo("  Welcome to SharedBrain B-OS!")
    click.echo("  A distributed, role-aware AI operating system")
    click.echo("  that thinks, learns, and acts on your behalf.")
    click.echo()


# ---------------------------------------------------------------------------
# Public command entry-point
# ---------------------------------------------------------------------------


def handle_init(args) -> None:  # noqa: ANN001
    """Interactive B-OS onboarding wizard. Target: first wow ≤60s."""
    t0 = time.monotonic()

    # Resolve marker path (supports monkeypatching MARKER_FILE in tests)
    marker_file: Path = MARKER_FILE

    # ── Already initialised? ────────────────────────────────────────────────
    if marker_file.exists():
        try:
            marker = json.loads(marker_file.read_text())
            init_date = marker.get("initialized_at", "unknown")
        except (json.JSONDecodeError, OSError):
            init_date = "unknown"
        click.echo("ℹ️  Already initialized. Run `bos doctor` to check health.")
        click.echo(f"   (Initialized: {init_date})")
        return

    # ── First run ────────────────────────────────────────────────────────────
    _print_welcome_banner()

    # Step 1 – Interactive Config
    click.echo("⚙️  Initial Configuration:")
    
    # 1.1 Node Identity
    import socket
    default_node_id = os.environ.get("BOS_NODE_ID") or f"node-{socket.gethostname()}-{os.getpid()}"
    
    if os.environ.get("BOS_NON_INTERACTIVE") == "1":
        node_id = default_node_id
        ollama_url = os.environ.get("OLLAMA_BASE_URL") or "http://localhost:11434"
        click.echo(f"   • Node ID: {node_id} (Non-interactive)")
        click.echo(f"   • Ollama:  {ollama_url} (Non-interactive)")
    else:
        node_id = click.prompt("   • Enter Node ID", default=default_node_id)
        # 1.2 LLM Configuration
        ollama_url = click.prompt("   • Enter Ollama API URL", default="http://localhost:11434")
    
    config_data = {
        "node_id": node_id,
        "ollama_url": ollama_url,
        "configured_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    }
    
    config_file = PROJECT_ROOT / "config" / "node_identity.json"
    config_file.parent.mkdir(parents=True, exist_ok=True)
    config_file.write_text(json.dumps(config_data, indent=2))
    click.echo(f"   ✅ Configuration saved to config/node_identity.json")
    click.echo()

    # Step 2 – Detect project context
    ctx = _detect_project_context()
    domain_preview = ", ".join(ctx["domains"][:3])
    if ctx["domain_count"] > 3:
        domain_preview += "..."
    click.echo(f"   • Domains:  {ctx['domain_count']}  ({domain_preview})")
    click.echo(f"   • Roles:    {ctx['role_count']}")
    click.echo(f"   • Plugins:  {ctx['plugin_count']}")
    click.echo()

    # Step 2 – Run bos doctor inline
    click.echo("🩺 Running system health check...")
    report = None
    try:
        from nucleus.interfaces.diagnostics import get_system_doctor  # noqa: PLC0415

        doctor = get_system_doctor()
        report = doctor.run()
        status_icon = "✅" if report.overall_status.value == "pass" else "⚠️"
        click.echo(f"   {status_icon} Overall: {report.overall_status.value.upper()} — "
            f"{report.passed} pass, {report.warned} warn, {report.failed} fail")
    except (subprocess.SubprocessError, OSError, ImportError) as exc:
        click.echo(f"   ⚠️  Doctor check skipped: {exc}")
    click.echo()

    # Step 3 – Show next steps
    click.echo("🚀 Next steps:")
    click.echo("   • bos possess       — Activate an AI role")
    click.echo("   • bos plugin list   — Browse available plugins")
    click.echo("   • bos memory tiers  — Explore memory architecture")
    click.echo("   • bos status        — Check system status")
    click.echo()

    # Step 4 – Write marker file
    marker_file.parent.mkdir(parents=True, exist_ok=True)
    marker_data: dict = {
        "initialized_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "context": {
            "domain_count": ctx["domain_count"],
            "role_count": ctx["role_count"],
            "plugin_count": ctx["plugin_count"],
            "domains": ctx["domains"],
        },
        "doctor_status": report.overall_status.value if report is not None else "skipped",
    }
    marker_file.write_text(json.dumps(marker_data, indent=2))

    elapsed = time.monotonic() - t0
    click.echo(f"✅ B-OS initialized in {elapsed:.1f}s — you're ready to go!")
