"""
---
Type: Tool
Status: ACTIVE
Version: 1.1.0
Owner: "@Builder"
Layer: L0
Summary: bos init — Interactive B-OS onboarding wizard (PRD-003) with --wizard step-by-step flow.
Tags:
  - cli
  - onboarding
  - init
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""

from __future__ import annotations

import argparse
import json
import os
import socket
import subprocess
import time
from pathlib import Path
from typing import Any, Protocol

import click

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# InitCmd ≡ Module
# 功能 ⊢ {Handle_Init, Detect_Context, Print_Banner, Write_Marker, Wizard_Flow}
# Target: first "wow" moment ≤60 seconds
# =============================================================================

# ---------------------------------------------------------------------------
# Module-level root / marker — tests may monkeypatch these
# ---------------------------------------------------------------------------
PROJECT_ROOT: Path = Path(os.environ.get("BOS_ROOT", Path(__file__).resolve().parents[2]))
MARKER_FILE: Path = PROJECT_ROOT / "config" / ".bos_initialized"
_INIT_CLUSTER_OPERATIONAL_ERRORS = (
    AttributeError,
    LookupError,
    OSError,
    RuntimeError,
    TypeError,
    ValueError,
)
_INIT_CLUSTER_SUPPORTED_ERROR_MODULE_PREFIXES = (
    "builtins",
    "organs.D_Execution.organs.swarm_lifecycle_manager",
)


class _StatusValueLike(Protocol):
    value: str


class _DoctorReportLike(Protocol):
    overall_status: _StatusValueLike
    passed: int
    warned: int
    failed: int


class _SystemDoctorLike(Protocol):
    def run(self) -> _DoctorReportLike: ...


def _is_supported_init_cluster_error(exc: BaseException) -> bool:
    module_name = type(exc).__module__
    return any(
        module_name == prefix or module_name.startswith(f"{prefix}.")
        for prefix in _INIT_CLUSTER_SUPPORTED_ERROR_MODULE_PREFIXES
    )


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------


def _detect_project_context(root: Path | None = None) -> dict[str, Any]:
    """Detect domains, roles, and plugins present in the project tree."""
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
        roles = [p.name for p in roles_dir.glob("*.md")] + [
            p.name for p in roles_dir.glob("*.yaml")
        ]
    else:
        roles = []

    # Plugins: config/plugins/ entries
    plugins_dir = root / "config" / "plugins"
    if plugins_dir.exists():
        plugins = [p.name for p in plugins_dir.iterdir()]
    else:
        plugins = []

    return {
        "domains": domains,
        "domain_count": len(domains),
        "role_count": len(roles),
        "plugin_count": len(plugins),
    }


def _get_system_doctor() -> _SystemDoctorLike:
    """Lazy-load the diagnostics entrypoint so tests can patch a stable seam."""
    from nucleus.Z_Spore.interfaces.diagnostics import get_system_doctor  # noqa: PLC0415

    return get_system_doctor()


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
# ISC-3/4: Step-by-step wizard flow (1/4 → 2/4 → 3/4 → 4/4)
# ---------------------------------------------------------------------------


def _run_wizard(args: argparse.Namespace) -> None:
    """Interactive step-by-step wizard: 4 labeled steps with next-command hints."""

    # ── Step 1/4: Welcome & Node Identity ─────────────────────────────────
    click.echo()
    click.echo(click.style("═" * 50, fg="cyan"))
    click.echo(click.style("  Step 1/4 — Welcome & Node Identity", fg="cyan", bold=True))
    click.echo(click.style("═" * 50, fg="cyan"))
    click.echo()
    click.echo("  Welcome to SharedBrain B-OS! This wizard will guide you through")
    click.echo("  the initial setup in under 60 seconds.")
    click.echo()
    click.echo(click.style("  📌 Copy-paste ready:", fg="yellow", bold=True))
    click.echo()
    click.echo("    " + click.style("bos init --wizard", fg="green") + "   ← you are here")
    click.echo("    " + click.style("bos daemon start", fg="green") + "      ← next step")
    click.echo()
    click.echo()

    default_node_id = os.environ.get("BOS_NODE_ID") or f"node-{socket.gethostname()}-{os.getpid()}"
    node_id = click.prompt(
        click.style("  Node ID", fg="cyan") + " (press Enter for default)",
        default=default_node_id,
        show_default=False,
    )

    click.echo()
    click.echo(click.style(f"  ✅ Step 1/4 complete — Node ID: {node_id}", fg="green"))
    click.echo()

    # ── Step 2/4: LLM Provider ───────────────────────────────────────────────
    click.echo(click.style("═" * 50, fg="cyan"))
    click.echo(click.style("  Step 2/4 — LLM Provider Configuration", fg="cyan", bold=True))
    click.echo(click.style("═" * 50, fg="cyan"))
    click.echo()
    click.echo("  Configure the LLM backend that B-OS will use for inference.")
    click.echo()

    default_ollama = os.environ.get("OLLAMA_BASE_URL") or "http://localhost:11434"
    ollama_url = click.prompt(
        click.style("  Ollama URL", fg="cyan") + " (press Enter for default)",
        default=default_ollama,
        show_default=False,
    )

    click.echo()
    click.echo("  📌 Next steps (copy-paste):")
    click.echo()
    click.echo("    " + click.style(f'export OLLAMA_BASE_URL="{ollama_url}"', fg="yellow"))
    click.echo(
        "    " + click.style("bos daemon start", fg="green") + "        ← after finishing wizard"
    )
    click.echo()
    click.echo()

    # Save intermediate config
    config_data = {
        "node_id": node_id,
        "ollama_url": ollama_url,
        "configured_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    config_file = PROJECT_ROOT / "config" / "node_identity.json"
    config_file.parent.mkdir(parents=True, exist_ok=True)
    config_file.write_text(json.dumps(config_data, indent=2))
    click.echo(
        click.style("  ✅ Step 2/4 complete — saved to config/node_identity.json", fg="green")
    )
    click.echo()

    # ── Step 3/4: System Health Check ───────────────────────────────────────
    click.echo(click.style("═" * 50, fg="cyan"))
    click.echo(click.style("  Step 3/4 — System Health Check", fg="cyan", bold=True))
    click.echo(click.style("═" * 50, fg="cyan"))
    click.echo()
    click.echo("  Running automated diagnostics...")
    click.echo()

    doctor_passed = 0
    doctor_warned = 0
    doctor_failed = 0
    doctor_status = "skipped"

    try:
        doctor = _get_system_doctor()
        report = doctor.run()
        doctor_passed = report.passed
        doctor_warned = report.warned
        doctor_failed = report.failed
        doctor_status = report.overall_status.value

        icon = "✅" if doctor_status == "pass" else "⚠️"
        click.echo(
            f"  {icon} Health Check: {doctor_status.upper()} "
            f"( {doctor_passed} pass / {doctor_warned} warn / {doctor_failed} fail )"
        )
    except (subprocess.SubprocessError, OSError, ImportError) as exc:
        click.echo(click.style(f"  ⚠️  Health check skipped: {exc}", fg="yellow"))
        click.echo("  (This is non-fatal — you can run 'bos doctor' manually later)")
        click.echo()
        click.echo("  📌 Fix common issues:")
        click.echo("    pip install -r requirements.txt    # install missing deps")
        click.echo("    bos doctor --verbose              # detailed diagnostics")

    click.echo()
    click.echo(click.style("  ✅ Step 3/4 complete", fg="green"))
    click.echo()

    # ── Step 4/4: Next Steps ───────────────────────────────────────────────
    click.echo(click.style("═" * 50, fg="green"))
    click.echo(click.style("  Step 4/4 — Your Next Steps", fg="green", bold=True))
    click.echo(click.style("═" * 50, fg="green"))
    click.echo()
    click.echo("  🚀 B-OS is ready! Here is your personalised quick-start:")
    click.echo()

    # Detect project context
    ctx = _detect_project_context()
    if ctx["domain_count"] > 0:
        domain_preview = ", ".join(ctx["domains"][:3])
        if ctx["domain_count"] > 3:
            domain_preview += f" ... (+{ctx['domain_count'] - 3} more)"
        click.echo(f"  📦 Detected: {ctx['domain_count']} domain(s)  ({domain_preview})")
    if ctx["role_count"] > 0:
        click.echo(f"  🎭 Detected: {ctx['role_count']} role(s)")
    if ctx["plugin_count"] > 0:
        click.echo(f"  🔌 Detected: {ctx['plugin_count']} plugin(s)")

    click.echo()
    click.echo(click.style("  Next commands to run (copy-paste ready):", fg="yellow", bold=True))
    click.echo()
    click.echo(
        "    "
        + click.style("bos daemon start", fg="green")
        + "     # ← START HERE: launch the cognitive engine"
    )
    click.echo("    " + click.style("bos status", fg="green") + "           # check system health")
    click.echo(
        "    " + click.style("bos health", fg="green") + "           # verify CLI dependencies"
    )
    click.echo(
        "    " + click.style("bos help", fg="green") + "            # full command reference"
    )
    click.echo()
    click.echo("  Advanced:")
    click.echo("    " + click.style("bos task list", fg="blue") + "        # list recent tasks")
    click.echo("    " + click.style("bos swarm radar", fg="blue") + "      # view active workers")
    click.echo("    " + click.style("bos dashboard", fg="blue") + "        # live TUI dashboard")
    click.echo()

    # ── Write marker file ─────────────────────────────────────────────────────
    marker_file = MARKER_FILE
    marker_file.parent.mkdir(parents=True, exist_ok=True)
    marker_data: dict[str, Any] = {
        "initialized_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "context": {
            "domain_count": ctx["domain_count"],
            "role_count": ctx["role_count"],
            "plugin_count": ctx["plugin_count"],
            "domains": ctx["domains"],
        },
        "doctor_status": doctor_status,
        "doctor_passed": doctor_passed,
        "doctor_warned": doctor_warned,
        "doctor_failed": doctor_failed,
        "cluster_mode": False,
        "bootstrap_nodes": [],
        "wizard_completed": True,
    }
    marker_file.write_text(json.dumps(marker_data, indent=2))
    click.echo()
    click.echo(
        click.style(
            "  ✅ Setup complete! B-OS initialized in ~{elapsed}s.".format(elapsed="<60"),
            fg="green",
            bold=True,
        )
    )
    click.echo()


# ---------------------------------------------------------------------------
# Preset configuration helpers
# ---------------------------------------------------------------------------


def _apply_preset(preset_name: str, *, verbose: bool = False, json: bool = False) -> None:
    """
    Load and apply a named configuration preset to the current environment.

    Strategy: env var > preset default > hard-coded default.
    Existing env vars are NEVER overwritten.
    """
    try:
        from nucleus.Z_Microkernel.organs.config.config_loader import (
            ConfigPresetLoader,
        )
    except ImportError as exc:
        if not json:
            click.echo(click.style(f"  ⚠️  Preset loader unavailable: {exc}", fg="yellow"))
        return

    loader = ConfigPresetLoader()
    bos_root = os.environ.get("BOS_ROOT", str(PROJECT_ROOT))

    try:
        preset_data = loader.load_preset(preset_name)
    except (FileNotFoundError, ValueError) as exc:
        if not json:
            click.echo(click.style(f"  ⚠️  Preset error: {exc}", fg="red"))
        return

    if not json:
        desc = loader.get_description(preset_name)
        click.echo(f"  📦 Applying preset: [bold]{preset_name}[/bold]")
        click.echo(f"     {desc}")
        click.echo()

    # Apply defaults to os.environ (env vars already set take precedence)
    applied = loader.apply_to_config_loader(preset_name, bos_root=bos_root)
    missing = loader.validate_required_fields(preset_name)

    if not json:
        if applied:
            click.echo(f"  ✅ Applied {len(applied)} default values from preset.")
        if missing:
            click.echo(
                click.style(
                    f"  ⚠️  Required fields still unset ({len(missing)}): "
                    f"{', '.join(missing)}",
                    fg="yellow",
                )
            )
        else:
            click.echo("  ✅ All required preset fields are set.")
    else:
        import json as _json

        print(
            _json.dumps(
                {
                    "preset": preset_name,
                    "applied_count": len(applied),
                    "missing_required": missing,
                    "applied_keys": list(applied.keys()),
                },
                indent=2,
            )
        )


# ---------------------------------------------------------------------------
# handle_init sub-steps (extracted to reduce C901 complexity)
# ---------------------------------------------------------------------------


def _check_already_initialized(
    marker_file: Path, *, is_auto: bool, is_wizard: bool, is_json: bool,
) -> bool:
    """Return True (and print info) when the system is already initialised."""
    if not marker_file.exists() or is_auto or is_wizard:
        return False
    try:
        marker = json.loads(marker_file.read_text())
        init_date = marker.get("initialized_at", "unknown")
        wizard_done = marker.get("wizard_completed", False)
    except (json.JSONDecodeError, OSError):
        init_date = "unknown"
        wizard_done = False
    if is_json:
        print(
            json.dumps(
                {
                    "status": "success",
                    "message": "Already initialized.",
                    "initialized_at": init_date,
                }
            )
        )
        return True
    click.echo("ℹ️  Already initialized. Use `bos doctor` to check health.")
    click.echo(f"   (Initialized: {init_date})")
    if not wizard_done:
        click.echo()
        click.echo("💡 Tip: Run [cyan]bos init --wizard[/] for guided step-by-step setup!")
    return True


def _configure_node_identity(*, is_auto: bool, is_json: bool) -> dict[str, Any]:
    """Prompt or auto-configure node identity and return config dict."""
    default_node_id = os.environ.get("BOS_NODE_ID") or f"node-{socket.gethostname()}-{os.getpid()}"

    if is_auto or is_json:
        node_id = default_node_id
        ollama_url = os.environ.get("OLLAMA_BASE_URL") or "http://localhost:11434"
        if not is_json:
            click.echo(f"   • Node ID: {node_id}")
            click.echo(f"   • Ollama:  {ollama_url} (or internal fallback)")
    else:
        node_id = click.prompt("   • Enter Node ID", default=default_node_id)
        ollama_url = click.prompt("   • Enter Ollama API URL", default="http://localhost:11434")

    config_data: dict[str, Any] = {
        "node_id": node_id,
        "ollama_url": ollama_url,
        "configured_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    config_file = PROJECT_ROOT / "config" / "node_identity.json"
    config_file.parent.mkdir(parents=True, exist_ok=True)
    config_file.write_text(json.dumps(config_data, indent=2))
    if not is_json:
        click.echo("   ✅ Configuration saved to config/node_identity.json")
    return config_data


def _verify_deps_inline(*, is_json: bool, is_auto: bool) -> None:
    """Quick dependency verification for interactive (non-auto) mode."""
    if is_json or is_auto:
        return
    req_file = PROJECT_ROOT / "requirements.txt"
    if not req_file.exists():
        return
    click.echo("   📦 Verifying core dependencies...")
    try:
        import fastapi  # noqa: F401
        import uvicorn  # noqa: F401

        click.echo("   ✅ Dependencies verified.")
    except ImportError:
        click.echo(
            "   ⚠️  Some dependencies missing. Run: [white]pip install -r requirements.txt[/]"
        )
        click.echo("   💡 Tip: bos doctor can show which dependencies are missing")


def _run_inline_doctor(*, is_json: bool, is_verbose: bool) -> Any:
    """Run bos doctor inline; return the report (or None on failure)."""
    if not is_json:
        click.echo("🩺 Running system health check...")
    report = None
    try:
        doctor = _get_system_doctor()
        report = doctor.run()
        if not is_json:
            status_icon = "✅" if report.overall_status.value == "pass" else "⚠️"
            click.echo(
                f"   {status_icon} Overall: {report.overall_status.value.upper()} — "
                f"{report.passed} pass, {report.warned} warn, {report.failed} fail"
            )
    except (subprocess.SubprocessError, OSError, ImportError) as exc:
        if not is_json:
            click.echo(f"   ⚠️  Doctor check skipped: {exc}")
            if is_verbose:
                import traceback

                traceback.print_exc()
    if not is_json:
        click.echo()
    return report


def _print_cluster_success(
    cluster_status: dict[str, Any], bootstrap_nodes: list[str],
) -> None:
    """Display cluster initialization success details."""
    connectivity = cluster_status.get("connectivity", {})
    state = connectivity.get("state", "unknown")
    click.echo(f"   ✅ Cluster initialized (state: {state.upper()})")
    if bootstrap_nodes:
        click.echo(f"   • Bootstrap nodes: {', '.join(bootstrap_nodes)}")
    discovered = cluster_status.get("nodes", {})
    if discovered:
        click.echo(f"   • Discovered peers: {len(discovered)}")


def _handle_cluster_operational_error(
    exc: Exception, *, is_json: bool, is_verbose: bool,
) -> None:
    """Handle operational errors during cluster init."""
    if not _is_supported_init_cluster_error(exc):
        raise exc
    if not is_json:
        click.echo(f"   ⚠️  Cluster init error: {exc}")
        if is_verbose:
            import traceback

            traceback.print_exc()


def _init_cluster_mode(
    args: argparse.Namespace, *, is_json: bool, is_verbose: bool,
    bootstrap_nodes: list[str],
) -> dict[str, Any] | None:
    """Initialize cluster mode if requested; return cluster_status or None."""
    if not is_json:
        click.echo("🌐 Initializing cluster mode...")
    cluster_status: dict[str, Any] | None = None
    try:
        from organs.D_Execution.organs.swarm_lifecycle_manager import (
            SwarmLifecycleManager,  # noqa: PLC0415
        )

        manager = SwarmLifecycleManager()
        success = manager.init_cluster(bootstrap_nodes if bootstrap_nodes else None)
        cluster_status = manager.get_cluster_status()
        if not is_json:
            if success:
                _print_cluster_success(cluster_status, bootstrap_nodes)
            else:
                click.echo("   ⚠️  Cluster initialization failed")
    except ImportError:
        if not is_json:
            click.echo("   ⚠️  SwarmLifecycleManager not available (cluster mode skipped)")
    except _INIT_CLUSTER_OPERATIONAL_ERRORS as exc:
        _handle_cluster_operational_error(exc, is_json=is_json, is_verbose=is_verbose)
    if not is_json:
        click.echo()
    return cluster_status


def _print_context_summary(ctx: dict[str, Any], *, is_json: bool) -> None:
    """Print project context summary."""
    if is_json:
        return
    domain_preview = ", ".join(ctx["domains"][:3])
    if ctx["domain_count"] > 3:
        domain_preview += "..."
    click.echo(f"   • Domains:  {ctx['domain_count']}  ({domain_preview})")
    click.echo(f"   • Roles:    {ctx['role_count']}")
    click.echo(f"   • Plugins:  {ctx['plugin_count']}")
    click.echo()


# ---------------------------------------------------------------------------
# Public command entry-point
# ---------------------------------------------------------------------------


def handle_init(args: argparse.Namespace) -> None:
    """Interactive B-OS onboarding wizard. Target: first wow ≤60s. (RFC-028 Aligned)"""
    t0 = time.monotonic()
    is_json = getattr(args, "json", False)
    is_wizard = getattr(args, "wizard", False)
    is_auto = getattr(args, "auto", False) or (os.environ.get("BOS_NON_INTERACTIVE") == "1")
    is_cluster = getattr(args, "cluster", False)
    is_verbose = getattr(args, "verbose", False) or os.environ.get("BOS_VERBOSE") == "1"
    bootstrap_nodes = getattr(args, "bootstrap", [])
    preset_name: str | None = getattr(args, "preset", None)

    if preset_name:
        _apply_preset(preset_name, verbose=is_verbose, json=is_json)

    marker_file: Path = MARKER_FILE

    if is_wizard and not is_json:
        _run_wizard(args)
        return

    if _check_already_initialized(marker_file, is_auto=is_auto, is_wizard=is_wizard, is_json=is_json):
        return

    # ── First run ────────────────────────────────────────────────────────────
    if not is_json:
        _print_welcome_banner()
        if is_auto:
            click.echo("⚡ Running AUTOMATED initialization...")
        else:
            click.echo("⚙️  Initial Configuration:")

    config_data = _configure_node_identity(is_auto=is_auto, is_json=is_json)
    _verify_deps_inline(is_json=is_json, is_auto=is_auto)
    if not is_json:
        click.echo()

    # Detect project context
    ctx = _detect_project_context()
    _print_context_summary(ctx, is_json=is_json)

    report = _run_inline_doctor(is_json=is_json, is_verbose=is_verbose)

    # Show next steps
    if not is_json:
        click.echo("🚀 [bold]B-OS IS READY TO SERVE[/bold]")
        click.echo("   • bos daemon start  — Start the cognitive engine")
        click.echo('   • bos ask "Hi"      — Chat with B-OS')
        click.echo("   • bos status        — Monitor system state")
        click.echo("   • bos init --wizard — Guided step-by-step setup (first time)")
        click.echo()

    # Cluster initialization
    cluster_status = None
    if is_cluster:
        cluster_status = _init_cluster_mode(
            args, is_json=is_json, is_verbose=is_verbose, bootstrap_nodes=bootstrap_nodes,
        )

    # Write marker file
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
        "cluster_mode": is_cluster,
        "bootstrap_nodes": bootstrap_nodes if is_cluster else [],
    }
    marker_file.write_text(json.dumps(marker_data, indent=2))

    elapsed = time.monotonic() - t0

    if is_json:
        print(
            json.dumps(
                {
                    "status": "success",
                    "message": "B-OS initialized.",
                    "elapsed_s": round(elapsed, 2),
                    "config": config_data,
                    "context": ctx,
                    "doctor_status": marker_data["doctor_status"],
                }
            )
        )
    else:
        click.echo(f"✅ B-OS initialized in {elapsed:.1f}s — you're ready to go!")
