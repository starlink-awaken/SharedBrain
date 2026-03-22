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
# 0. Formal Summary
# =============================================================================
# Main ≡ Module
# Extension  : {Main}
# Supersets  : {e | e ∈ Bin ∧ implements(e, Main)}
# Functions  : {Init_Main, Execute_Main, Validate_Main}
# =============================================================================

if __name__ == "__main__" and __package__ is None:
    import runpy as _runpy

    from bootstrap import ensure_project_root_on_sys_path as _ensure_project_root_on_sys_path

    _ensure_project_root_on_sys_path()
    _runpy.run_module("bin.bos_cli.main", run_name="__main__", alter_sys=True)

import argparse
import json
import os
import sys
import time

import yaml

from .api_client import DaemonConnectionError, bos_call, make_request
from .ask import handle_ask, register_ask_parser

# Local imports
from .assistant_cmd import (
    handle_assistant_sync,
    register_assistant_parser,
)  # Phase 4: LLM Assistant
from .committee import handle_committee, register_committee_parser
from .conductor_cmd import handle_conductor, register_conductor_parser
from .daemon_cmd import register_daemon_parser  # UX-01: bos daemon subcommand
from .dev_cmd import register_dev_parser  # TRK-018: Unified dev toolbox
from .doctor import handle_doctor, register_doctor_parser
from .economy import register_economy_parser  # EU economy commands
from .execution import register_execution_parser  # Execution engine commands
from .federation import (
    handle_federation_connect,
    handle_federation_disconnect,
    handle_federation_ping,
    handle_federation_status,
    register_federation_parser,
)
from .gateway import register_gateway_parser  # P2P network management
from .genesis import handle_genesis, register_genesis_parser  # Genesis system commands
from .governance import register_governance_parser  # Governance cycle commands
from .harness import handle_harness_level, handle_harness_status, register_harness_parser
from .heal_cmd import handle_heal_sync, register_heal_parser  # Phase 4: Self-Healing
from .immunity import register_immunity_parser
from .init_cmd import handle_init
from .logos import register_logos_parser  # Fault tolerance management
from .memory import register_memory_parser
from .migrate import handle_migrate, register_migrate_parser
from .monitoring import register_monitoring_parser  # Topology monitoring
from .plugin import (
    register_plugin_parser,
)
from .plugins import register_plugins_parser
from .pulse import handle_pulse, register_pulse_parser  # RFC-001: URI pulse monitor
from .roles import (
    handle_roles_create,
    handle_roles_delete,
    handle_roles_info,
    handle_roles_list,
    handle_roles_possess,
    register_roles_parser,
)
from .status import handle_bos_status  # Phase 10B global health dashboard
from .tenant import (
    handle_tenant_create,
    handle_tenant_info,
    handle_tenant_list,
    handle_tenant_reset,
    handle_tenant_set_quota,
    register_tenant_parser,
)
from .tutorial import register_tutorial_parser  # Interactive tutorial system
from .ui import (
    console,
    create_table,
    print_error,
    print_error_payload,
    print_info,
    print_success,
    print_warning,
)
from .workflow_cmd import handle_workflow, register_workflow_parser
from .xai_cmd import handle_xai_sync, register_xai_parser  # Phase 4: XAI Framework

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


def handle_version(args) -> None:  # noqa: ARG001
    """Print B-OS version information with a getting-started hint."""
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
    print()
    print("Getting started: bos init --wizard  |  bos help  |  bos status")


def handle_status(args):
    try:
        data = make_request("/health")
        if data.get("status") == "error":
            print_error_payload(data, "Failed to fetch daemon health")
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
                f"[green]{status}[/]"
                if status in ("ACTIVE", "healthy", "ok")
                else f"[red]{status}[/]"
            )
            details = str(v.get("detail", v.get("details", "")))
            table.add_row(k, status_fmt, details)

        console.print(table)

    except DaemonConnectionError as e:
        print_error_payload(e.to_payload(), "Daemon unreachable")
        print_info("Ensure the daemon is running: bos daemon start")
        print_info("Check logs at logs/bos.log for details")
        print_info("Try: bos doctor — for automated diagnostics and dependency checks")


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
    except (
        OSError,
        AttributeError,
        yaml.YAMLError,
    ) as _ye:  # file-read or YAML parse error, return stub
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

    # Show progress indicator; suppress it before final output
    if getattr(args, "json", False) is not True:
        print("Running health checks...", end="\r", flush=True)

    required_modules = ["yaml", "rich", "httpx"]
    for mod in required_modules:
        try:
            importlib.import_module(mod)
        except ImportError:
            issues.append(f"Missing dependency: {mod}")

    # Check BOS_ROOT. In daemon-backed and test-isolated flows BOS_ROOT may point
    # at a runtime workspace rather than the code checkout, so only treat missing
    # source-tree dirs as fatal when RPC is also unreachable.
    bos_root = os.environ.get("BOS_ROOT", os.getcwd())
    bos_root_issues: list[str] = []
    if not os.path.isdir(os.path.join(bos_root, "nucleus")):
        bos_root_issues.append(f"nucleus/ directory not found under BOS_ROOT={bos_root}")
    if not os.path.isdir(os.path.join(bos_root, "organs")):
        bos_root_issues.append(f"organs/ directory not found under BOS_ROOT={bos_root}")

    # Check daemon reachability using the same BOS RPC path that daemon-backed
    # CLI commands depend on. The HTTP health endpoint can be slower than the
    # RPC plane, so probing RPC gives users a more truthful answer.
    # Intermediate connection errors are suppressed — only the final result is shown.
    daemon_probe: dict[str, object] | None = None
    try:
        daemon_probe = make_request(
            "/bos/rpc",
            method="POST",
            payload={"uri": "bos://execution/task/list", "params": {}},
        )
        daemon_ok = True
    except DaemonConnectionError:
        # Suppress "Cannot connect" intermediate error; report only in final summary
        daemon_ok = False

    if not daemon_ok:
        issues.extend(bos_root_issues)

    # Record the elapsed health-check latency into the SLO dashboard so that
    # --verbose can surface real P50/P95/P99 values (TD-015).
    _elapsed_ms = (time.monotonic() - t0) * 1000
    try:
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

    # Clear progress indicator before final output
    print(" " * 30, end="\r", flush=True)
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
        from nucleus.Z_Microkernel.engine.metrics_oracle import MetricsOracle
        from organs.D_Monitoring.slo_dashboard import get_slo_dashboard  # type: ignore[import]

        dashboard = get_slo_dashboard()
        oracle = MetricsOracle()

        # Show bos_health window with real percentiles
        _win = dashboard.get_window("bos_health")
        if _win and _win.count > 0:
            console.print("\n[bold]Current Session Latency (bos_health):[/]")
            console.print(
                f"  P50: {_win.p50:.1f} ms  |  P95: {_win.p95:.1f} ms  |  P99: {_win.p99:.1f} ms  |  N={_win.count}"
            )

        # Show real system-wide metrics from Oracle
        success_rate = oracle.get_api_success_rate()
        health_score = oracle.get_system_health_score()
        console.print("\n[bold]System Performance Oracle:[/]")
        console.print(f"  API Success Rate: [bold green]{success_rate * 100:.2f}%[/]")
        console.print(f"  System Health Score: [bold cyan]{health_score * 100:.1f}/100[/]")

        slo_report = oracle.get_slo_report()
        if slo_report:
            console.print("\n[bold]Global SLO Latency (All Endpoints):[/]")
            from rich.table import Table

            table = Table(box=None)
            table.add_column("Endpoint", style="dim")
            table.add_column("P50", justify="right")
            table.add_column("P99", justify="right")
            table.add_column("Samples", justify="right")
            for item in slo_report[:10]:  # Top 10
                table.add_row(
                    item["endpoint"], f"{item['p50']}ms", f"{item['p99']}ms", str(item["count"])
                )
            console.print(table)
        else:
            console.print("[info]SLO:[/] no persistent latency data found in DB")

    except ImportError as exc:
        console.print(f"[info]SLO:[/] unavailable ({exc})")
        print_info("Hint: SLO module or MetricsOracle may not be accessible.")

    # Alert status via alerting module
    try:
        from organs.D_Monitoring.alerting import AlertManager  # type: ignore[import]

        console.print("[info]Alert system:[/] module loaded ✓")
        _ = AlertManager  # confirms importability
    except ImportError as exc:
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
            # 支持多文档 YAML (--- 分隔的多个文档)
            docs = list(yaml.safe_load_all(f))
            soul_data = docs[0] if docs else {}
    except yaml.YAMLError as e:
        print_error(f"Invalid YAML in soul file: {e}")
        print_info("Hint: validate YAML syntax — check indentation, colons, and quoting")
        sys.exit(EXIT_ERROR)
    except (ValueError, OSError) as e:
        print_error(f"Cannot read soul file: {e}")
        print_info("Try: check file permissions — or use bos possess --list to browse roles")
        sys.exit(EXIT_ERROR)

    # Validate required soul structure - 支持两种格式:
    # 1. 新格式: role_id 在顶层 (如 engineer.md)
    # 2. 旧格式: identity.role_id 嵌套 (如 laowang.yaml)
    if not isinstance(soul_data, dict):
        print_error("Soul file must be a YAML mapping (dictionary).")
        sys.exit(EXIT_USAGE)
    if "identity" not in soul_data and "role_id" not in soul_data:
        print_error("Soul file missing required 'identity' or 'role_id' key.")
        sys.exit(EXIT_USAGE)

    # 如果是新格式(role_id在顶层)，转换为旧格式以便后续处理
    if "role_id" in soul_data and "identity" not in soul_data:
        soul_data["identity"] = {
            "role_id": soul_data.get("role_id"),
            "persona": soul_data.get("persona", ""),
            "name": soul_data.get("role_id", "").replace("_", " ").title(),
        }

    # --- Load SOUL.md (Digital Life Constitution) ---
    soul_md_path = os.path.join(os.path.dirname(args.soul_path), "..", "SOUL.md")
    if not os.path.isabs(soul_md_path):
        soul_md_path = os.path.normpath(soul_md_path)

    soul_md_content = ""
    if os.path.isfile(soul_md_path):
        try:
            with open(soul_md_path, encoding="utf-8") as f:
                soul_md_content = f.read()
            print_info(f"📜 Loaded SOUL.md: {os.path.basename(soul_md_path)}")
        except OSError as e:
            print_warning(f"Could not load SOUL.md: {e}")
    else:
        # Try project root
        project_root = os.path.dirname(os.path.dirname(args.soul_path))
        for candidate in [
            os.path.join(project_root, "SOUL.md"),
            os.path.join(project_root, "..", "SOUL.md"),
        ]:
            if os.path.isfile(candidate):
                try:
                    with open(candidate, encoding="utf-8") as f:
                        soul_md_content = f.read()
                    print_info(f"📜 Loaded SOUL.md: {os.path.basename(candidate)}")
                    soul_md_path = candidate
                    break
                except OSError:
                    pass

    # Inject SOUL content into soul_data for session context
    if soul_md_content:
        soul_data["_soul_md"] = soul_md_content
        soul_data["_soul_path"] = soul_md_path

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
    except (OSError, ValueError) as e:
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
    except (json.JSONDecodeError, ValueError, OSError) as e:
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
        from nucleus.interfaces.possession import PossessionSession, PossessionState

        pm._session = PossessionSession(
            session_id=session_id,
            role_id=role_id,
            soul_data={"identity": {"role_id": role_id}},
            state=PossessionState.POSSESSED,
            started_at=time.time(),
            last_heartbeat=time.time(),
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
    control_plane = None
    if args.payload:
        try:
            payload = json.loads(args.payload)
        except json.JSONDecodeError as e:
            print_error_payload(
                {
                    "error": {
                        "code": "invalid_json",
                        "message": str(e),
                        "hint": "Check single/double quotes in your shell command",
                    }
                },
                "Input Error",
            )
            sys.exit(EXIT_USAGE)
    if getattr(args, "control_plane", None):
        try:
            control_plane = json.loads(args.control_plane)
        except json.JSONDecodeError as e:
            print_error_payload(
                {
                    "error": {
                        "code": "invalid_json",
                        "message": str(e),
                        "hint": "Check single/double quotes in your shell command",
                    }
                },
                "Input Error",
            )
            sys.exit(EXIT_USAGE)
    try:
        result = bos_call(args.uri, payload, control_plane=control_plane)
        if result.get("status") == "error":
            print_error_payload(result, f"Call to {args.uri} failed")
            sys.exit(EXIT_ERROR)
        console.print_json(data=result)
    except DaemonConnectionError as e:
        print_error_payload(e.to_payload(), "Daemon unreachable")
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
            print_error_payload(result, "Failed to fetch swarm radar")
            sys.exit(EXIT_ERROR)
    except DaemonConnectionError as e:
        print_error_payload(e.to_payload(), "Daemon unreachable")
        print_info("Try: bos daemon start — swarm radar requires a live daemon connection")
        sys.exit(EXIT_ERROR)
    except (OSError, ValueError) as e:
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
        print_info("Set `BOS_GATEWAY_URL` if the gateway uses a non-default address or port.")
        print_info("Ensure the daemon is running: bos daemon start")
        sys.exit(EXIT_ERROR)
    except (OSError, ValueError) as e:
        print_error(str(e))
        print_info("Try: bos daemon restart — or check gateway logs for details")
        sys.exit(EXIT_ERROR)


def handle_vision(args):
    """Submit a high-level vision to the swarm."""
    try:
        result = bos_call("bos://execution/vision/submit", {"objective": args.objective})
        if result.get("status") == "success":
            print_info(f"✅ Vision submitted successfully. Task ID: {result.get('task_id')}")
        else:
            print_error_payload(result, "Failed to submit vision")
            sys.exit(EXIT_ERROR)
    except DaemonConnectionError as e:
        print_error_payload(e.to_payload(), "Daemon unreachable")
        print_info("Try: bos daemon start — then retry bos vision '<objective>'")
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
            print_error_payload(result, "Failed to query FactGraph")
    except ImportError as e:
        print_error(str(e))
        print_info("Try: bos daemon start — or verify entity name with bos memory --help")


def handle_dashboard(args):  # noqa: ARG001
    """Launch the enhanced modular TUI dashboard."""
    # Optional import for hygiene tests (Audit FIX-01)
    try:
        from organs.D_Economy.organs.eu_visualizer import (
            EUVisualizer,  # noqa: F401
        )
    except ImportError:
        pass

    try:
        from .dashboard import run_dashboard

        run_dashboard()
    except ImportError as e:
        print_error(f"Dashboard unavailable: {e}")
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
    except (AttributeError, DaemonConnectionError, KeyError, OSError, TypeError, ValueError):
        pass

    # Fallback: import ResultBus directly
    if not results:
        try:
            from organs.D_Execution.organs.engine.result_bus import ResultBus  # type: ignore

            rb = ResultBus()
            results = rb.list_results() if hasattr(rb, "list_results") else []
        except (AttributeError, ImportError, OSError, RuntimeError, TypeError, ValueError):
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
    except (AttributeError, DaemonConnectionError, KeyError, OSError, TypeError, ValueError):
        pass

    # Fallback: ResultBus
    if not raw_results:
        try:
            from organs.D_Execution.organs.engine.result_bus import ResultBus  # type: ignore

            rb = ResultBus()
            raw_results = rb.list_results() if hasattr(rb, "list_results") else []
        except (AttributeError, ImportError, OSError, RuntimeError, TypeError, ValueError):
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
        from organs.D_Execution.organs.result_aggregator import ResultAggregator

        aggregator = ResultAggregator()
        report = aggregator.aggregate(task_results, task_id=task_id)
        panel = aggregator.to_rich_panel(report)
        console.print(panel)
        if report.combined_output.strip():
            console.print("\n[bold]Worker Output[/bold]")
            console.print(report.combined_output.strip())
        # Also print markdown for copy-pasteable output when verbose
        if getattr(args, "verbose", False):
            console.print("\n" + report.markdown_report)
    except (OSError, ImportError, KeyError, AttributeError) as _exc:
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


def main():
    # -------------------------------------------------------------------------
    # _BosParser — argparse subclass that surfaces "did you mean?" suggestions
    # when the user types an unknown command.
    # -------------------------------------------------------------------------
    import difflib as _difflib

    class _BosParser(argparse.ArgumentParser):
        """ArgumentParser that prints "did you mean?" hints on typos."""

        # Populated after subparsers are registered (see below)
        _valid_commands: list[str] = []

        def error(self, message: str) -> None:  # type: ignore[override]
            # Try to extract the unknown token from the argparse error string.
            # argparse messages look like: "argument command: invalid choice: 'typo' …"
            unknown = None
            for prefix in ("invalid choice: ", "unrecognized arguments: "):
                if prefix in message:
                    rest = message.split(prefix, 1)[1]
                    unknown = rest.split()[0].strip("'\"")
                    break

            if unknown and self._valid_commands:
                close = _difflib.get_close_matches(unknown, self._valid_commands, n=3, cutoff=0.55)
                if close:
                    suggestions = "  ".join(close)
                    sys.stderr.write(
                        f"bos: unknown command '{unknown}'.\n"
                        f"Did you mean one of these?  {suggestions}\n\n"
                    )
                else:
                    sys.stderr.write(f"bos: unknown command '{unknown}'.\n\n")
                sys.stderr.write("Run 'bos --help' to see all available commands.\n")
                sys.exit(EXIT_USAGE)
            super().error(message)

    parser = _BosParser(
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
    parser.add_argument(
        "--verbose",
        "-v",
        action="store_true",
        default=False,
        help="Enable verbose output — show stack traces, full error details, and API payloads",
    )
    # Store verbose on parser so subcommands can read it
    parser._verbose = False  # type: ignore[attr-defined]

    subparsers = parser.add_subparsers(dest="command", required=False)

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
            '  bos call bos://execution/status --control-plane \'{"role_state":{"role_id":"operator"},"policies":[] }\'\n'
            "\nTip: bos daemon start — ensure the daemon is running first.\n"
        ),
    )
    call_parser.add_argument("uri", help="The URI to call (e.g., bos://economy/ledger/balance)")
    call_parser.add_argument("--payload", help="JSON payload string (must be valid JSON)")
    call_parser.add_argument(
        "--control-plane",
        help="Optional JSON control-plane envelope passed as _control_plane for execution RPCs",
    )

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
    from .task_cmd import register_task_parser

    register_task_parser(subparsers)

    # dev — TRK-018: Unified developer toolbox
    register_dev_parser(subparsers)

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
    from .mcp_cmd import register_mcp_parser

    register_mcp_parser(subparsers)

    # migrate
    register_migrate_parser(subparsers)

    # ask — natural language interface
    register_ask_parser(subparsers)

    # assistant — Phase 4: AI-powered natural language interface
    register_assistant_parser(subparsers)

    # xai — Phase 4: Explainable AI framework
    register_xai_parser(subparsers)

    # heal — Phase 4: Self-healing engine
    register_heal_parser(subparsers)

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

    # economy — EU (Energy Unit) economy management
    register_economy_parser(subparsers)

    # execution — Execution Engine management
    register_execution_parser(subparsers)

    # governance — governance cycles and phases
    register_governance_parser(subparsers)

    # learn — interactive tutorial system
    register_tutorial_parser(subparsers)

    # workflow — execution strategies and thinking paths
    register_workflow_parser(subparsers)

    # genesis — Genesis system management (archetype, ego, spore)
    register_genesis_parser(subparsers)

    # tenant — enterprise EU multi-tenant quota management
    register_tenant_parser(subparsers)

    # logos — Fault tolerance and documentation policy management
    register_logos_parser(subparsers)

    # monitoring — Topology and metrics monitoring
    register_monitoring_parser(subparsers)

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

    # immunity — Immunity system for agent security and quarantine
    register_immunity_parser(subparsers)

    # gateway — P2P network and federation management
    register_gateway_parser(subparsers)

    # init — PRD-003 interactive B-OS onboarding wizard (≤60s to first wow)
    init_p = subparsers.add_parser(
        "init",
        help="Initialize B-OS workspace with guided setup wizard",
        description=(
            "Initialize a new B-OS workspace with step-by-step guided setup.\n\n"
            "Recommended for first-time users — runs an interactive wizard (Step 1/4, 2/4...)\n"
            "that detects domains, checks system health, and shows your next commands.\n\n"
            "  Step 1/4: Welcome & node identity\n"
            "  Step 2/4: LLM provider configuration\n"
            "  Step 3/4: System health check (bos doctor)\n"
            "  Step 4/4: Next steps & quick-start commands\n\n"
            "Re-running on an already-initialized workspace is safe — it prints\n"
            "current state and exits without overwriting configuration.\n\n"
            "Examples:\n"
            "  bos init --wizard          # guided step-by-step setup (recommended)\n"
            "  bos init                   # fast automated init\n"
            "  bos init --auto            # fully non-interactive\n"
            "  bos init --cluster         # init + federation cluster\n"
            "  bos doctor                 # re-check health after init\n"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    init_p.add_argument(
        "--json",
        action="store_true",
        default=False,
        help="Output as machine-readable JSON",
    )
    init_p.add_argument(
        "--cluster",
        action="store_true",
        default=False,
        help="Initialize as cluster node with federation support",
    )
    init_p.add_argument(
        "--bootstrap",
        action="append",
        default=[],
        metavar="ADDR",
        help="Bootstrap node address (can be specified multiple times). "
        "Example: --bootstrap node1:7420 --bootstrap node2:7420",
    )
    init_p.add_argument(
        "--auto",
        action="store_true",
        default=False,
        help="Automated initialization (no prompts, uses defaults/env)",
    )
    init_p.add_argument(
        "--wizard",
        action="store_true",
        default=False,
        help="Step-by-step guided setup wizard (1/4 → 2/4 → 3/4 → 4/4) — recommended for first time",
    )
    init_p.add_argument(
        "--verbose",
        "-v",
        action="store_true",
        default=False,
        help="Show detailed output during initialization",
    )
    _ = init_p  # noqa: F841

    # UX-01: daemon — process lifecycle management (start/stop/status/logs)
    register_daemon_parser(subparsers)

    # RFC-001: pulse — real-time URI holographic pulse monitor
    register_pulse_parser(subparsers)

    # vision (Audit FIX-01)
    from .vision import register_vision_parser

    register_vision_parser(subparsers)

    # help (Audit FIX-01)
    from .help_cmd import register_help_parser

    register_help_parser(subparsers)

    # association [RFC-030]
    from .association import register_association_parser

    register_association_parser(subparsers)

    # Populate did-you-mean list from all registered subcommands
    _BosParser._valid_commands = list(subparsers.choices.keys())

    args = parser.parse_args()

    # ── ISC-9: No-args welcome banner ─────────────────────────────────────────
    if args.command is None:
        from rich.console import Console
        from rich.panel import Panel

        console_local = Console()
        banner_lines = [
            f"[bold cyan]🧠  SharedBrain B-OS CLI[/]  [dim]v{__version__}[/]",
            "",
            "[bold]Welcome! Here are the top commands to get started:[/]",
            "",
            "  [green]bos init[/]              Initialize workspace (first time only)",
            "  [green]bos daemon start[/]      Start the cognitive engine",
            "  [green]bos status[/]            Monitor system health (offline)",
            "  [green]bos health[/]            Check CLI dependencies",
            "  [green]bos help[/]              Full command reference",
            "",
            "[dim]Tip:[/] [dim]bos --help[dim] for global options · [dim]bos <command> --help[dim] for command help[/]",
        ]
        panel = Panel(
            "\n".join(banner_lines),
            title="[bold]B-OS Quick Start[/bold]",
            border_style="cyan",
            padding=(1, 2),
        )
        console_local.print(panel)
        console_local.print(
            "[dim]Run [cyan]bos --verbose[dim] for detailed output · Run [cyan]bos init --wizard[dim] for guided setup[/]"
        )
        sys.exit(EXIT_OK)

    # ── ISC-1/2: Propagate --verbose to global environment for subcommand handlers
    if getattr(args, "verbose", False):
        os.environ["BOS_VERBOSE"] = "1"
    elif os.environ.get("BOS_VERBOSE") == "1":
        # Preserve verbose across subcommand calls if set at top level
        pass

    if args.command == "help":
        from .help_cmd import handle_help

        return handle_help(parser, subparsers, args)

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
        from .task_cmd import handle_task

        handle_task(args)
    elif args.command == "dev":
        from .dev_cmd import handle_dev

        handle_dev(args)
    elif args.command == "vision":
        from .vision import handle_vision

        handle_vision(args)
    elif args.command == "dashboard":
        handle_dashboard(args)
    elif args.command == "pulse" or args.command == "monitor":
        handle_pulse(args)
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
        from .mcp_cmd import handle_mcp

        handle_mcp(args)
    elif args.command == "migrate":
        handle_migrate(args)
    elif args.command == "ask":
        handle_ask(args)
    elif args.command == "assistant":
        sys.exit(handle_assistant_sync(args))
    elif args.command == "xai":
        sys.exit(handle_xai_sync(args))
    elif args.command == "heal":
        sys.exit(handle_heal_sync(args))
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
        from .plugin import handle_plugin

        handle_plugin(args)
    elif args.command == "roles":
        if args.roles_cmd == "list":
            handle_roles_list(args)
        elif args.roles_cmd == "info":
            handle_roles_info(args)
        elif args.roles_cmd == "create":
            handle_roles_create(args)
        elif args.roles_cmd == "delete":
            handle_roles_delete(args)
        elif args.roles_cmd == "possess":
            handle_roles_possess(args)
    elif args.command == "committee":
        handle_committee(args)
    elif args.command == "conductor":
        handle_conductor(args)
    elif args.command == "economy":
        if hasattr(args, "func"):
            args.func(args)
    elif args.command == "execution":
        if hasattr(args, "func"):
            args.func(args)
    elif args.command == "governance":
        if hasattr(args, "func"):
            args.func(args)
    elif args.command == "immunity":
        if hasattr(args, "func"):
            args.func(args)
    elif args.command == "logos":
        if hasattr(args, "func"):
            args.func(args)
    elif args.command == "monitoring":
        if hasattr(args, "func"):
            args.func(args)
    elif args.command == "gateway":
        if hasattr(args, "func"):
            args.func(args)
    elif args.command == "workflow":
        handle_workflow(args)
    elif args.command == "genesis":
        handle_genesis(args)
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
    elif args.command == "learn":
        if hasattr(args, "func"):
            args.func(args)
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
    except Exception as exc:  # noqa: BLE001
        # ISC-2: Verbose mode shows full stack trace
        verbose = os.environ.get("BOS_VERBOSE") == "1"
        from .ui import print_error, print_info

        print_error(f"Fatal error: {exc}")
        if verbose:
            import traceback

            print_info("Full traceback:")
            traceback.print_exc()
        else:
            print_info("Run with --verbose for full traceback: bos --verbose <command>")
        sys.exit(EXIT_ERROR)
