"""
---
Type: Tool
Status: ACTIVE
Version: 1.2.0
Owner: "@Builder"
Layer: L0
Summary: SharedBrain B-OS unified command-line interface (CLI).
Tags:
  - cli
  - toolchain
  - observability
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Main ≡ Module
# 内涵 ≝ {Main}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, Main)}
# 功能 ⊢ {Init_Main, Execute_Main, Validate_Main}
# =============================================================================

if __name__ == "__main__" and __package__ is None:
    import os as _os
    import runpy as _runpy
    import sys as _sys
    # main.py lives at <repo>/bin/bos_cli/main.py — repo root is 3 levels up
    _repo = _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
    _sys.path.insert(0, _repo)
    _runpy.run_module("bin.bos_cli.main", run_name="__main__", alter_sys=True)

import argparse
import json
import os
import sys

import yaml

from .api_client import DaemonConnectionError, bos_call, make_request

# Local imports
from .ask import handle_ask, register_ask_parser
from .committee import handle_committee, register_committee_parser
from .conductor_cmd import handle_conductor, register_conductor_parser
from .daemon_cmd import register_daemon_parser  # UX-01: bos daemon subcommand
from .doctor import handle_doctor, register_doctor_parser
from .federation import (
    handle_federation_connect,
    handle_federation_disconnect,
    handle_federation_ping,
    handle_federation_status,
    register_federation_parser,
)
from .harness import handle_harness_level, handle_harness_status, register_harness_parser
from .init_cmd import handle_init
from .memory import register_memory_parser
from .migrate import handle_migrate, register_migrate_parser
from .plugin import (
    handle_plugin_info,
    handle_plugin_install,
    handle_plugin_list,
    handle_plugin_publish,
    handle_plugin_remove,
    handle_plugin_search,
    register_plugin_parser,
)
from .plugins import handle_plugin_demo, register_plugins_parser
from .roles import handle_roles_info, handle_roles_list, register_roles_parser
from .status import handle_bos_status  # Phase 10B global health dashboard
from .task_watch import handle_task_list as handle_task_list_watch
from .task_watch import handle_task_watch
from .tenant import (
    handle_tenant_create,
    handle_tenant_info,
    handle_tenant_list,
    handle_tenant_reset,
    handle_tenant_set_quota,
    register_tenant_parser,
)
from .ui import console, create_table, print_error, print_info, print_success, print_warning
from .workflow_cmd import handle_workflow, register_workflow_parser

__version__ = "1.2.0"
SESSION_FILE = os.path.join(os.getcwd(), ".bos_session")

# Exit codes (POSIX convention)
EXIT_OK = 0
EXIT_ERROR = 1
EXIT_USAGE = 2


def _extract_error_message(payload: dict[str, object], default: str = "Unknown error") -> str:
    error = payload.get("error")
    if isinstance(error, dict):
        message = error.get("message")
        if isinstance(message, str) and message:
            return message
    message = payload.get("message")
    if isinstance(message, str) and message:
        return message
    return default


def _extract_error_hint(payload: dict[str, object]) -> str | None:
    error = payload.get("error")
    if isinstance(error, dict):
        hint = error.get("hint")
        if isinstance(hint, str) and hint:
            return hint
    return None


def _print_error_payload(payload: dict[str, object], default: str = "Unknown error") -> None:
    print_error(_extract_error_message(payload, default))
    hint = _extract_error_hint(payload)
    if hint:
        print_info(hint)


def handle_version(args) -> None:  # noqa: ARG001
    """Print B-OS version information."""
    import json as _json
    from pathlib import Path as _Path

    vf = _Path(__file__).parent.parent.parent / "version.json"
    try:
        data = _json.loads(vf.read_text())
        print(f"B-OS v{data['version']} ({data.get('epoch', 'Beta')})")
        print(f"Phase:  {data.get('phase', 'Unknown')}")
        print(f"Status: {data.get('status', 'ACTIVE')}")
    except (OSError, KeyError, ValueError):  # version.json absent or malformed
        try:
            import importlib.metadata as _meta
            print(f"bos-cli {_meta.version('sharedbrain-bos')}")
        except (ImportError, AttributeError, ValueError):  # package metadata unavailable
            print(f"bos-cli {__version__}")


def handle_status(args):
    try:
        data = make_request("/health")
        if data.get("status") == "error":
            _print_error_payload(data, "Failed to fetch daemon health")
            return

        if getattr(args, "json", False) is True:
            import json as _json
            print(_json.dumps(data, indent=2))
            return

        console.rule("[bold cyan]B-OS System Status")

        console.print(f"🧠 [bold]Kernel Status:[/] {data.get('status', 'UNKNOWN')}")
        uptime = data.get("components", {}).get("daemon", {}).get("uptime_seconds", 0)
        console.print(f"⏱️  [bold]Uptime:[/] {float(uptime):.1f}s")

        comps = data.get("components", {})
        table = create_table("Subsystems", ["Component", "Status", "Details"])
        for k, v in comps.items():
            status = v.get("status", "UNKNOWN")
            status_fmt = (
                f"[green]{status}[/]" if status in ("ACTIVE", "healthy", "ok") else f"[red]{status}[/]"
            )
            details = str(v.get("detail", v.get("details", "")))
            table.add_row(k, status_fmt, details)

        console.print(table)

    except DaemonConnectionError as e:
        _print_error_payload(e.to_payload(), "Daemon unreachable")
        print_info("Ensure the daemon is running: bos daemon start")
        print_info("Check logs at logs/bos.log for details")  # noqa: C901
        print_info("Try: bos doctor — for automated diagnostics and dependency checks")
    """Offline health check — verifies CLI dependencies and config (no daemon required).

    With ``--verbose``: also shows fast-path daemon reachability details plus
    the local SLO latency summary and alerting status.
    """
    import importlib
    import time
    t0 = time.monotonic()
    issues = []

    required_modules = ["yaml", "rich", "httpx"]
    for mod in required_modules:
        try:
            importlib.import_module(mod)
        except ImportError:
            issues.append(f"Missing dependency: {mod}")

    # Check BOS_ROOT
    bos_root = os.environ.get("BOS_ROOT", os.getcwd())
    if not os.path.isdir(os.path.join(bos_root, "nucleus")):
        issues.append(f"nucleus/ directory not found under BOS_ROOT={bos_root}")
    if not os.path.isdir(os.path.join(bos_root, "organs")):
        issues.append(f"organs/ directory not found under BOS_ROOT={bos_root}")

    # Check daemon reachability using the same BOS RPC path that daemon-backed
    # CLI commands depend on. The HTTP health endpoint can be slower than the
    # RPC plane, so probing RPC gives users a more truthful answer.
    daemon_probe: dict[str, object] | None = None
    try:
        daemon_probe = make_request(
            "/bos/rpc",
            method="POST",
            payload={"uri": "bos://execution/task/list", "params": {}},
        )
        daemon_ok = True
    except DaemonConnectionError:
        daemon_ok = False

    console.rule("[bold cyan]B-OS CLI Health Check")

    # Record the elapsed health-check latency into the SLO dashboard so that
    # --verbose can surface real P50/P95/P99 values (TD-015).
    _elapsed_ms = (time.monotonic() - t0) * 1000
    try:
        import sys as _sys

        _bos_root_slo = os.environ.get("BOS_ROOT", os.getcwd())
        if _bos_root_slo not in _sys.path:
            _sys.path.insert(0, _bos_root_slo)
        from organs.D_Monitoring.slo_dashboard import (
            get_slo_dashboard as _get_slo,  # type: ignore[import]
        )

        _get_slo().record("bos_health", _elapsed_ms)
    except (ImportError, AttributeError, RuntimeError):  # SLO recording is best-effort
        pass  # non-fatal: D-Monitoring may not be loaded

    if getattr(args, "json", False) is True:
        import json as _json
        output = {
            "status": "ok" if not issues else "error",
            "issues": issues,
            "daemon_reachable": daemon_ok,
            "bos_root": bos_root,
            "version": __version__,
        }
        print(_json.dumps(output, indent=2))
        if issues:
            sys.exit(EXIT_ERROR)
        return

    if issues:
        for issue in issues:
            print_error(issue)
        print_info("Run: bos doctor — for a detailed system self-diagnosis")
        print_info("Run: pip install -r requirements/core.txt — to fix missing packages")
        console.print(
            f"\n[yellow]Daemon reachable:[/] {'[green]YES[/]' if daemon_ok else '[yellow]NO (offline mode)[/]'}"
        )
        sys.exit(EXIT_ERROR)
    else:
        print_success("All CLI dependencies satisfied")
        console.print(
            f"[info]Daemon reachable:[/] {'[green]YES[/]' if daemon_ok else '[yellow]NO (offline mode)[/]'}"
        )
        console.print(f"[info]BOS_ROOT:[/] {bos_root}")
        console.print(f"[info]CLI version:[/] {__version__}")

    # ------------------------------------------------------------------
    # --verbose: extended daemon vitals + SLO + alerts
    # ------------------------------------------------------------------
    verbose = getattr(args, "verbose", False)
    if not verbose:
        return

    console.rule("[bold cyan]Verbose Health Details")

    # Daemon vitals via BOS RPC. Keep verbose mode on the fast path so it does
    # not hang behind slow daemon health endpoints.
    if daemon_ok:
        task_count = 0
        if isinstance(daemon_probe, dict):
            data = daemon_probe.get("data")
            if isinstance(data, list):
                task_count = len(data)
        console.print("[info]RPC endpoint:[/]    reachable")
        console.print(f"[info]Known tasks:[/]     {task_count}")
    else:
        print_warning("Daemon offline — skipping RPC-backed details")

    # SLO dashboard summary (in-process singleton)
    try:
        import sys as _sys

        _bos_root = os.environ.get("BOS_ROOT", os.getcwd())
        if _bos_root not in _sys.path:
            _sys.path.insert(0, _bos_root)
        from organs.D_Monitoring.slo_dashboard import get_slo_dashboard  # type: ignore[import]

        dashboard = get_slo_dashboard()
        # Show bos_health window with real percentiles
        _win = dashboard.get_window("bos_health")
        if _win and _win.count > 0:
            console.print("\n[bold]SLO Health-Check Latency:[/]")
            console.print(
                f"  P50: {_win.p50:.1f} ms  |  P95: {_win.p95:.1f} ms  |  P99: {_win.p99:.1f} ms  |  N={_win.count}"
            )
        summary = dashboard.summary()
        if summary:
            console.print("\n[bold]SLO Latency Summary:[/]")
            console.print(dashboard.render_panel())
        else:
            console.print("[info]SLO:[/] no latency data recorded yet")
    except Exception as exc:  # noqa: BLE001
        console.print(f"[info]SLO:[/] unavailable ({exc})")
        print_info("Hint: SLO module may not be installed — check organs/D_Monitoring/")

    # Alert status via alerting module
    try:
        from organs.D_Monitoring.alerting import AlertManager  # type: ignore[import]

        console.print("[info]Alert system:[/] module loaded ✓")
        _ = AlertManager  # confirms importability
    except Exception as exc:  # noqa: BLE001
        console.print(f"[info]Alert system:[/] unavailable ({exc})")
        print_info("Hint: alerting module unavailable — check organs/D_Monitoring/alerting.py")


# =============================================================================
# A1 / A2 helpers — Role Browser & Capability Guidance
# =============================================================================


def _scan_role_files(bos_root: str) -> list:
    """Scan standard role directories for *.yaml / *.yml files."""
    import glob as _glob

    candidates = [
        os.path.join(bos_root, "roles"),
        os.path.join(bos_root, "config", "roles"),
        os.path.join(bos_root, "data", "roles"),
    ]
    found = []
    for directory in candidates:
        if os.path.isdir(directory):
            for ext in ("*.yaml", "*.yml"):
                found.extend(_glob.glob(os.path.join(directory, "**", ext), recursive=True))
                found.extend(_glob.glob(os.path.join(directory, ext)))
    # Deduplicate preserving insertion order
    seen: set = set()
    unique = []
    for f in found:
        norm = os.path.normpath(f)
        if norm not in seen:
            seen.add(norm)
            unique.append(norm)
    return unique


def _parse_role_meta(path: str) -> dict:
    """Parse a role YAML file and extract display metadata."""
    try:
        with open(path) as fh:
            data = yaml.safe_load(fh) or {}
    except (OSError, AttributeError, yaml.YAMLError) as _ye:  # file-read or YAML parse error, return stub
        return {
            "role_id": os.path.basename(path),
            "persona": "?",
            "capabilities": [],
            "constraints": [],
            "ttl": "?",
            "path": path,
        }

    if not isinstance(data, dict):
        data = {}

    identity = data.get("identity", {}) if isinstance(data.get("identity"), dict) else {}
    role_id = identity.get("role_id", os.path.splitext(os.path.basename(path))[0])
    persona = identity.get("persona", identity.get("name", "—"))
    ttl = str(identity.get("ttl", data.get("ttl", "∞")))

    raw_caps = data.get("capabilities", [])
    if isinstance(raw_caps, dict):
        caps: list = list(raw_caps.keys())
    elif isinstance(raw_caps, list):
        caps = raw_caps
    else:
        caps = []

    raw_cons = data.get("constraints", [])
    if isinstance(raw_cons, dict):
        constraints: list = list(raw_cons.keys())
    elif isinstance(raw_cons, list):
        constraints = raw_cons
    else:
        constraints = []

    return {
        "role_id": role_id,
        "persona": persona,
        "capabilities": [str(c) for c in caps],
        "constraints": [str(c) for c in constraints],
        "ttl": ttl,
        "path": path,
    }


def _interactive_role_select(role_files: list) -> str | None:
    """Display a table of roles and return the path of the selected role (or None)."""
    metas = [_parse_role_meta(p) for p in role_files]

    # Always render the table first
    table = create_table(
        "Available Roles",
        ["#", "Role ID", "Persona", "Capabilities", "Constraints", "TTL"],
    )
    for i, m in enumerate(metas, start=1):
        caps_str = ", ".join(m["capabilities"][:3]) + ("…" if len(m["capabilities"]) > 3 else "")
        cons_str = ", ".join(m["constraints"][:2]) + ("…" if len(m["constraints"]) > 2 else "")
        table.add_row(
            str(i),
            m["role_id"],
            m["persona"],
            caps_str or "—",
            cons_str or "—",
            m["ttl"],
        )
    console.print(table)

    choices = [f"{m['role_id']}  ({m['persona']})" for m in metas]
    selected_path = None

    # Try InquirerPy (arrow-key selection)
    try:
        from InquirerPy import inquirer  # type: ignore

        answer = inquirer.select(
            message="Select a role to possess:",
            choices=choices,
        ).execute()
        selected_path = role_files[choices.index(answer)]
        return selected_path
    except ImportError:
        pass

    # Try questionary (arrow-key selection)
    try:
        import questionary  # type: ignore

        answer = questionary.select(
            "Select a role to possess:",
            choices=choices,
        ).ask()
        if answer:
            selected_path = role_files[choices.index(answer)]
        return selected_path
    except ImportError:
        pass

    # Fallback: simple numbered prompt
    console.print("[cyan]Enter the number of the role to possess (or 'q' to quit):[/] ", end="")
    try:
        raw = input().strip()
    except (EOFError, KeyboardInterrupt):
        return None
    if raw.lower() in ("q", "quit", ""):
        return None
    try:
        idx = int(raw) - 1
        if 0 <= idx < len(role_files):
            selected_path = role_files[idx]
        else:
            print_error(f"Invalid selection: {raw}")
    except ValueError:
        print_error(f"Invalid input: {raw}")
        print_info("Hint: enter a number from the list — or press q to quit")

    return selected_path


def _cap_to_commands(caps: list, role_id: str) -> list:
    """Map role capabilities to contextual suggested bos commands."""
    commands = [
        'bos task submit --intent "..."',
        "bos swarm radar",
        "bos unpossess",
    ]
    cap_lower = " ".join(caps).lower()
    if any(k in cap_lower for k in ("market_data", "market", "analysis", "analyze")):
        commands.insert(1, 'bos task submit --intent "analyze market trends..."')
    elif any(k in cap_lower for k in ("memory", "recall", "fact")):
        commands.insert(1, f"bos memory query {role_id}")
    elif any(k in cap_lower for k in ("swarm", "worker", "execute")):
        commands.insert(1, 'bos task submit --intent "execute swarm task..."')
    elif any(k in cap_lower for k in ("code", "develop", "build")):
        commands.insert(1, 'bos task submit --intent "write code for..."')
    return commands[:4]


def _print_capability_guidance(
    role_id: str,
    caps: list,
    constraints: list,
    session_id: str,
    ttl: str | None = None,
) -> None:
    """Print a structured capability guidance panel after successful possession."""
    from rich.panel import Panel

    lines = []

    # Section 1: Capabilities
    lines.append("[bold cyan]Capabilities:[/]")
    if caps:
        for cap in caps:
            lines.append(f"  • {cap}")
    else:
        lines.append("  [dim](none defined)[/]")
    lines.append("")

    # Section 2: Constraints
    lines.append("[bold yellow]Constraints:[/]")
    if constraints:
        for con in constraints:
            lines.append(f"  [red]⚠ {con}[/]")
    else:
        lines.append("  [dim](none)[/]")
    lines.append("")

    # Section 3: Available Operations
    lines.append("[bold green]Available Operations:[/]")
    commands = _cap_to_commands(caps, role_id)
    for cmd in commands:
        lines.append(f"  [green]$[/] [bold]{cmd}[/]")
    lines.append("")

    # Section 4: Session
    short_id = (session_id or "")[:12]
    ttl_display = ttl or "∞"
    lines.append("[bold magenta]Session:[/]")
    lines.append(f"  ID: [cyan]{short_id}…[/]")
    lines.append(f"  TTL: {ttl_display}")

    console.print(Panel("\n".join(lines), title=f"🧠 Role Active: {role_id}", border_style="cyan"))



def handle_health(args):  # noqa: C901
    """Offline health check — verifies CLI dependencies and config (no daemon required).

    With ``--verbose``: also shows fast-path daemon reachability details plus
    the local SLO latency summary and alerting status.
    """
    import importlib
    import time
    t0 = time.monotonic()
    issues = []

    required_modules = ["yaml", "rich", "httpx"]
    for mod in required_modules:
        try:
            importlib.import_module(mod)
        except ImportError:
            issues.append(f"Missing dependency: {mod}")

    # Check BOS_ROOT
    bos_root = os.environ.get("BOS_ROOT", os.getcwd())
    if not os.path.isdir(os.path.join(bos_root, "nucleus")):
        issues.append(f"nucleus/ directory not found under BOS_ROOT={bos_root}")
    if not os.path.isdir(os.path.join(bos_root, "organs")):
        issues.append(f"organs/ directory not found under BOS_ROOT={bos_root}")

    # Check daemon reachability using the same BOS RPC path that daemon-backed
    # CLI commands depend on. The HTTP health endpoint can be slower than the
    # RPC plane, so probing RPC gives users a more truthful answer.
    daemon_probe: dict[str, object] | None = None
    try:
        daemon_probe = make_request(
            "/bos/rpc",
            method="POST",
            payload={"uri": "bos://execution/task/list", "params": {}},
        )
        daemon_ok = True
    except DaemonConnectionError:
        daemon_ok = False

    # Record the elapsed health-check latency into the SLO dashboard so that
    # --verbose can surface real P50/P95/P99 values (TD-015).
    _elapsed_ms = (time.monotonic() - t0) * 1000
    try:
        import sys as _sys

        _bos_root_slo = os.environ.get("BOS_ROOT", os.getcwd())
        if _bos_root_slo not in _sys.path:
            _sys.path.insert(0, _bos_root_slo)
        from organs.D_Monitoring.slo_dashboard import (
            get_slo_dashboard as _get_slo,  # type: ignore[import]
        )

        _get_slo().record("bos_health", _elapsed_ms)
    except (ImportError, AttributeError, RuntimeError):  # SLO recording is best-effort
        pass  # non-fatal: D-Monitoring may not be loaded

    if getattr(args, "json", False) is True:
        import json as _json
        output = {
            "status": "ok" if not issues else "error",
            "issues": issues,
            "daemon_reachable": daemon_ok,
            "bos_root": bos_root,
            "version": __version__,
        }
        print(_json.dumps(output, indent=2))
        if issues:
            sys.exit(EXIT_ERROR)
        return

    console.rule("[bold cyan]B-OS CLI Health Check")

    if issues:
        for issue in issues:
            print_error(issue)
        if daemon_ok:
            console.print("[info]Daemon:[/] [green]✅ reachable[/]")
        else:
            console.print("[yellow]⚠️  Daemon:[/] offline  (run: [bold]bos daemon start[/])")
        sys.exit(EXIT_ERROR)
    else:
        print_success("All CLI dependencies satisfied")
        if daemon_ok:
            console.print("[info]Daemon:[/] [green]✅ reachable[/]")
        else:
            console.print("[yellow]⚠️  Daemon:[/] offline  (run: [bold]bos daemon start[/])")
        console.print(f"[info]BOS_ROOT:[/] {bos_root}")
        console.print(f"[info]CLI version:[/] {__version__}")

    # ------------------------------------------------------------------
    # --verbose: extended daemon vitals + SLO + alerts
    # ------------------------------------------------------------------
    verbose = getattr(args, "verbose", False)
    if not verbose:
        return

    console.rule("[bold cyan]Verbose Health Details")

    # Daemon vitals via BOS RPC. Keep verbose mode on the fast path so it does
    # not hang behind slow daemon health endpoints.
    if daemon_ok:
        task_count = 0
        if isinstance(daemon_probe, dict):
            data = daemon_probe.get("data")
            if isinstance(data, list):
                task_count = len(data)
        console.print("[info]RPC endpoint:[/]    reachable")
        console.print(f"[info]Known tasks:[/]     {task_count}")
    else:
        print_warning("Daemon offline — skipping RPC-backed details")

    # SLO dashboard summary (in-process singleton)
    try:
        import sys as _sys

        _bos_root = os.environ.get("BOS_ROOT", os.getcwd())
        if _bos_root not in _sys.path:
            _sys.path.insert(0, _bos_root)
        from organs.D_Monitoring.slo_dashboard import get_slo_dashboard  # type: ignore[import]

        dashboard = get_slo_dashboard()
        # Show bos_health window with real percentiles
        _win = dashboard.get_window("bos_health")
        if _win and _win.count > 0:
            console.print("\n[bold]SLO Health-Check Latency:[/]")
            console.print(
                f"  P50: {_win.p50:.1f} ms  |  P95: {_win.p95:.1f} ms  |  P99: {_win.p99:.1f} ms  |  N={_win.count}"
            )
        summary = dashboard.summary()
        if summary:
            console.print("\n[bold]SLO Latency Summary:[/]")
            console.print(dashboard.render_panel())
        else:
            console.print("[info]SLO:[/] no latency data recorded yet")
    except Exception as exc:  # noqa: BLE001
        console.print(f"[info]SLO:[/] unavailable ({exc})")
        print_info("Hint: SLO module may not be installed — check organs/D_Monitoring/")

    # Alert status via alerting module
    try:
        from organs.D_Monitoring.alerting import AlertManager  # type: ignore[import]

        console.print("[info]Alert system:[/] module loaded ✓")
        _ = AlertManager  # confirms importability
    except Exception as exc:  # noqa: BLE001
        console.print(f"[info]Alert system:[/] unavailable ({exc})")
        print_info("Hint: alerting module unavailable — check organs/D_Monitoring/alerting.py")


# =============================================================================
# A1 / A2 helpers — Role Browser & Capability Guidance
# =============================================================================




def handle_possess(args):
    """Load soul file and create a possession session in the daemon."""

    # --- A1: --list mode (interactive role browser) ---
    if getattr(args, "list", False):
        bos_root = os.environ.get("BOS_ROOT", os.getcwd())
        role_files = _scan_role_files(bos_root)
        if not role_files:
            print_info("No soul files found. Create one in roles/ — see docs/30-user-guides/")
            return
        selected = _interactive_role_select(role_files)
        if selected is None:
            print_info("No role selected.")
            return
        # Mutate args to continue with the selected path
        args.soul_path = selected

    # Validate file existence before attempting to open
    if not args.soul_path:
        print_error("You must provide a soul file path or use --list to browse roles.")
        print_info("Usage: bos possess <path/to/soul.yaml>  |  bos possess --list")
        sys.exit(EXIT_USAGE)

    if not os.path.isfile(args.soul_path):
        print_error(f"Soul file not found: {args.soul_path}")
        print_info("Usage: bos possess <path/to/soul.yaml>")
        sys.exit(EXIT_USAGE)

    try:
        with open(args.soul_path) as f:
            soul_data = yaml.safe_load(f)
    except yaml.YAMLError as e:
        print_error(f"Invalid YAML in soul file: {e}")
        print_info("Hint: validate YAML syntax — check indentation, colons, and quoting")
        sys.exit(EXIT_ERROR)
    except Exception as e:  # noqa: BLE001
        print_error(f"Cannot read soul file: {e}")
        print_info("Try: check file permissions — or use bos possess --list to browse roles")
        sys.exit(EXIT_ERROR)

    # Validate required soul structure
    if not isinstance(soul_data, dict):
        print_error("Soul file must be a YAML mapping (dictionary).")
        sys.exit(EXIT_USAGE)
    if "identity" not in soul_data:
        print_error("Soul file missing required 'identity' key.")
        sys.exit(EXIT_USAGE)

    # --- Local in-process possession (always runs, even without daemon) ---
    soul_caps: list = soul_data.get("capabilities", [])
    if isinstance(soul_caps, dict):
        soul_caps = list(soul_caps.keys())
    soul_constraints: list = soul_data.get("constraints", [])
    if isinstance(soul_constraints, dict):
        soul_constraints = list(soul_constraints.keys())
    soul_ttl: str | None = (
        str(soul_data.get("identity", {}).get("ttl", soul_data.get("ttl", ""))) or None
    )

    try:
        from organs.D_Gateway.organs.possession_manager import PossessionError, PossessionManager

        pm = PossessionManager()
        local_session = pm.enter_possession(soul_data)
        role_ctx = local_session.role_context()
        caps = role_ctx.get("capabilities", soul_caps)
        constraints = role_ctx.get("constraints", soul_constraints)
        print_info(
            f"🧠 Role context: {len(caps)} capability(-ies), {len(constraints)} constraint(s)"
        )
    except PossessionError as e:
        print_error(f"Local possession failed: {e}")
        sys.exit(EXIT_ERROR)
    except ImportError:
        # PossessionManager not available; degrade gracefully
        local_session = None
        caps = soul_caps
        constraints = soul_constraints
        print_warning("PossessionManager unavailable — running in stub mode.")

    # --- Remote pathway: notify daemon (best-effort) ---
    session_id: str | None = local_session.session_id if local_session else None
    role_id: str = soul_data.get("identity", {}).get("role_id", "unknown")

    try:
        result = make_request(
            "/bos/session/create", method="POST", payload={"soul_data": soul_data}
        )
        if result.get("status") == "success":
            # Prefer the daemon-assigned session_id for the SESSION_FILE so that
            # remote components share the same ID.
            session_id = result.get("session_id", session_id)
    except DaemonConnectionError:
        print_error("Daemon unreachable — possession requires the daemon to be running.")
        print_info("Try: bos daemon start — then retry bos possess")
        print_info("Check logs at logs/bos.log for details, or run: bos doctor")
        sys.exit(EXIT_ERROR)
    except Exception as e:  # noqa: BLE001
        print_warning(f"Daemon call failed (non-fatal): {e}")
        print_info("Try: bos daemon start — if you need remote session registration")

    if session_id is None:
        print_error("Could not obtain a session ID (daemon + local both failed).")
        sys.exit(EXIT_ERROR)

    # Save local session context
    with open(SESSION_FILE, "w") as f:
        json.dump({"session_id": session_id, "role_id": role_id}, f)

    print_success(f"🎭 [Possession] Possessed role: {role_id}")
    print_info(f"🔑 Session ID: {session_id}")

    # --- A2: Post-possession capability guidance ---
    _print_capability_guidance(role_id, caps, constraints, session_id, soul_ttl)


def handle_unpossess(args):
    """Exit the current role possession session."""
    if not os.path.isfile(SESSION_FILE):
        print_error("No active possession session found.")
        print_info("Use 'bos possess <soul.yaml>' to start a session.")
        sys.exit(EXIT_USAGE)

    try:
        with open(SESSION_FILE) as f:
            session_data = json.load(f)
    except Exception as e:  # noqa: BLE001
        print_error(f"Failed to read session file: {e}")
        print_info("Hint: session file may be corrupt — delete .bos_session.json and re-possess")
        sys.exit(EXIT_ERROR)

    session_id = session_data.get("session_id")
    role_id = session_data.get("role_id", "unknown")

    if not session_id:
        print_error("Session file is corrupt — no session_id found.")
        print_info("Hint: delete .bos_session.json and run bos possess to create a fresh session")
        sys.exit(EXIT_ERROR)

    # --- Local exit ---
    try:
        from organs.D_Gateway.organs.possession_manager import PossessionError, PossessionManager

        pm = PossessionManager()
        # Re-enter the same session so exit_possession works correctly.
        # (The manager is stateless across CLI invocations; we use the
        #  session_id from the file to provide a proper lifecycle record.)
        pm._session = None  # ensure clean state
        # Synthesise a minimal PossessionSession for exit bookkeeping
        import time as _time

        from nucleus.interfaces.possession import PossessionSession, PossessionState

        pm._session = PossessionSession(
            session_id=session_id,
            role_id=role_id,
            soul_data={"identity": {"role_id": role_id}},
            state=PossessionState.POSSESSED,
            started_at=_time.time(),
            last_heartbeat=_time.time(),
        )
        pm.exit_possession(session_id)
        print_success(f"🎭 [Unpossess] Exited role: {role_id}")
    except PossessionError as e:
        print_error(f"Local unpossess failed: {e}")
        print_info("Hint: try deleting .bos_session.json manually and re-possessing")
    except ImportError:
        print_warning("PossessionManager unavailable — clearing session file only.")

    # Remove session file regardless of whether local exit succeeded
    try:
        os.remove(SESSION_FILE)
    except FileNotFoundError:
        pass

    print_info(f"🔑 Session {session_id} cleared.")


def handle_call(args):
    payload = {}
    if args.payload:
        try:
            payload = json.loads(args.payload)
        except json.JSONDecodeError as e:
            print_error(f"Invalid JSON payload: {e}")
            print_info('Usage: bos call <uri> --payload \'{"key": "value"}\'')
            sys.exit(EXIT_USAGE)
    try:
        result = bos_call(args.uri, payload)
        if result.get("status") == "error":
            _print_error_payload(result, "Call failed")
            sys.exit(EXIT_ERROR)
        console.print_json(data=result)
    except DaemonConnectionError as e:
        _print_error_payload(e.to_payload(), "Daemon unreachable")
        print_info("Try: bos daemon start — daemon must be running for bos call")
        sys.exit(EXIT_ERROR)
    except Exception as e:  # noqa: BLE001
        print_error(str(e))
        print_info("Hint: verify the BOS URI format — use bos call --help for examples")
        sys.exit(EXIT_ERROR)


def handle_swarm_radar(args):
    try:
        result = bos_call("bos://execution/swarm/radar")
        if result.get("status") == "success":
            workers = result.get("data", [])
            if not workers:
                print_info("No active workers in the swarm.")
                return

            table = create_table(
                "Active Swarm Workers", ["Worker ID", "State", "EU Budget", "Consumed", "Caps"]
            )
            for w in workers:
                budget = w.get("eu_budget", 0)
                consumed = w.get("eu_consumed", 0)
                pct = (consumed / budget * 100) if budget > 0 else 0
                state = w.get("state", "UNKNOWN")
                state_fmt = f"[green]{state}[/]" if state == "ACTIVE" else state

                table.add_row(
                    w.get("worker_id"),
                    state_fmt,
                    f"{budget:.1f}",
                    f"{consumed:.1f} ({pct:.1f}%)",
                    ", ".join(w.get("capabilities", [])),
                )
            console.print(table)
        else:
            _print_error_payload(result, "Failed to fetch swarm radar")
            sys.exit(EXIT_ERROR)
    except DaemonConnectionError as e:
        _print_error_payload(e.to_payload(), "Daemon unreachable")
        print_info("Try: bos daemon start — swarm radar requires a live daemon connection")
        sys.exit(EXIT_ERROR)
    except Exception as e:  # noqa: BLE001
        print_error(str(e))
        print_info("Try: bos doctor — for a detailed system self-diagnosis")
        sys.exit(EXIT_ERROR)


def handle_swarm_nodes(args):
    gateway_url = os.environ.get("BOS_GATEWAY_URL", "http://127.0.0.1:8080")
    try:
        import asyncio
        import json

        import httpx
        from rich.console import Console

        from .ui import create_table, print_error, print_info

        async def fetch_nodes():
            url = f"{gateway_url}/api/v1/swarm/nodes"
            async with httpx.AsyncClient() as client:
                resp = await client.get(url)
                resp.raise_for_status()
                return resp.json()

        result = asyncio.run(fetch_nodes())

        if result.get("success"):
            nodes = result.get("data", {}).get("nodes", [])
            if not nodes:
                print_info("No remote Swarm nodes discovered yet.")
                return

            table = create_table(
                "Distributed Swarm Nodes (P2P)",
                ["Node ID", "IP:Port", "Status", "Soul Verified", "Capabilities"],
            )

            for n in nodes:
                node_id = n.get("node_id")
                ip_port = f"{n.get('ip')}:{n.get('port')}"
                status = n.get("status")
                status_fmt = f"[green]{status}[/]" if status == "ALIVE" else f"[red]{status}[/]"
                verified = "[green]Yes[/]" if n.get("soul_verified") else "[yellow]No[/]"

                try:
                    caps = json.loads(n.get("capabilities", "{}"))
                    caps_str = ", ".join(caps.get("workers", []))
                    if not caps_str:
                        caps_str = str(caps)
                except (json.JSONDecodeError, ValueError, TypeError):  # non-JSON capabilities field
                    caps_str = str(n.get("capabilities"))

                table.add_row(node_id, ip_port, status_fmt, verified, caps_str)

            Console().print(table)
        else:
            print_error(result.get("message", "Failed to retrieve nodes"))
            print_info("Try: bos daemon start — or verify BOS_GATEWAY_URL is reachable")
            sys.exit(EXIT_ERROR)

    except httpx.HTTPError:
        print_error(f"Could not connect to B-OS Gateway at {gateway_url}. Is it running?")
        print_info(
            "Set `BOS_GATEWAY_URL` if the gateway uses a non-default address or port."
        )
        print_info("Ensure the daemon is running: bos daemon start")
        sys.exit(EXIT_ERROR)
    except Exception as e:  # noqa: BLE001
        print_error(str(e))
        print_info("Try: bos daemon restart — or check gateway logs for details")
        sys.exit(EXIT_ERROR)


def handle_task_submit(args):
    import time

    import yaml
    from rich.live import Live
    from rich.prompt import Confirm
    from rich.spinner import Spinner

    intent_data = {}
    if args.file:
        try:
            with open(args.file) as f:
                intent_data = yaml.safe_load(f)
        except Exception as e:  # noqa: BLE001
            print_error(f"Failed to read intent file: {e}")
            print_info("Hint: verify the file path exists and contains valid YAML")
            return
    elif args.intent:
        intent_data = {"goal": args.intent}
    else:
        print_error("You must provide either --file or --intent")
        return

    # ── IntentClassifier: determine complexity before submission ───────────
    intent_text = intent_data.get("goal", "") or ""
    try:
        import os as _os
        import sys as _sys

        _organ_path = _os.path.join(_os.path.dirname(__file__), "../../organs/D-Execution/organs")
        if _organ_path not in _sys.path:
            _sys.path.insert(0, _organ_path)
        from intent_classifier import IntentClassifier

        _clf = IntentClassifier()
        _result = _clf.classify(intent_text)
        _swarm_flag = (
            "triggering swarm mode" if _result.level.value != "SIMPLE" else "direct execution"
        )
        console.print(
            f"🔍 [bold]Intent complexity:[/bold] {_result.level.value} "
            f"(confidence: {_result.confidence:.2f}) — "
            f"{_swarm_flag} with {_result.suggested_swarm_size} worker(s)"
        )
        intent_data["_classification"] = {
            "level": _result.level.value,
            "confidence": _result.confidence,
            "rationale": _result.rationale,
            "suggested_swarm_size": _result.suggested_swarm_size,
            "suggested_roles": _result.suggested_roles,
        }
    except Exception as _clf_err:  # noqa: BLE001 — classifier is non-critical
        print_warning(f"IntentClassifier unavailable (non-fatal): {_clf_err}")
    # ──────────────────────────────────────────────────────────────────────

    console.print(
        f"📄 [bold cyan]Intent Payload:[/bold cyan]\n{yaml.dump(intent_data, default_flow_style=False)}"
    )

    if not args.yes:
        if not sys.stdin.isatty():
            print_error("Non-interactive session detected. Re-run with --yes to skip confirmation.")
            sys.exit(EXIT_USAGE)
        if not Confirm.ask("Do you want to submit this intent to the Swarm?"):
            print_warning("Aborted.")
            return

    with Live(
        Spinner("dots", text="Submitting intent to Z-Microkernel..."), transient=True
    ) as live:
        try:
            result = bos_call("bos://execution/intent/digest", intent_data)
            time.sleep(0.5)  # UX delay
        except DaemonConnectionError as e:
            live.stop()
            _print_error_payload(e.to_payload(), "Daemon unreachable")
            print_info("Try: bos daemon start — then retry bos task submit")
            sys.exit(EXIT_ERROR)
        except Exception as e:  # noqa: BLE001
            live.stop()
            print_error(str(e))
            print_info("Hint: check your intent payload — use bos task submit --help for usage")
            sys.exit(EXIT_ERROR)

    if result.get("status") == "success":
        print_success(
            f"Intent accepted! Task ID: {result.get('data', {}).get('task_id', 'unknown')}"
        )
    else:
        _print_error_payload(result, "Task submission failed")
        sys.exit(EXIT_ERROR)


def handle_task_list(args):
    try:
        # Assuming there is a list endpoint or we route through D-Execution
        result = bos_call("bos://execution/task/list")
        if result.get("status") == "success":
            tasks = result.get("data", [])
            if not tasks:
                print_info("No active or recent tasks found.")
                return

            if getattr(args, "json", False) is True:
                import json as _json
                print(_json.dumps(tasks, indent=2))
                return

            table = create_table("B-OS Swarm Tasks", ["Task ID", "Status", "Phase", "Progress"])
            for t in tasks:
                status = t.get("status", "UNKNOWN")
                status_fmt = (
                    f"[green]{status}[/]" if status == "COMPLETED" else f"[yellow]{status}[/]"
                )
                table.add_row(
                    t.get("task_id", "N/A"),
                    status_fmt,
                    t.get("phase", "N/A"),
                    f"{t.get('progress', 0)}%",
                )
            console.print(table)
        else:
            _print_error_payload(result, "Failed to list tasks")
    except Exception as e:  # noqa: BLE001
        print_error(str(e))
        print_info("Try: bos daemon start — daemon may not be running")


def handle_task_status(args):
    try:
        result = bos_call("bos://execution/task/status", {"task_id": args.task_id})
        if result.get("status") == "success":
            data = result.get("data", {})
            console.rule(f"[bold magenta]Task Status: {args.task_id}")
            console.print(f"**Intent**: {data.get('intent', 'N/A')}")
            console.print(f"**Phase**: {data.get('phase', 'N/A')}")
            console.print(f"**Worker**: {data.get('assigned_worker', 'Unassigned')}")

            # Simple progress bar
            progress = data.get("progress", 0)
            bar_len = 40
            filled = int(bar_len * progress / 100)
            bar = "█" * filled + "░" * (bar_len - filled)
            console.print(f"**Progress**: [{bar}] {progress}%")

            if data.get("error"):
                console.print(f"[red]**Error**:[/] {data.get('error')}")
        else:
            _print_error_payload(result, "Failed to get task status")
            sys.exit(EXIT_ERROR)
    except DaemonConnectionError as e:
        _print_error_payload(e.to_payload(), "Daemon unreachable")
        print_info("Try: bos daemon start — then retry bos task status <task_id>")
        sys.exit(EXIT_ERROR)
    except Exception as e:  # noqa: BLE001
        print_error(str(e))
        print_info("Hint: verify the task ID — use bos task list to see active tasks")
        sys.exit(EXIT_ERROR)


def handle_memory_query(args):
    try:
        from rich.tree import Tree

        # Use our FactGraph API
        # By default we can call a BOS URI bos://memory/fact_graph/query
        payload = {"entity": args.entity, "depth": args.depth}
        result = bos_call("bos://memory/fact_graph/query", payload)

        if result.get("status") == "success":
            data = result.get("data", {})
            nodes = data.get("nodes", [])
            edges = data.get("edges", [])

            if not nodes and not edges:
                print_info(f"No memories found for entity: {args.entity}")
                return

            console.rule(f"[bold cyan]FactGraph Subgraph: {args.entity}")

            # Build a simple tree for visualization
            tree = Tree(f"🧠 [bold yellow]{args.entity}[/]")

            # This is a naive rendering: target just nodes connected directly
            added = set()
            for edge in edges:
                source = edge.get("source")
                target = edge.get("target")
                relation = edge.get("relation")

                if source == args.entity and target not in added:
                    tree.add(f"[cyan]{relation}[/] -> [green]{target}[/]")
                    added.add(target)
                elif target == args.entity and source not in added:
                    tree.add(f"[cyan]<- {relation}[/] [green]{source}[/]")
                    added.add(source)

            console.print(tree)
        else:
            _print_error_payload(result, "Failed to query FactGraph")
    except Exception as e:  # noqa: BLE001
        print_error(str(e))
        print_info("Try: bos daemon start — or verify entity name with bos memory --help")


def handle_dashboard(args):  # noqa: C901
    """Launch 4-panel Rich TUI dashboard (2 fps, q/Ctrl-C to exit)."""
    try:
        import datetime
        import time

        from rich.layout import Layout
        from rich.live import Live
        from rich.panel import Panel
        from rich.table import Table
        from rich.text import Text
    except ImportError:
        print_error("Rich library required: pip install rich")
        return

    # Load version once
    _version = "unknown"
    try:
        import pathlib

        _vpath = pathlib.Path(__file__).parents[2] / "version.json"
        with _vpath.open() as _f:
            _version = json.load(_f).get("version", "unknown")
    except (OSError, KeyError, ValueError):  # version.json absent/malformed
        pass  # _version stays at default "unknown"

    # EU balance history for sparkline (ring-buffer, 60 samples)
    _eu_history: list[float] = []

    # Lazy-import the visualizer (graceful if organ not on path)
    try:
        import pathlib as _pl
        import sys as _sys

        _organ_root = str(_pl.Path(__file__).parents[2])
        if _organ_root not in _sys.path:
            _sys.path.insert(0, _organ_root)
        from organs.D_Economy.organs.eu_visualizer import (
            EUVisualizer as _EUViz,  # type: ignore[import]
        )

        _viz = _EUViz()
    except (ImportError, AttributeError):  # optional D-Economy visualizer
        _viz = None  # type: ignore[assignment]

    # ------------------------------------------------------------------
    # Panel builders
    # ------------------------------------------------------------------

    def _panel_vitals(status_data: dict) -> Panel:
        mk = status_data.get("microkernel", {})
        sys_status = mk.get("status", "OFFLINE")
        comps = status_data.get("components", {})

        daemon_ok = sys_status not in ("OFFLINE", "UNKNOWN")
        daemon_color = "green" if daemon_ok else "red"
        daemon_dot = "●" if daemon_ok else "○"

        lines: list[str] = [
            f"[{daemon_color}]{daemon_dot}[/] Daemon:  [{daemon_color}]{sys_status}[/{daemon_color}]",
        ]

        for name, info in comps.items():
            s = info.get("status", "UNKNOWN") if isinstance(info, dict) else str(info)
            c = "green" if s in ("ACTIVE", "healthy", "ok") else "yellow"
            lines.append(f"[{c}]●[/] {name[:12]:<12} [{c}]{s}[/{c}]")

        uptime = status_data.get("uptime_seconds")
        if uptime is not None:
            hrs, rem = divmod(int(uptime), 3600)
            mins = rem // 60
            lines.append("")
            lines.append(f"[dim]Uptime: {hrs}h {mins:02d}m[/]")

        return Panel(
            "\n".join(lines),
            title="[bold cyan]SYSTEM VITALS[/]",
            border_style="cyan",
        )

    def _panel_workers(radar_data: list) -> Panel:
        if not radar_data:
            return Panel(
                "[dim]Workers: N/A (daemon offline)[/]",
                title="[bold magenta]ACTIVE WORKERS[/]",
                border_style="magenta",
            )

        tbl = Table.grid(padding=(0, 1))
        tbl.add_column(width=12)  # id
        tbl.add_column(width=10)  # role
        tbl.add_column(width=12)  # bar
        tbl.add_column(width=5)  # pct

        for w in radar_data[:8]:  # cap at 8 rows
            wid = str(w.get("worker_id", "?"))[:12]
            role = str(w.get("role", w.get("type", "worker")))[:10]
            budget = float(w.get("eu_budget", 100) or 100)
            consumed = float(w.get("eu_consumed", 0) or 0)
            pct = min(consumed / budget, 1.0) if budget > 0 else 0.0

            bar_len = 10
            filled = round(bar_len * pct)
            bar = "[blue]" + "█" * filled + "[/]" + "[dim]" + "░" * (bar_len - filled) + "[/]"

            state = w.get("state", "")
            state_color = "green" if state in ("ACTIVE", "running") else "yellow"

            tbl.add_row(
                f"[{state_color}]{wid}[/]",
                f"[dim]{role}[/]",
                bar,
                f"[bold]{pct * 100:.0f}%[/]",
            )

        count = len(radar_data)
        return Panel(
            tbl,
            title=f"[bold magenta]ACTIVE WORKERS[/] [dim]({count})[/]",
            border_style="magenta",
        )

    def _panel_eu(eu_data: dict, history: list[float]) -> Panel:
        balance = float(eu_data.get("balance", eu_data.get("total_eu", 0)) or 0)
        spent = float(eu_data.get("spent", eu_data.get("eu_spent", 0)) or 0)
        max_bal = float(eu_data.get("max_balance", 1000.0) or 1000.0)

        if _viz is not None:
            bal_str = _viz.format_balance(balance, max_balance=max_bal)
            spark = _viz.sparkline(history, width=20) if history else "  (no data)"
            rate = _viz.rate_of_change(history, window=5) if len(history) >= 2 else 0.0
        else:
            pct = balance / max_bal if max_bal > 0 else 0
            color = "green" if pct > 0.5 else "yellow" if pct > 0.2 else "red"
            bal_str = f"[{color}]{balance:.1f} EU[/{color}]"
            spark = "  (visualizer unavailable)"
            rate = 0.0

        rate_color = "green" if rate >= 0 else "red"
        lines = [
            f"Balance: {bal_str}",
            f"Spent:   [dim]{spent:.1f} EU[/]",
            "",
            f"[bold]{spark}[/]  trend",
            "",
            f"Rate: [{rate_color}]{rate:+.2f} EU/min[/{rate_color}]",
        ]

        return Panel(
            "\n".join(lines),
            title="[bold yellow]EU BALANCE & TREND[/]",
            border_style="yellow",
        )

    def _panel_logs(log_data: list) -> Panel:
        if not log_data:
            log_data = [{"timestamp": "—", "level": "INFO", "message": "(no recent logs)"}]

        lines: list[str] = []
        for entry in log_data[-8:]:
            ts = str(entry.get("timestamp", entry.get("ts", "?")))[-8:]
            lvl = str(entry.get("level", "INFO")).upper()[:4]
            msg = str(entry.get("message", entry.get("msg", "")))[:50]
            lvl_color = {"WARN": "yellow", "ERROR": "red", "CRIT": "bold red"}.get(lvl, "dim")
            lines.append(f"[dim]{ts}[/] [{lvl_color}]{lvl}[/{lvl_color}] {msg}")

        return Panel(
            "\n".join(lines),
            title="[bold white]RECENT LOGS[/]",
            border_style="white",
        )

    # ------------------------------------------------------------------
    # Layout assembler
    # ------------------------------------------------------------------

    def _build_layout() -> Layout:  # noqa: C901
        nonlocal _eu_history

        # ── Fetch data (all failures are safe) ─────────────────────────
        try:
            status_data: dict = make_request("/health")
        except (OSError, ConnectionError, RuntimeError, AttributeError):  # daemon unreachable
            status_data = {"status": "OFFLINE", "components": {}}

        try:
            radar_raw = bos_call("bos://execution/swarm/radar")
            radar_data: list = radar_raw.get("data", radar_raw.get("workers", []))
            if not isinstance(radar_data, list):
                radar_data = []
        except (OSError, ConnectionError, RuntimeError, AttributeError):  # bos_call best-effort
            radar_data = []

        try:
            eu_raw = bos_call("bos://economy/ledger/balance")
            if isinstance(eu_raw, dict) and isinstance(eu_raw.get("data"), dict):
                eu_data = eu_raw["data"]
            else:
                eu_data = eu_raw if isinstance(eu_raw, dict) else {}
        except (OSError, ConnectionError, RuntimeError, AttributeError):  # bos_call best-effort
            eu_data = {}

        try:
            logs_raw = bos_call("bos://execution/log", {"limit": 8})
            log_entries = logs_raw.get("logs", []) if isinstance(logs_raw, dict) else []
        except (OSError, ConnectionError, RuntimeError, AttributeError):  # bos_call best-effort
            log_entries = []

        # Update EU history ring-buffer
        balance = float(eu_data.get("balance", eu_data.get("total_eu", 0)) or 0)
        if balance > 0 or _eu_history:
            _eu_history.append(balance)
            if len(_eu_history) > 60:
                _eu_history = _eu_history[-60:]

        # ── Header ─────────────────────────────────────────────────────
        now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        sys_status = status_data.get("status", "OFFLINE")
        hdr_color = "bold green" if sys_status not in ("OFFLINE", "UNKNOWN") else "bold red"
        header_text = Text.assemble(
            ("🧠 SharedBrain B-OS  ", "bold white"),
            (f"v{_version}", "dim"),
            ("    ", ""),
            (now, "dim cyan"),
            ("    ", ""),
            ("[q: quit]", "dim"),
        )

        # ── Layout assembly ────────────────────────────────────────────
        layout = Layout()
        layout.split(
            Layout(name="header", size=3),
            Layout(name="body"),
        )
        layout["body"].split_row(
            Layout(name="left", ratio=1),
            Layout(name="right", ratio=2),
        )
        layout["left"].split(
            Layout(name="vitals", ratio=1),
            Layout(name="eu", ratio=1),
        )
        layout["right"].split(
            Layout(name="workers", ratio=1),
            Layout(name="logs", ratio=1),
        )

        layout["header"].update(Panel(header_text, style=hdr_color, border_style="bright_black"))
        layout["vitals"].update(_panel_vitals(status_data))
        layout["workers"].update(_panel_workers(radar_data))
        layout["eu"].update(_panel_eu(eu_data, _eu_history))
        layout["logs"].update(_panel_logs(log_entries))

        return layout

    # ── Main live loop ──────────────────────────────────────────────────
    try:
        with Live(_build_layout(), refresh_per_second=2, screen=True) as live:
            try:
                while True:
                    time.sleep(0.5)
                    live.update(_build_layout())
            except KeyboardInterrupt:
                pass
    except Exception as e:  # noqa: BLE001
        print_error(f"Dashboard error: {e}")
        print_info("Try: bos daemon restart — or check system load with bos doctor")


# =============================================================================
# A3 — bos results list / bos results show
# =============================================================================


def handle_results_list(args):
    """Show a table of all execution results."""

    results = []

    # Primary: try daemon BOS URI
    try:
        resp = bos_call("bos://execution/results/list")
        if resp.get("status") == "success":
            results = resp.get("data", [])
    except Exception:  # noqa: BLE001  # daemon may not be running — best-effort fallback
        pass

    # Fallback: import ResultBus directly
    if not results:
        try:
            from organs.D_Execution.organs.engine.result_bus import ResultBus  # type: ignore

            rb = ResultBus()
            results = rb.list_results() if hasattr(rb, "list_results") else []
        except (ImportError, AttributeError):  # ResultBus not available in this environment
            pass

    if not results:
        print_info("No results yet. Submit a task with: bos task submit --intent '...'")
        return

    table = create_table(
        "Execution Results",
        ["Task ID", "Worker ID", "Success", "Quality Score", "Timestamp"],
    )
    for r in results:
        task_id = r.get("task_id", "—")
        worker_id = r.get("worker_id", "—")
        success = r.get("success", r.get("status") == "success")
        success_fmt = "[green]✓[/]" if success else "[red]✗[/]"
        quality = r.get("quality_score", r.get("quality", "—"))
        quality_str = f"{quality:.2f}" if isinstance(quality, (int, float)) else str(quality)
        # Use eu_consumed as timestamp proxy when created_at absent
        ts = r.get("timestamp", r.get("created_at", r.get("eu_consumed", "—")))
        table.add_row(task_id, worker_id, success_fmt, quality_str, str(ts))

    console.print(table)


def handle_results_show(args):
    """Show aggregated report for a specific task_id using ResultAggregator."""
    task_id = args.task_id
    raw_results = []

    # Primary: try daemon BOS URI
    try:
        resp = bos_call("bos://execution/results/list")
        if resp.get("status") == "success":
            raw_results = resp.get("data", [])
    except Exception:  # noqa: BLE001  # daemon may not be running — best-effort fallback
        pass

    # Fallback: ResultBus
    if not raw_results:
        try:
            from organs.D_Execution.organs.engine.result_bus import ResultBus  # type: ignore

            rb = ResultBus()
            raw_results = rb.list_results() if hasattr(rb, "list_results") else []
        except (ImportError, AttributeError):  # ResultBus not available in this environment
            pass

    matches = [r for r in raw_results if r.get("task_id") == task_id]

    if not matches:
        print_error(f"No results found for task_id: {task_id}")
        print_info("Use 'bos results list' to see available results.")
        return

    # ── Convert dict records → TaskResult-compatible objects ─────────────────
    # ResultAggregator only uses duck-typed attribute access, so a simple
    # namespace is sufficient when the full nucleus.interfaces.swarm import
    # is unavailable in the CLI context.
    try:
        from nucleus.interfaces.swarm import TaskResult as _TaskResult  # type: ignore

        def _to_task_result(d: dict):
            return _TaskResult(
                task_id=d.get("task_id", ""),
                worker_id=d.get("worker_id", ""),
                success=bool(d.get("success", d.get("status") == "success")),
                output=str(d.get("output", d.get("result", d.get("data", "")))),
                eu_consumed=float(d.get("eu_consumed", 0.0)),
                duration_s=float(d.get("duration_s", d.get("duration", 0.0))),
                quality_score=float(d.get("quality_score", d.get("quality", 0.0))),
                error=str(d.get("error", "")),
            )

    except ImportError:
        import types

        def _to_task_result(d: dict):  # type: ignore[misc]
            ns = types.SimpleNamespace(
                task_id=d.get("task_id", ""),
                worker_id=d.get("worker_id", ""),
                success=bool(d.get("success", d.get("status") == "success")),
                output=str(d.get("output", d.get("result", d.get("data", "")))),
                eu_consumed=float(d.get("eu_consumed", 0.0)),
                duration_s=float(d.get("duration_s", d.get("duration", 0.0))),
                quality_score=float(d.get("quality_score", d.get("quality", 0.0))),
                error=str(d.get("error", "")),
            )
            return ns

    task_results = [_to_task_result(r) for r in matches]

    # ── Aggregate and render via ResultAggregator ─────────────────────────────
    try:
        import os as _os
        import sys as _sys

        _organ_path = _os.path.join(_os.path.dirname(__file__), "../../organs/D-Execution/organs")
        if _organ_path not in _sys.path:
            _sys.path.insert(0, _organ_path)
        from result_aggregator import ResultAggregator

        aggregator = ResultAggregator()
        report = aggregator.aggregate(task_results, task_id=task_id)
        panel = aggregator.to_rich_panel(report)
        console.print(panel)
        # Also print markdown for copy-pasteable output when verbose
        if getattr(args, "verbose", False):
            console.print("\n" + report.markdown_report)
    except Exception as _exc:  # noqa: BLE001
        # Graceful fallback — show raw Panel
        from rich.panel import Panel

        console.print(f"[yellow]⚠ ResultAggregator unavailable ({_exc}), showing raw output[/]")
        for r in matches:
            output_text = r.get("output", r.get("result", r.get("data", "(no output)")))
            if isinstance(output_text, dict):
                output_text = json.dumps(output_text, indent=2)
            else:
                output_text = str(output_text)
            console.print(Panel(output_text, title=f"📋 Result: {task_id}", border_style="cyan"))


# =============================================================================
# A4 — bos mcp start / stop / status
# =============================================================================


def handle_mcp(args):
    """Handle 'bos mcp start|stop|status' subcommands."""
    import signal
    import urllib.request

    bos_root = os.environ.get("BOS_ROOT", os.getcwd())
    pid_file = os.path.join(bos_root, ".bos_mcp.pid")
    port = int(os.environ.get("BOS_MCP_PORT", "7421"))

    if args.mcp_cmd == "start":
        # Check if already running
        if os.path.exists(pid_file):
            try:
                with open(pid_file) as f:
                    existing_pid = int(f.read().strip())
                os.kill(existing_pid, 0)  # Raises if not alive
                print_warning(f"MCP server already running (PID {existing_pid}) on port {port}")
                return
            except (ProcessLookupError, ValueError):
                os.remove(pid_file)  # Stale PID file

        import subprocess

        cmd = [
            sys.executable,
            "-c",
            f"import sys, os, threading\n"
            f"sys.path.insert(0, {repr(bos_root)})\n"
            f"os.environ['BOS_ROOT'] = {repr(bos_root)}\n"
            f"from organs.D_Gateway.organs.mcp_server import MCPServerManager\n"
            f"mgr = MCPServerManager()\n"
            f"mgr.start(port={port})\n"
            f"with open({repr(pid_file)}, 'w') as _f: _f.write(str(os.getpid()))\n"
            f"threading.Event().wait()\n",
        ]
        import time as _time

        proc = subprocess.Popen(
            cmd,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        )
        _time.sleep(0.8)
        with open(pid_file, "w") as f:
            f.write(str(proc.pid))
        print_success(f"MCP server started on http://localhost:{port}/mcp (PID {proc.pid})")

    elif args.mcp_cmd == "stop":
        if not os.path.exists(pid_file):
            print_warning("MCP server is not running (no PID file found)")
            return
        try:
            with open(pid_file) as f:
                pid = int(f.read().strip())
            os.kill(pid, signal.SIGTERM)
            os.remove(pid_file)
            print_success(f"MCP server (PID {pid}) stopped")
        except ProcessLookupError:
            os.remove(pid_file)
            print_warning("MCP server process not found — cleaned up stale PID file")
        except Exception as e:  # noqa: BLE001
            print_error(f"Failed to stop MCP server: {e}")
            print_info("Try: check file permissions or kill the MCP process manually with kill <pid>")

    elif args.mcp_cmd == "status":
        running = False
        pid = None
        uptime = None

        if os.path.exists(pid_file):
            try:
                with open(pid_file) as f:
                    pid = int(f.read().strip())
                os.kill(pid, 0)
                running = True
            except (ProcessLookupError, ValueError):
                pass

        try:
            with urllib.request.urlopen(f"http://localhost:{port}/health", timeout=2.0) as resp:
                data = json.loads(resp.read())
                uptime = data.get("uptime")
                running = True
        except (OSError, TimeoutError, ValueError, json.JSONDecodeError):  # daemon not responding
            pass

        if running:
            pid_str = f" (PID {pid})" if pid else ""
            uptime_str = f", uptime {uptime:.1f}s" if uptime is not None else ""
            print_success(
                f"MCP server is RUNNING on http://localhost:{port}/mcp{pid_str}{uptime_str}"
            )
        else:
            print_warning(f"MCP server is NOT running on port {port}")
    else:
        print_error(f"Unknown mcp subcommand: {args.mcp_cmd}")


def main():
    parser = argparse.ArgumentParser(
        description="SharedBrain B-OS Command Line Interface",
        formatter_class=argparse.RawTextHelpFormatter,
        epilog=(
            "Exit codes:\n"
            "  0  success\n"
            "  1  runtime / daemon error\n"
            "  2  usage / argument error\n\n"
            "Examples:\n"
            "  bos status\n"
            "  bos health\n"
            "  bos possess roles/my_soul.yaml\n"
            "  bos unpossess\n"
            "  bos call bos://economy/ledger/balance\n"
            "  bos swarm radar\n"
            "  bos task submit --intent 'summarise docs'\n"
        ),
    )
    parser.add_argument(
        "--version",
        "-V",
        action="version",
        version=f"bos-cli {__version__}",
        help="Show CLI version and exit",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # status — Phase 10B global health dashboard (offline, no daemon required)
    status_p = subparsers.add_parser(
        "status",
        help="Global B-OS health dashboard (offline, no daemon required)",
        description=(
            "Display the B-OS global health dashboard.\n\n"
            "Works entirely offline — no daemon connection required.\n"
            "Shows subsystem component states, domain counts, and configuration summary.\n"
            "Use --verbose for per-domain detail and subsystem probe results."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  bos status                  # offline system overview\n"
            "  bos status --verbose        # detailed per-domain breakdown\n"
            "  bos status --json           # machine-readable JSON output\n"
        ),
    )
    status_p.add_argument(
        "--json",
        action="store_true",
        default=False,
        help="Output as machine-readable JSON",
    )
    status_p.add_argument(
        "--verbose",
        action="store_true",
        default=False,
        help="Show detailed per-domain info and subsystem probes",
    )

    # health (offline + optional verbose daemon vitals)
    health_parser = subparsers.add_parser(
        "health",
        help="Offline health check — verify CLI deps and config (no daemon required)",
        description=(
            "Verify CLI dependencies and local configuration without the daemon.\n\n"
            "Checks that required Python packages (yaml, rich, httpx) are available,\n"
            "that nucleus/ and organs/ directories exist under BOS_ROOT, and probes\n"
            "the RPC path to determine daemon reachability.\n\n"
            "Use 'bos doctor' for a more comprehensive system self-diagnosis."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  bos health                  # quick offline dependency check\n"
            "  bos health --verbose        # add EU balance, workers, SLO latency\n"
            "  bos health --json           # machine-readable JSON output\n"
            "  bos doctor                  # full 21-point system diagnosis\n"
        ),
    )
    health_parser.add_argument(
        "--verbose",
        "-v",
        action="store_true",
        default=False,
        help="Show extended info: EU balance, active workers, SLO latency, alert status",
    )
    health_parser.add_argument(
        "--json",
        action="store_true",
        default=False,
        help="Output as machine-readable JSON for scripted consumers",
    )

    # possess
    possess_parser = subparsers.add_parser(
        "possess",
        help="Activate an AI role by loading a soul file (avatar possession)",
        description=(
            "Activate an AI role by loading a soul YAML file.\n\n"
            "Possession loads a role definition that specifies identity, capabilities,\n"
            "energy budget, and permitted BOS-URI actions. Once possessed, all 'bos call'\n"
            "commands are scoped to the role's capabilities.\n\n"
            "Use 'bos unpossess' to exit the session.\n\n"
            "Examples:\n"
            "  bos possess SOUL.md                  # load from explicit path\n"
            "  bos possess roles/engineer.yaml       # load a specific role\n"
            "  bos possess --list                    # interactive role browser\n"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    possess_parser.add_argument(
        "soul_path",
        nargs="?",
        help="Path to the soul.yaml file (omit to use --list browser)",
    )
    possess_parser.add_argument(
        "--list",
        action="store_true",
        help="Browse available roles interactively from the roles/ directory",
    )

    # unpossess
    subparsers.add_parser(
        "unpossess",
        help="Exit the current possession session and clear role context",
        description=(
            "Exit the active possession session and clear the local role context.\n\n"
            "Removes the .bos_session file and, if the daemon is reachable,\n"
            "notifies it to release the session. Safe to run even if the daemon\n"
            "is not running — the local session is always cleared."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  bos unpossess               # exit current role session\n"
            "  bos possess --list          # start a new session after unpossess\n"
        ),
    )

    # call
    call_parser = subparsers.add_parser(
        "call",
        help="Make a direct call to a BOS URI",
        description=(
            "Send a direct BOS-URI call to the running daemon.\n\n"
            "BOS URIs follow the pattern bos://<organ>/<path>/<action>.\n"
            "An optional JSON payload can be supplied with --payload.\n"
            "Requires the daemon to be running: bos daemon start"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  bos call bos://economy/ledger/balance\n"
            "  bos call bos://execution/task/list\n"
            '  bos call bos://memory/holo/read --payload \'{"key": "project:status"}\'\n'
            "\nTip: bos daemon start — ensure the daemon is running first.\n"
        ),
    )
    call_parser.add_argument("uri", help="The URI to call (e.g., bos://economy/ledger/balance)")
    call_parser.add_argument("--payload", help="JSON payload string (must be valid JSON)")

    # swarm
    swarm_parser = subparsers.add_parser(
        "swarm",
        help="Interact with the Distributed Swarm",
        description=(
            "Inspect and interact with the B-OS Distributed Swarm.\n\n"
            "  radar  — show active local workers and their EU budget usage\n"
            "  nodes  — list discovered P2P peer nodes in the global mesh\n\n"
            "Both subcommands require the daemon to be running."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  bos swarm radar             # local worker EU usage snapshot\n"
            "  bos swarm nodes             # global P2P node discovery list\n"
            "\nTip: bos daemon start — ensure the daemon is running first.\n"
        ),
    )
    swarm_subparsers = swarm_parser.add_subparsers(dest="swarm_cmd", required=True)

    swarm_subparsers.add_parser("radar", help="Show active workers and EU usage (Local)")
    swarm_subparsers.add_parser("nodes", help="List discovered P2P nodes (Global)")

    # tasks
    task_parser = subparsers.add_parser(
        "task",
        help="Manage Swarm intents and tasks",
        description=(
            "Submit intents to the B-OS mesh and track their lifecycle.\n"
            "Tasks are processed asynchronously by SynapseWorkers — use\n"
            "'task status <id>' or 'task watch <id>' to monitor progress."
        ),
        formatter_class=argparse.RawTextHelpFormatter,
        epilog=(
            "Examples:\n"
            "  bos task submit --intent 'summarise docs'\n"
            "  bos task list\n"
            "  bos task status <task-id>\n"
            "  bos task watch <task-id> --follow\n"
        ),
    )
    task_subparsers = task_parser.add_subparsers(dest="task_cmd", required=True)

    task_submit = task_subparsers.add_parser(
        "submit",
        help="Submit a new intent",
        epilog=(
            "Examples:\n"
            "  bos task submit --intent 'summarize the last 10 commits'\n"
            "  bos task submit --file tasks/refactor_plan.yaml --yes\n"
            "\nTrack progress: bos task list"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    task_submit.add_argument("--file", "-f", help="Path to YAML/JSON intent file")
    task_submit.add_argument("--intent", "-i", help="Direct text intent")
    task_submit.add_argument(
        "--yes",
        action="store_true",
        default=False,
        help="Skip interactive confirmation and submit immediately",
    )

    task_list_p = task_subparsers.add_parser(
        "list",
        help="List recent BOS tasks and their status",
        epilog=(
            "Examples:\n"
            "  bos task list          # last 20 tasks\n"
            "  bos task list --all    # include private/governance tasks\n"
            "  bos task list --json   # machine-readable JSON output\n"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    task_list_p.add_argument(
        "--all", action="store_true", dest="all", help="Show private tasks with audit notice"
    )
    task_list_p.add_argument(
        "--json",
        action="store_true",
        default=False,
        help="Output as machine-readable JSON for scripted consumers",
    )

    task_status = task_subparsers.add_parser("status", help="Get specific task status")
    task_status.add_argument("task_id", help="Task ID")

    # PRD-005: bos task watch — real-time task lifecycle monitor
    task_watch_p = task_subparsers.add_parser(
        "watch",
        help="Watch task execution in real-time",
        epilog=(
            "Examples:\n"
            "  bos task watch <task_id>           # one-shot status snapshot\n"
            "  bos task watch <task_id> --follow  # poll until done/failed\n"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    task_watch_p.add_argument("task_id", nargs="?", help="Task ID to watch")
    task_watch_p.add_argument(
        "--follow", action="store_true", help="Poll indefinitely until task done/failed"
    )

    # memory — PRD-006 offline three-tier HoloMemory surface
    register_memory_parser(subparsers)

    # dashboard
    subparsers.add_parser(
        "dashboard",
        help="Launch live TUI dashboard",
        description=(
            "Launch the live terminal UI (TUI) dashboard.\n\n"
            "Displays real-time task queue, worker EU usage, SLO metrics, and\n"
            "subsystem health in a rich terminal interface.\n"
            "Requires the daemon to be running: bos daemon start"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  bos daemon start && bos dashboard\n"
            "  bos task list               # non-interactive alternative\n"
        ),
    )

    # results
    results_parser = subparsers.add_parser(
        "results",
        help="View swarm execution results",
        description=(
            "Browse and inspect output from completed swarm task executions.\n\n"
            "  list  — show all stored execution results\n"
            "  show  — print full output for a specific task ID\n\n"
            "Requires the daemon to be running."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  bos results list            # all completed task results\n"
            "  bos results show <task-id>  # full output for one task\n"
        ),
    )
    results_subparsers = results_parser.add_subparsers(dest="results_cmd", required=True)

    results_subparsers.add_parser("list", help="List all execution results")

    results_show = results_subparsers.add_parser("show", help="Show full output for a task")
    results_show.add_argument("task_id", help="Task ID to inspect")

    # mcp
    mcp_parser = subparsers.add_parser(
        "mcp",
        help="Manage the cross-process MCP server",
        description=(
            "Manage the B-OS Model Context Protocol (MCP) server.\n\n"
            "The MCP server enables cross-process context sharing between agents\n"
            "and external tools via a long-running background process.\n\n"
            "  start   — launch MCP server in the background\n"
            "  stop    — stop the running MCP server\n"
            "  status  — show current port and uptime\n"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  bos mcp start               # launch MCP server\n"
            "  bos mcp status              # check port and uptime\n"
            "  bos mcp stop                # graceful shutdown\n"
        ),
    )
    mcp_subparsers = mcp_parser.add_subparsers(dest="mcp_cmd", required=True)
    mcp_subparsers.add_parser("start", help="Start MCP server in the background")
    mcp_subparsers.add_parser("stop", help="Stop the running MCP server")
    mcp_subparsers.add_parser("status", help="Show MCP server status (port / uptime)")

    # migrate
    register_migrate_parser(subparsers)

    # ask — natural language interface
    register_ask_parser(subparsers)

    # federation — P2P node management
    register_federation_parser(subparsers)

    # plugin — SynapsePlugin management
    register_plugin_parser(subparsers)

    # PRD-004: extend `bos plugin` with discoverability subcommands (demo)
    register_plugins_parser(subparsers)

    # roles — agent role registry
    register_roles_parser(subparsers)

    # committee — governance committees
    register_committee_parser(subparsers)

    # conductor — cycle management and gate reviews
    register_conductor_parser(subparsers)

    # workflow — execution strategies and thinking paths
    register_workflow_parser(subparsers)

    # tenant — enterprise EU multi-tenant quota management
    register_tenant_parser(subparsers)

    # version — print B-OS version info (R2-D09)
    subparsers.add_parser(
        "version",
        help="Print B-OS version information",
        description="Print B-OS version, phase, and status from version.json.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="Examples:\n  bos version\n",
    )

    # doctor — system diagnostics and health checks
    register_doctor_parser(subparsers)

    # harness — PRD-009 Harness maturity radar (Wave 2-B)
    register_harness_parser(subparsers)

    # init — PRD-003 interactive B-OS onboarding wizard (≤60s to first wow)
    init_p = subparsers.add_parser(
        "init",
        help="Initialize a new B-OS workspace with domain configuration wizard",
        description=(
            "Initialize a new B-OS workspace.\n\n"
            "Runs an interactive onboarding wizard that:\n"
            "  1. Detects domains (organs/D-*), roles (config/roles/), and plugins\n"
            "  2. Runs 'bos doctor' system health check inline\n"
            "  3. Writes config/.bos_initialized marker with detected context\n"
            "  4. Shows next steps for your first 'wow' moment in ≤60 s\n\n"
            "Re-running on an already-initialized workspace is safe — it prints\n"
            "current state and exits without overwriting configuration.\n\n"
            "Examples:\n"
            "  bos init                  # first-time setup wizard\n"
            "  bos doctor                # re-check health after init\n"
            "  bos possess               # activate an AI role (next step)\n"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    _ = init_p  # noqa: F841

    # UX-01: daemon — process lifecycle management (start/stop/status/logs)
    register_daemon_parser(subparsers)

    args = parser.parse_args()

    if args.command == "status":
        handle_bos_status(args)
    elif args.command == "health":
        handle_health(args)
    elif args.command == "daemon":
        if hasattr(args, "func"):
            args.func(args)
        else:
            from .daemon_cmd import handle_daemon
            handle_daemon([getattr(args, "daemon_cmd", None) or "status"])
    elif args.command == "possess":
        handle_possess(args)
    elif args.command == "unpossess":
        handle_unpossess(args)
    elif args.command == "call":
        handle_call(args)
    elif args.command == "task":
        if args.task_cmd == "submit":
            handle_task_submit(args)
        elif args.task_cmd == "list":
            handle_task_list_watch(args)
        elif args.task_cmd == "watch":
            handle_task_watch(args)
        elif args.command == "task" and args.task_cmd == "status":
            handle_task_status(args)
    elif args.command == "dashboard":
        handle_dashboard(args)
    elif args.command == "memory":
        if hasattr(args, "func"):
            args.func(args)
        elif args.memory_cmd == "query":
            handle_memory_query(args)
    elif args.command == "swarm":
        if args.swarm_cmd == "radar":
            handle_swarm_radar(args)
        elif args.swarm_cmd == "nodes":
            handle_swarm_nodes(args)
    elif args.command == "results":
        if args.results_cmd == "list":
            handle_results_list(args)
        elif args.results_cmd == "show":
            handle_results_show(args)
    elif args.command == "mcp":
        handle_mcp(args)
    elif args.command == "migrate":
        handle_migrate(args)
    elif args.command == "ask":
        handle_ask(args)
    elif args.command == "federation":
        if args.federation_cmd == "status":
            handle_federation_status(args)
        elif args.federation_cmd == "ping":
            handle_federation_ping(args)
        elif args.federation_cmd == "connect":
            handle_federation_connect(args)
        elif args.federation_cmd == "disconnect":
            handle_federation_disconnect(args)
    elif args.command == "plugin":
        if args.plugin_cmd == "list":
            handle_plugin_list(args)
        elif args.plugin_cmd == "install":
            handle_plugin_install(args)
        elif args.plugin_cmd == "remove":
            handle_plugin_remove(args)
        elif args.plugin_cmd == "info":
            handle_plugin_info(args)
        elif args.plugin_cmd == "search":
            handle_plugin_search(args)
        elif args.plugin_cmd == "publish":
            handle_plugin_publish(args)
        elif args.plugin_cmd == "demo":
            handle_plugin_demo(args)
    elif args.command == "roles":
        if args.roles_cmd == "list":
            handle_roles_list(args)
        elif args.roles_cmd == "info":
            handle_roles_info(args)
    elif args.command == "committee":
        handle_committee(args)
    elif args.command == "conductor":
        handle_conductor(args)
    elif args.command == "workflow":
        handle_workflow(args)
    elif args.command == "tenant":
        if args.tenant_cmd == "list":
            handle_tenant_list(args)
        elif args.tenant_cmd == "create":
            handle_tenant_create(args)
        elif args.tenant_cmd == "info":
            handle_tenant_info(args)
        elif args.tenant_cmd == "reset":
            handle_tenant_reset(args)
        elif args.tenant_cmd == "set-quota":
            handle_tenant_set_quota(args)
    elif args.command == "doctor":
        handle_doctor(args)
    elif args.command == "version":
        handle_version(args)
    elif args.command == "init":
        handle_init(args)
    elif args.command == "harness":
        if hasattr(args, "func"):
            args.func(args)
        elif getattr(args, "harness_cmd", None) == "status":
            handle_harness_status(args)
        elif getattr(args, "harness_cmd", None) == "level":
            handle_harness_level(args)
        else:
            handle_harness_status(args)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        console.print("[yellow]Operation cancelled by user.[/]")
        sys.exit(130)
