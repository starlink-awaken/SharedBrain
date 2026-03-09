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
import time
from pathlib import Path

# ---------------------------------------------------------------------------
# Module-level root / marker — tests may monkeypatch these
# ---------------------------------------------------------------------------
PROJECT_ROOT: Path = Path(__file__).resolve().parents[2]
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
    print()
    print("=" * width)
    print("  🧠  B-OS — Your AI Cognitive Operating System")
    print("=" * width)
    print()
    print("  Welcome to SharedBrain B-OS!")
    print("  A distributed, role-aware AI operating system")
    print("  that thinks, learns, and acts on your behalf.")
    print()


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
        print("ℹ️  Already initialized. Run `bos doctor` to check health.")
        print(f"   (Initialized: {init_date})")
        return

    # ── First run ────────────────────────────────────────────────────────────
    _print_welcome_banner()

    # Step 1 – Detect project context
    print("🔍 Detecting project context...")
    ctx = _detect_project_context()
    domain_preview = ", ".join(ctx["domains"][:3])
    if ctx["domain_count"] > 3:
        domain_preview += "..."
    print(f"   • Domains:  {ctx['domain_count']}  ({domain_preview})")
    print(f"   • Roles:    {ctx['role_count']}")
    print(f"   • Plugins:  {ctx['plugin_count']}")
    print()

    # Step 2 – Run bos doctor inline
    print("🩺 Running system health check...")
    report = None
    try:
        from nucleus.interfaces.diagnostics import get_system_doctor  # noqa: PLC0415

        doctor = get_system_doctor()
        report = doctor.run()
        status_icon = "✅" if report.overall_status.value == "pass" else "⚠️"
        print(
            f"   {status_icon} Overall: {report.overall_status.value.upper()} — "
            f"{report.passed} pass, {report.warned} warn, {report.failed} fail"
        )
    except Exception as exc:  # noqa: BLE001
        print(f"   ⚠️  Doctor check skipped: {exc}")
    print()

    # Step 3 – Show next steps
    print("🚀 Next steps:")
    print("   • bos possess       — Activate an AI role")
    print("   • bos plugin list   — Browse available plugins")
    print("   • bos memory tiers  — Explore memory architecture")
    print("   • bos status        — Check system status")
    print()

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
    print(f"✅ B-OS initialized in {elapsed:.1f}s — you're ready to go!")
