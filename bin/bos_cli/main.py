from __future__ import annotations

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
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Main ≡ Module
# 内涵 ≝ {Main}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, Main)}
# 功能 ⊢ {Init_Main, Execute_Main, Validate_Main}
# =============================================================================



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
from dataclasses import dataclass
from typing import cast

try:
    import yaml  # type: ignore[import-untyped]
except ModuleNotFoundError:  # pragma: no cover - optional dependency in lightweight test envs
    yaml = None  # type: ignore[assignment]

from .api_client import DaemonConnectionError, bos_call, make_request
from .ask import handle_ask
from .command_registry import register_all_commands
from .ui import (
    console,
    create_table,
    print_error,
    print_error_payload,
    print_info,
    print_success,
    print_warning,
)

__version__ = "1.2.0"
SESSION_FILE = os.path.join(os.getcwd(), ".bos_session")

# Exit codes (POSIX convention)
EXIT_OK = 0
EXIT_ERROR = 1
EXIT_USAGE = 2


def _as_object_dict(value: object) -> dict[str, object]:
    if isinstance(value, dict):
        return {str(key): item for key, item in value.items()}
    return {}


def _as_object_list(value: object) -> list[object]:
    return list(value) if isinstance(value, list) else []


def _as_object_dict_list(value: object) -> list[dict[str, object]]:
    return [_as_object_dict(item) for item in _as_object_list(value) if isinstance(item, dict)]


def _as_str_list(value: object) -> list[str]:
    if isinstance(value, dict):
        return [str(key) for key in value.keys()]
    if isinstance(value, list):
        return [str(item) for item in value]
    return []


def _as_str(value: object, default: str = "") -> str:
    if value is None:
        return default
    if isinstance(value, str):
        return value
    return str(value)


def _as_float(value: object, default: float = 0.0) -> float:
    if isinstance(value, bool):
        return float(value)
    if isinstance(value, int | float):
        return float(value)
    if isinstance(value, str):
        try:
            return float(value)
        except ValueError:
            return default
    return default


@dataclass(frozen=True)
class _RoleMeta:
    role_id: str
    persona: str
    capabilities: list[str]
    constraints: list[str]
    ttl: str
    path: str


@dataclass(frozen=True)
class _SwarmNodeRecord:
    node_id: str
    ip_port: str
    status: str
    soul_verified: bool
    capabilities_display: str


@dataclass(frozen=True)
class _ExecutionResultRecord:
    task_id: str
    worker_id: str
    success: bool
    output_text: str
    eu_consumed: float
    duration_s: float
    quality_score: float
    quality_display: str
    error: str
    orchestration_id: str
    orchestration_target: str
    orchestration_goal: str
    control_plane: str
    controller_session_id: str
    controller_node_id: str
    governance_status: str
    governance_history: list[dict[str, object]]
    journey_id: str
    journey_display_name: str
    timestamp_display: str


def _normalize_result_record(value: object) -> _ExecutionResultRecord:
    record = _as_object_dict(value)
    quality_value = record.get("quality_score", record.get("quality", "—"))
    output_value = record.get("output", record.get("result", record.get("data", "(no output)")))
    if isinstance(output_value, dict):
        output_text = json.dumps(output_value, indent=2)
    else:
        output_text = _as_str(output_value, "(no output)")
    return _ExecutionResultRecord(
        task_id=_as_str(record.get("task_id"), ""),
        worker_id=_as_str(record.get("worker_id"), ""),
        success=bool(record.get("success", record.get("status") == "success")),
        output_text=output_text,
        eu_consumed=_as_float(record.get("eu_consumed"), 0.0),
        duration_s=_as_float(record.get("duration_s", record.get("duration")), 0.0),
        quality_score=_as_float(quality_value, 0.0),
        quality_display=(
            f"{_as_float(quality_value, 0.0):.2f}"
            if isinstance(quality_value, (int, float))
            else _as_str(quality_value, "—")
        ),
        error=_as_str(record.get("error"), ""),
        orchestration_id=_as_str(record.get("orchestration_id"), ""),
        orchestration_target=_as_str(record.get("orchestration_target"), ""),
        orchestration_goal=_as_str(record.get("orchestration_goal"), ""),
        control_plane=_as_str(record.get("control_plane"), ""),
        controller_session_id=_as_str(record.get("controller_session_id"), ""),
        controller_node_id=_as_str(record.get("controller_node_id"), ""),
        governance_status=_as_str(record.get("governance_status"), ""),
        governance_history=_as_object_dict_list(record.get("governance_history")),
        journey_id=_as_str(record.get("journey_id"), ""),
        journey_display_name=_as_str(record.get("journey_display_name"), ""),
        timestamp_display=_as_str(
            record.get("timestamp", record.get("created_at", record.get("eu_consumed", "—"))),
            "—",
        ),
    )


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


def handle_version(args: argparse.Namespace) -> None:  # noqa: ARG001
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


def handle_status(args: argparse.Namespace) -> None:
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
        print_info("Check logs at analysis/analysis/logs/bos.log for details")
        print_info("Try: bos doctor — for automated diagnostics and dependency checks")


# =============================================================================
# A1 / A2 helpers — Role Browser & Capability Guidance
# =============================================================================


def _scan_role_files(bos_root: str) -> list[str]:
    """Scan standard role directories for *.yaml / *.yml files."""
    import glob as _glob

    candidates = [
        os.path.join(bos_root, "roles"),
        os.path.join(bos_root, "config", "roles"),
        os.path.join(bos_root, "data", "roles"),
    ]
    found: list[str] = []
    for directory in candidates:
        if os.path.isdir(directory):
            for ext in ("*.yaml", "*.yml"):
                found.extend(_glob.glob(os.path.join(directory, "**", ext), recursive=True))
                found.extend(_glob.glob(os.path.join(directory, ext)))
    # Deduplicate preserving insertion order
    seen: set[str] = set()
    unique: list[str] = []
    for f in found:
        norm = os.path.normpath(f)
        if norm not in seen:
            seen.add(norm)
            unique.append(norm)
    return unique


def _parse_role_meta(path: str) -> _RoleMeta:
    """Parse a role YAML file and extract display metadata."""
    if yaml is None:
        return _RoleMeta(
            role_id=os.path.basename(path),
            persona="?",
            capabilities=[],
            constraints=[],
            ttl="?",
            path=path,
        )
    try:
        with open(path) as fh:
            data = yaml.safe_load(fh) or {}
    except (
        OSError,
        AttributeError,
        yaml.YAMLError,
    ) as _ye:  # file-read or YAML parse error, return stub
        return _RoleMeta(
            role_id=os.path.basename(path),
            persona="?",
            capabilities=[],
            constraints=[],
            ttl="?",
            path=path,
        )

    data_dict = _as_object_dict(data)
    identity = _as_object_dict(data_dict.get("identity"))
    return _RoleMeta(
        role_id=_as_str(identity.get("role_id"), os.path.splitext(os.path.basename(path))[0]),
        persona=_as_str(identity.get("persona", identity.get("name", "—")), "—"),
        capabilities=_as_str_list(data_dict.get("capabilities")),
        constraints=_as_str_list(data_dict.get("constraints")),
        ttl=_as_str(identity.get("ttl", data_dict.get("ttl", "∞")), "∞"),
        path=path,
    )


def _interactive_role_select(role_files: list[str]) -> str | None:
    """Display a table of roles and return the path of the selected role (or None)."""
    metas = [_parse_role_meta(p) for p in role_files]

    # Always render the table first
    table = create_table(
        "Available Roles",
        ["#", "Role ID", "Persona", "Capabilities", "Constraints", "TTL"],
    )
    for i, m in enumerate(metas, start=1):
        caps_str = ", ".join(m.capabilities[:3]) + ("…" if len(m.capabilities) > 3 else "")
        cons_str = ", ".join(m.constraints[:2]) + ("…" if len(m.constraints) > 2 else "")
        table.add_row(
            str(i),
            m.role_id,
            m.persona,
            caps_str or "—",
            cons_str or "—",
            m.ttl,
        )
    console.print(table)

    choices = [f"{m.role_id}  ({m.persona})" for m in metas]
    selected_path: str | None = None

    # Try InquirerPy (arrow-key selection)
    try:
        from InquirerPy import inquirer

        answer = inquirer.select(
            message="Select a role to possess:",
            choices=choices,
        ).execute()
        if isinstance(answer, str):
            return role_files[choices.index(answer)]
    except ImportError:
        pass

    # Try questionary (arrow-key selection)
    try:
        import questionary

        answer = questionary.select(
            "Select a role to possess:",
            choices=choices,
        ).ask()
        if isinstance(answer, str):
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


def _cap_to_commands(caps: list[str], role_id: str) -> list[str]:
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
    caps: list[str],
    constraints: list[str],
    session_id: str,
    ttl: str | None = None,
) -> None:
    """Print a structured capability guidance panel after successful possession."""
    from rich.panel import Panel

    lines: list[str] = []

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


def handle_health(args: argparse.Namespace) -> None:  # noqa: C901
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
        from organs.D_Monitoring.slo_dashboard import get_slo_dashboard as _get_slo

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
        from organs.D_Monitoring.slo_dashboard import get_slo_dashboard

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
        from organs.D_Monitoring.alerting import AlertManager

        console.print("[info]Alert system:[/] module loaded ✓")
        _ = AlertManager  # confirms importability
    except ImportError as exc:
        console.print(f"[info]Alert system:[/] unavailable ({exc})")
        print_info("Hint: alerting module unavailable — check organs/D_Monitoring/alerting.py")


# =============================================================================
# A1 / A2 helpers — Role Browser & Capability Guidance
# =============================================================================


def _soul_data_from_runtime_projection(
    runtime_projection: dict[str, object] | None,
    *,
    role_id: str,
) -> dict[str, object]:
    """Rehydrate a minimal soul_data payload from persisted runtime projection."""
    if not isinstance(runtime_projection, dict):
        return {"identity": {"role_id": role_id}}

    node_identity = runtime_projection.get("node_identity", {})
    role_context = runtime_projection.get("role_context", {})
    if not isinstance(node_identity, dict):
        node_identity = {}
    if not isinstance(role_context, dict):
        role_context = {}

    identity = {
        "role_id": role_id,
        "node_id": str(node_identity.get("node_id", "")),
        "owner_id": str(node_identity.get("owner_id", "")),
        "parent_node_id": str(node_identity.get("parent_node_id", "")),
        "hive_id": str(
            runtime_projection.get(
                "hive_id",
                role_context.get("hive_id", node_identity.get("governance_scope", "")),
            )
        ),
        "governance_scope": str(
            runtime_projection.get(
                "governance_scope",
                role_context.get("governance_scope", node_identity.get("governance_scope", "")),
            )
        ),
        "sovereignty_level": str(
            runtime_projection.get(
                "sovereignty_level",
                role_context.get("sovereignty_level", ""),
            )
        ),
        "persona": str(role_context.get("persona", "")),
        "capabilities": role_context.get("capabilities", []),
        "cockpit_mode": bool(role_context.get("cockpit_mode", False)),
        "control_plane": str(
            runtime_projection.get("control_plane", role_context.get("control_plane", ""))
        ),
        "controller_session_id": str(
            runtime_projection.get(
                "controller_session_id",
                role_context.get("controller_session_id", ""),
            )
        ),
        "controller_node_id": str(
            runtime_projection.get(
                "controller_node_id",
                role_context.get("controller_node_id", ""),
            )
        ),
    }
    return {
        "identity": identity,
        "constraints": role_context.get("constraints", []),
    }


def handle_possess(args: argparse.Namespace) -> None:
    """Load soul file and create a possession session in the daemon."""
    if yaml is None:
        print_error("PyYAML is required for possess command. Install dependency: pyyaml")
        sys.exit(EXIT_ERROR)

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

    # --- Load docs/archive/root_cleanup_20260428/SOUL.md (Digital Life Constitution) ---
    soul_md_path = os.path.join(os.path.dirname(args.soul_path), "..", "docs/archive/root_cleanup_20260428/SOUL.md")
    if not os.path.isabs(soul_md_path):
        soul_md_path = os.path.normpath(soul_md_path)

    soul_md_content = ""
    if os.path.isfile(soul_md_path):
        try:
            with open(soul_md_path, encoding="utf-8") as f:
                soul_md_content = f.read()
            print_info(f"📜 Loaded docs/archive/root_cleanup_20260428/SOUL.md: {os.path.basename(soul_md_path)}")
        except OSError as e:
            print_warning(f"Could not load docs/archive/root_cleanup_20260428/SOUL.md: {e}")
    else:
        # Try project root
        project_root = os.path.dirname(os.path.dirname(args.soul_path))
        for candidate in [
            os.path.join(project_root, "docs/archive/root_cleanup_20260428/SOUL.md"),
            os.path.join(project_root, "..", "docs/archive/root_cleanup_20260428/SOUL.md"),
        ]:
            if os.path.isfile(candidate):
                try:
                    with open(candidate, encoding="utf-8") as f:
                        soul_md_content = f.read()
                    print_info(f"📜 Loaded docs/archive/root_cleanup_20260428/SOUL.md: {os.path.basename(candidate)}")
                    soul_md_path = candidate
                    break
                except OSError:
                    pass

    # Inject SOUL content into soul_data for session context
    if soul_md_content:
        soul_data["_soul_md"] = soul_md_content
        soul_data["_soul_path"] = soul_md_path

    # --- Local in-process possession (always runs, even without daemon) ---
    soul_caps = _as_str_list(soul_data.get("capabilities"))
    soul_constraints = _as_str_list(soul_data.get("constraints"))
    identity = _as_object_dict(soul_data.get("identity"))
    soul_ttl_text = _as_str(identity.get("ttl", soul_data.get("ttl", "")), "")
    soul_ttl: str | None = soul_ttl_text or None

    try:
        from organs.D_Gateway.organs.possession_manager import PossessionError, PossessionManager

        pm = PossessionManager()
        local_session = pm.enter_possession(soul_data)
        projection = None
        if hasattr(pm, "get_current_runtime_projection"):
            projection = pm.get_current_runtime_projection()
        if projection is None and hasattr(local_session, "runtime_projection"):
            projection = local_session.runtime_projection()
        role_ctx = (
            projection.get("role_context", {})
            if isinstance(projection, dict)
            else local_session.role_context()
        )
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
    role_id = _as_str(identity.get("role_id"), "unknown")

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
        print_info("Check logs at analysis/analysis/logs/bos.log for details, or run: bos doctor")
        sys.exit(EXIT_ERROR)
    except (OSError, ValueError) as e:
        print_warning(f"Daemon call failed (non-fatal): {e}")
        print_info("Try: bos daemon start — if you need remote session registration")

    if session_id is None:
        print_error("Could not obtain a session ID (daemon + local both failed).")
        sys.exit(EXIT_ERROR)

    # Save local session context
    runtime_projection = (
        projection if isinstance(projection, dict) else None
    )
    if isinstance(runtime_projection, dict):
        runtime_projection = dict(runtime_projection)
        runtime_projection["session_id"] = session_id
    with open(SESSION_FILE, "w") as f:
        json.dump(
            {
                "session_id": session_id,
                "role_id": role_id,
                "runtime_projection": runtime_projection,
                "updated_at": time.time(),
                "source": "bos possess",
            },
            f,
        )

    print_success(f"🎭 [Possession] Possessed role: {role_id}")
    print_info(f"🔑 Session ID: {session_id}")

    # --- A2: Post-possession capability guidance ---
    _print_capability_guidance(role_id, caps, constraints, session_id, soul_ttl)


def handle_unpossess(args: argparse.Namespace) -> None:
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
    runtime_projection = session_data.get("runtime_projection")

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
        from nucleus.Z_Spore.interfaces.possession import PossessionSession, PossessionState

        pm._session = PossessionSession(
            session_id=session_id,
            role_id=role_id,
            soul_data=_soul_data_from_runtime_projection(runtime_projection, role_id=role_id),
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


def handle_call(args: argparse.Namespace) -> None:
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


def handle_swarm_radar(args: argparse.Namespace) -> None:
    try:
        result = bos_call("bos://execution/swarm/radar")
        if result.get("status") == "success":
            workers = _as_object_dict_list(result.get("data"))
            worker_id_filter = str(getattr(args, "worker_id", "") or "").strip()
            if worker_id_filter:
                workers = [
                    worker
                    for worker in workers
                    if str(worker.get("worker_id", "")).strip() == worker_id_filter
                ]
            if not workers:
                if worker_id_filter:
                    print_info(f"No active worker found for filter: {worker_id_filter}")
                else:
                    print_info("No active workers in the swarm.")
                return

            table = create_table(
                "Active Swarm Workers",
                [
                    "Worker ID",
                    "State",
                    "Governance",
                    "Last Action",
                    "EU Budget",
                    "Consumed",
                    "Control Plane",
                    "Caps",
                ],
            )
            for w in workers:
                budget = _as_float(w.get("eu_budget"), 0.0)
                consumed = _as_float(w.get("eu_consumed"), 0.0)
                pct = (consumed / budget * 100) if budget > 0 else 0
                state = _as_str(w.get("state"), "UNKNOWN")
                state_fmt = f"[green]{state}[/]" if state == "ACTIVE" else state
                governance = str(w.get("governance_status", "") or "ACTIVE")
                if governance == "FROZEN":
                    governance_fmt = f"[red]{governance}[/]"
                elif governance == "DEGRADED":
                    governance_fmt = f"[yellow]{governance}[/]"
                elif governance == "RECLAIMED":
                    governance_fmt = f"[magenta]{governance}[/]"
                else:
                    governance_fmt = governance
                control_plane = str(w.get("control_plane", "") or "passive")
                controller_node = str(w.get("controller_node_id", "")).strip()
                if controller_node:
                    control_plane = f"{control_plane}:{controller_node}"
                last_action = str(w.get("last_governance_action", "")).strip() or "—"
                last_reason = str(w.get("last_governance_reason", "")).strip()
                if last_reason:
                    last_action = f"{last_action} ({last_reason})"

                table.add_row(
                    _as_str(w.get("worker_id"), "—"),
                    state_fmt,
                    governance_fmt,
                    last_action,
                    f"{budget:.1f}",
                    f"{consumed:.1f} ({pct:.1f}%)",
                    control_plane,
                    ", ".join(_as_str_list(w.get("capabilities"))),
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


def handle_swarm_nodes(args: argparse.Namespace) -> None:
    gateway_url = os.environ.get("BOS_GATEWAY_URL", "http://127.0.0.1:8080")
    try:
        import asyncio
        import json

        import httpx
        from rich.console import Console

        from .ui import create_table, print_error, print_info

        async def fetch_nodes() -> dict[str, object]:
            url = f"{gateway_url}/api/v1/swarm/nodes"
            async with httpx.AsyncClient() as client:
                resp = await client.get(url)
                resp.raise_for_status()
                return _as_object_dict(resp.json())

        result = asyncio.run(fetch_nodes())

        if result.get("success"):
            nodes_payload = _as_object_dict(result.get("data"))
            nodes = _as_object_dict_list(nodes_payload.get("nodes"))
            if not nodes:
                print_info("No remote Swarm nodes discovered yet.")
                return

            table = create_table(
                "Distributed Swarm Nodes (P2P)",
                ["Node ID", "IP:Port", "Status", "Soul Verified", "Capabilities"],
            )

            for n in nodes:
                caps_payload = n.get("capabilities", {})
                caps_str = _as_str(caps_payload, "{}")
                if isinstance(caps_payload, str):
                    try:
                        caps_json = _as_object_dict(json.loads(caps_payload))
                        worker_caps = _as_str_list(caps_json.get("workers"))
                        caps_str = ", ".join(worker_caps) if worker_caps else str(caps_json)
                    except (json.JSONDecodeError, ValueError, TypeError):
                        caps_str = caps_payload
                elif isinstance(caps_payload, dict):
                    worker_caps = _as_str_list(caps_payload.get("workers"))
                    caps_str = ", ".join(worker_caps) if worker_caps else str(caps_payload)

                node = _SwarmNodeRecord(
                    node_id=_as_str(n.get("node_id"), "—"),
                    ip_port=f"{_as_str(n.get('ip'), '—')}:{_as_str(n.get('port'), '—')}",
                    status=_as_str(n.get("status"), "UNKNOWN"),
                    soul_verified=bool(n.get("soul_verified")),
                    capabilities_display=caps_str,
                )
                status_fmt = (
                    f"[green]{node.status}[/]"
                    if node.status == "ALIVE"
                    else f"[red]{node.status}[/]"
                )
                verified = "[green]Yes[/]" if node.soul_verified else "[yellow]No[/]"
                table.add_row(
                    node.node_id,
                    node.ip_port,
                    status_fmt,
                    verified,
                    node.capabilities_display,
                )

            Console().print(table)
        else:
            print_error(_as_str(result.get("message"), "Failed to retrieve nodes"))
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


def handle_vision(args: argparse.Namespace) -> None:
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


def handle_memory_query(args: argparse.Namespace) -> None:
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


def handle_dashboard(args: argparse.Namespace) -> None:
    """Launch the B-OS Dashboard v2.0."""
    # Optional import for hygiene tests (Audit FIX-01)
    try:
        from organs.D_Economy.organs.eu_visualizer import (
            EUVisualizer,  # noqa: F401
        )
    except ImportError:
        pass

    # 获取视图参数
    view = getattr(args, "view", None)
    interval = getattr(args, "interval", 2.0)

    # 尝试使用 Dashboard v2.0
    try:
        from .dashboard_v2 import run_dashboard_v2
        run_dashboard_v2(view=view, interval=interval)
        return
    except ImportError as e:
        # 回退到旧版 dashboard
        print_info(f"Dashboard v2.0 not available ({e}), falling back to v1.0")

    try:
        from .dashboard import run_dashboard
        run_dashboard()
    except ImportError as e:
        print_error(f"Dashboard unavailable: {e}")
        print_info("Try: bos daemon restart — or check system load with bos doctor")


# =============================================================================
# A3 — bos results list / bos results show
# =============================================================================


def handle_results_list(args: argparse.Namespace) -> None:
    """Show a table of all execution results."""

    results: list[_ExecutionResultRecord] = []

    # Primary: try daemon BOS URI
    try:
        resp = bos_call("bos://execution/results/list")
        if resp.get("status") == "success":
            results = [_normalize_result_record(item) for item in _as_object_list(resp.get("data"))]
    except (AttributeError, DaemonConnectionError, KeyError, OSError, TypeError, ValueError):
        pass

    # Fallback: import ResultBus directly
    if not results:
        try:
            from organs.D_Execution.organs.engine.result_bus import ResultBus

            rb = ResultBus()
            if hasattr(rb, "list_results"):
                results = [_normalize_result_record(item) for item in rb.list_results()]
        except (AttributeError, ImportError, OSError, RuntimeError, TypeError, ValueError):
            pass

    if not results:
        print_info("No results yet.")
        print_info("Next: run bos task submit --intent '...' --yes, then check bos task status <task_id>.")
        return

    table = create_table(
        "Execution Results",
        ["Task ID", "Worker ID", "Success", "Quality Score", "Timestamp"],
    )
    for r in results:
        success_fmt = "[green]✓[/]" if r.success else "[red]✗[/]"
        table.add_row(
            r.task_id or "—",
            r.worker_id or "—",
            success_fmt,
            r.quality_display,
            r.timestamp_display,
        )

    console.print(table)


def handle_results_show(args: argparse.Namespace) -> None:
    """Show aggregated report for a specific task_id using ResultAggregator."""
    task_id = args.task_id
    raw_results: list[_ExecutionResultRecord] = []

    def _result_home_continue_hint(journey_id: str) -> str:
        if journey_id == "flagship_research":
            return "Review evidence, lineage, and suggested next actions."
        return "Review execution lineage and decide the next operator action."

    def _project_result_home(
        records: list[_ExecutionResultRecord],
    ) -> dict[str, str] | None:
        for record in records:
            if record.journey_id or record.journey_display_name:
                return {
                    "journey_id": record.journey_id or "default",
                    "journey_display_name": record.journey_display_name or record.journey_id,
                    "continue_hint": _result_home_continue_hint(record.journey_id),
                }
        return None

    def _project_orchestration_metadata(
        records: list[_ExecutionResultRecord],
    ) -> dict[str, dict[str, str]]:
        projected: dict[str, dict[str, str]] = {}
        for record in records:
            worker_id = record.worker_id
            if not worker_id:
                continue
            metadata = {
                "orchestration_id": record.orchestration_id,
                "orchestration_target": record.orchestration_target,
                "orchestration_goal": record.orchestration_goal,
                "control_plane": record.control_plane,
                "controller_session_id": record.controller_session_id,
                "controller_node_id": record.controller_node_id,
                "governance_status": record.governance_status,
            }
            if any(metadata.values()):
                projected[worker_id] = {k: v for k, v in metadata.items() if v}
        return projected

    # Primary: try daemon BOS URI
    try:
        resp = bos_call("bos://execution/results/list")
        if resp.get("status") == "success":
            raw_results = [_normalize_result_record(item) for item in _as_object_list(resp.get("data"))]
    except (AttributeError, DaemonConnectionError, KeyError, OSError, TypeError, ValueError):
        pass

    # Fallback: ResultBus
    if not raw_results:
        try:
            from organs.D_Execution.organs.engine.result_bus import ResultBus

            rb = ResultBus()
            if hasattr(rb, "list_results"):
                raw_results = [_normalize_result_record(item) for item in rb.list_results()]
        except (AttributeError, ImportError, OSError, RuntimeError, TypeError, ValueError):
            pass

    matches = [r for r in raw_results if r.task_id == task_id]

    if not matches:
        print_error(f"No results found for task_id: {task_id}")
        print_info("Use 'bos results list' to see available results.")
        print_info(f"If the task is still running, re-check it with 'bos task status {task_id}'.")
        return

    task_results = matches

    # ── Aggregate and render via ResultAggregator ─────────────────────────────
    try:
        from organs.D_Execution.organs.result_aggregator import ResultAggregator

        aggregator = ResultAggregator()
        report = aggregator.aggregate(task_results, task_id=task_id)
        if not getattr(report, "orchestration_metadata", None):
            report.orchestration_metadata = _project_orchestration_metadata(matches)
            if report.orchestration_metadata:
                report.markdown_report = aggregator.to_markdown(report)
        panel = aggregator.to_rich_panel(report)
        console.print(panel)
        if report.combined_output.strip():
            console.print("\n[bold]Worker Output[/bold]")
            console.print(report.combined_output.strip())
        if getattr(report, "orchestration_metadata", None):
            audit_table = create_table(
                "Orchestration Audit",
                ["Worker ID", "Orchestration ID", "Target", "Control Plane"],
            )
            for worker_id, metadata in report.orchestration_metadata.items():
                audit_table.add_row(
                    worker_id,
                    metadata.get("orchestration_id", "—"),
                    metadata.get("orchestration_target", "—"),
                    metadata.get("control_plane", "passive"),
                )
            console.print(audit_table)
        result_home = _project_result_home(matches)
        if result_home:
            result_home_table = create_table(
                "Result Home",
                ["Journey ID", "Journey", "Continue"],
            )
            result_home_table.add_row(
                result_home["journey_id"],
                result_home["journey_display_name"],
                result_home["continue_hint"],
            )
            console.print(result_home_table)
        # Also print markdown for copy-pasteable output when verbose
        if getattr(args, "verbose", False):
            console.print("\n" + report.markdown_report)
    except (OSError, ImportError, KeyError, AttributeError) as _exc:
        # Graceful fallback — show raw Panel
        from rich.panel import Panel

        console.print(f"[yellow]⚠ ResultAggregator unavailable ({_exc}), showing raw output[/]")
        for r in matches:
            console.print(Panel(r.output_text, title=f"📋 Result: {task_id}", border_style="cyan"))


# =============================================================================
# A3.5 — bos research list / bos research open
# =============================================================================

_WKSP_DB_PATH = os.path.expanduser("~/.workspace/data.db")


def handle_research_list(args: argparse.Namespace) -> None:
    """列出 workspace CLI 中的所有研究对象。"""
    import sqlite3

    if not os.path.isfile(_WKSP_DB_PATH):
        print_info("workspace CLI 未安装或尚未使用。")
        print_info("请先运行: workspace research \"你的主题\"")
        return

    conn = sqlite3.connect(_WKSP_DB_PATH)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        "SELECT id, topic, summary, created_at, source_count, follow_ups FROM research WHERE quarantined_at IS NULL AND archived_at IS NULL ORDER BY created_at DESC LIMIT 50"
    ).fetchall()
    conn.close()

    if not rows:
        print_info("暂无研究对象。")
        print_info("试试: workspace research \"一个主题\"  或   bos research list --all")
        return

    table = create_table(
        "研究对象列表（来自 workspace）",
        ["ID", "主题", "来源", "追问", "时间"],
    )
    for r in rows:
        fups = len(json.loads(r["follow_ups"] or "[]"))
        ts = time.strftime("%m-%d %H:%M", time.localtime(float(r["created_at"])))
        table.add_row(
            str(r["id"]),
            r["topic"][:48],
            str(r["source_count"] or 0),
            str(fups),
            ts,
        )
    console.print(table)
    print_info("提示: 使用 bos research open <ID> 查看详情")


def handle_research_open(args: argparse.Namespace) -> None:
    """查看研究详情。"""
    import sqlite3

    if not os.path.isfile(_WKSP_DB_PATH):
        print_error("workspace CLI 数据库不存在。请先运行 workspace research 创建。")
        return

    conn = sqlite3.connect(_WKSP_DB_PATH)
    conn.row_factory = sqlite3.Row
    row = conn.execute(
        "SELECT id, topic, summary, full_text, created_at, source_count, follow_ups, tags FROM research WHERE id = ?",
        (args.research_id,),
    ).fetchone()
    conn.close()

    if row is None:
        print_error(f"未找到 ID={args.research_id} 的研究。试试: bos research list")
        return

    from rich.panel import Panel

    ts = time.strftime("%Y-%m-%d %H:%M", time.localtime(float(row["created_at"])))
    header = f"[bold]{row['topic']}[/bold]    [dim]ID: {row['id']} · {ts} · {row['source_count']} 来源[/dim]"
    console.print(Panel(header, border_style="cyan"))

    if args.full:
        full_text = row["full_text"] or "（无全文）"
        console.print(Panel(full_text[:2000], title="全文", border_style="green"))
    else:
        summary = row["summary"] or "（无摘要）"
        console.print(Panel(summary[:500], title="摘要", border_style="green"))

    follow_ups = json.loads(row["follow_ups"] or "[]")
    if follow_ups:
        fup_table = create_table("追问记录", ["时间", "问题", "答复"])
        for item in follow_ups[-5:]:
            q_ts = time.strftime("%m-%d %H:%M", time.localtime(float(item.get("timestamp", 0))))
            fup_table.add_row(q_ts, str(item.get("question", ""))[:40], str(item.get("answer", ""))[:60])
        console.print(fup_table)

    print_info(f"在 workspace 中访问: workspace research --open {row['id']}")
    print_info(f"追问: workspace research --ask {row['id']} \"你的问题\"")


# =============================================================================
# A4 — bos mcp start / stop / status
# =============================================================================


def build_parser() -> tuple[
    argparse.ArgumentParser,
    argparse._SubParsersAction[argparse.ArgumentParser],
]:
    # -------------------------------------------------------------------------
    # _BosParser — argparse subclass that surfaces "did you mean?" suggestions
    # when the user types an unknown command.
    # -------------------------------------------------------------------------
    import difflib as _difflib

    class _BosParser(argparse.ArgumentParser):
        """ArgumentParser that prints "did you mean?" hints on typos."""

        # Populated after subparsers are registered (see below)
        _valid_commands: list[str] = []
        def error(self, message: str) -> None:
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

    subparsers = parser.add_subparsers(dest="command", required=False)

    register_all_commands(subparsers)

    # Populate did-you-mean list from all registered subcommands
    _BosParser._valid_commands = list(subparsers.choices.keys())

    return parser, cast("argparse._SubParsersAction[argparse.ArgumentParser]", subparsers)


def main() -> None:
    parser, subparsers = build_parser()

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

        handle_help(parser, subparsers, args)
        return
    if args.command == "ecosystem":
        from .ecosystem_cmd import handle_ecosystem

        handle_ecosystem(args)
        return

    if args.command == "status":
        from .status import handle_bos_status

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
        from .pulse import handle_pulse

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
    elif args.command == "research":
        if args.research_cmd == "list":
            handle_research_list(args)
        elif args.research_cmd == "open":
            handle_research_open(args)
    elif args.command == "mcp":
        from .mcp_cmd import handle_mcp

        handle_mcp(args)
    elif args.command == "migrate":
        from .migrate import handle_migrate

        handle_migrate(args)
    elif args.command == "ask":
        handle_ask(args)
    elif args.command == "assistant":
        from .assistant_cmd import handle_assistant_sync

        sys.exit(handle_assistant_sync(args))
    elif args.command == "xai":
        from .xai_cmd import handle_xai_sync

        sys.exit(handle_xai_sync(args))
    elif args.command == "heal":
        from .heal_cmd import handle_heal_sync

        sys.exit(handle_heal_sync(args))
    elif args.command == "federation":
        from .federation import (
            handle_federation_approval_pending,
            handle_federation_approval_show,
            handle_federation_approval_submit,
            handle_federation_connect,
            handle_federation_disconnect,
            handle_federation_doctor,
            handle_federation_guide,
            handle_federation_ping,
            handle_federation_status,
        )

        if args.federation_cmd == "guide":
            handle_federation_guide(args)
        elif args.federation_cmd == "doctor":
            handle_federation_doctor(args)
        elif args.federation_cmd == "status":
            handle_federation_status(args)
        elif args.federation_cmd == "ping":
            handle_federation_ping(args)
        elif args.federation_cmd == "connect":
            handle_federation_connect(args)
        elif args.federation_cmd == "disconnect":
            handle_federation_disconnect(args)
        elif args.federation_cmd == "approval-pending":
            handle_federation_approval_pending(args)
        elif args.federation_cmd == "approval-show":
            handle_federation_approval_show(args)
        elif args.federation_cmd == "approval-submit":
            handle_federation_approval_submit(args)
    elif args.command == "approval":
        from .approval import (
            handle_approval_doctor,
            handle_approval_guide,
            handle_approval_pending,
            handle_approval_show,
            handle_approval_submit,
        )

        if args.approval_cmd == "guide":
            handle_approval_guide(args)
        elif args.approval_cmd == "doctor":
            handle_approval_doctor(args)
        elif args.approval_cmd == "pending":
            handle_approval_pending(args)
        elif args.approval_cmd == "show":
            handle_approval_show(args)
        elif args.approval_cmd == "submit":
            handle_approval_submit(args)
    elif args.command == "plugin":
        from .plugin import handle_plugin

        handle_plugin(args)
    elif args.command == "roles":
        from .roles import (
            handle_roles_create,
            handle_roles_delete,
            handle_roles_info,
            handle_roles_list,
            handle_roles_possess,
        )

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
        from .committee import handle_committee

        handle_committee(args)
    elif args.command == "conductor":
        from .conductor_cmd import handle_conductor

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
        from .workflow_cmd import handle_workflow

        handle_workflow(args)
    elif args.command == "genesis":
        from .genesis import handle_genesis

        handle_genesis(args)
    elif args.command == "tenant":
        from .tenant import (
            handle_tenant_create,
            handle_tenant_info,
            handle_tenant_list,
            handle_tenant_reset,
            handle_tenant_set_quota,
        )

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
        from .doctor import handle_doctor

        handle_doctor(args)
    elif args.command == "version":
        handle_version(args)
    elif args.command == "init":
        from .init_cmd import handle_init

        handle_init(args)
    elif args.command == "learn":
        if hasattr(args, "func"):
            args.func(args)
    elif args.command == "ext":
        from .ext_cmd import handle_ext

        handle_ext(args)
    elif args.command == "harness":
        from .harness import handle_harness_level, handle_harness_status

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
