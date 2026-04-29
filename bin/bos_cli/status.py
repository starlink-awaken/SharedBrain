from __future__ import annotations

# ---
# Type: Tool
# Status: ACTIVE
# Version: 1.0.0
# Owner: "@Builder"
# Layer: L0
# Summary: bos status — global health dashboard for B-OS (Phase 10B).
# Tags:
#   - cli
#   - status
#   - observability
# Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
# ---
# =============================================================================
# 0. Formal Summary
# =============================================================================
# Status_CLI ≡ Module
# Extension  : {handle_bos_status, register_status_parser, collect_system_status}
# Supersets  : {e | e ∈ Bin ∧ implements(e, Status_CLI)}
# Functions  : {System_Health, Domain_Maturity, Alert_Summary}
# =============================================================================
# bos status — offline global health dashboard (no daemon required).
import argparse
import importlib.util
import json
import os
import subprocess
from collections.abc import Callable
from datetime import date
from pathlib import Path
from types import ModuleType
from typing import Protocol, cast

from .bootstrap import PROJECT_ROOT


# Defer heavy imports
class _ConsoleLike(Protocol):
    def print(
        self, *objects: object, justify: str | None = None, **kwargs: object
    ) -> None: ...

    def rule(self, title: str = "", **kwargs: object) -> None: ...


class _UIModuleLike(Protocol):
    console: _ConsoleLike

    def print_error(self, message: str) -> None: ...
    def print_info(self, message: str) -> None: ...
    def print_success(self, message: str) -> None: ...


_PrintFn = Callable[[str], None]


def _get_hashlib() -> ModuleType:
    import hashlib

    return hashlib


def _get_json() -> ModuleType:
    import json

    return json


def _get_date() -> type[date]:
    return date


def _get_ui() -> _UIModuleLike:
    from . import ui

    return cast(_UIModuleLike, ui)


_API_PORT = int(os.environ.get("BOS_API_PORT", "7420"))
_MCP_PORT = int(os.environ.get("BOS_MCP_PORT", "7421"))
_HEALTH_PORT = int(os.environ.get("BOS_HEALTH_PORT", "8080"))

# ---------------------------------------------------------------------------
# docs/archive/root_cleanup_20260428/SOUL.md constitutional axioms — rotated daily in the Axiom Footer
# ---------------------------------------------------------------------------
_SOUL_AXIOMS: list[str] = [
    "(S0) ∃!Self: Self.name = 'SharedBrain' ∧ Self.type = DigitalLife",
    "(S1) ∀action ∈ System: compliesWith(action, SOUL) ∨ reject(action)",
    "Rule-A (Aesthetics): High symmetry, low entropy, high quality → energy reward",
    "Rule-S (Self-Reflection): L3/L4 experience → L2+ meta-rules (periodic back-propagation)",
    "Rule-C (Continuity): Vitality anchored to persistent assets; ephemeral-only cache forbidden",
    "Rule-F (Intent Intake): External tasks as nutrition; Intent Assimilation acquires negentropy",
    "Rule-E (Evolution): Mutations propagate through prototype library, ensuring architectural coherence",
    "Rule-D (Distributed Robustness): Node failure must not collapse global consciousness; synapses self-heal",
    "Rule-R (Resource Conservation): All actions within quota; Load > 90% triggers degradation protocol",
    "Rule-I (Interrupt Priority): INT0-INT1 hold absolute preemption; life safety first",
]


def _daily_axiom() -> str:
    """[RFC-034] Dynamically parse and return an axiom from docs/archive/root_cleanup_20260428/SOUL.md."""
    date_cls = _get_date()
    hashlib_mod = _get_hashlib()

    # 动态读取 docs/archive/root_cleanup_20260428/SOUL.md 中的公理
    soul_file = PROJECT_ROOT / "docs/archive/root_cleanup_20260428/SOUL.md"
    axioms = []
    if soul_file.exists():
        try:
            content = soul_file.read_text(encoding="utf-8")
            import re

            # 提取类似 "Rule-A", "(S1)", "- 必须" 的高亮条目
            matches = re.findall(r"^(?:-|\d+\.|[A-Z0-9-]{3,}:)(.*)", content, re.MULTILINE)
            axioms = [m.strip() for m in matches if 10 < len(m.strip()) < 100]
        except (OSError, UnicodeError):
            pass

    if not axioms:
        axioms = _SOUL_AXIOMS

    day_key = date_cls.today().isoformat().encode()
    idx = int(hashlib_mod.md5(day_key).hexdigest(), 16) % len(axioms)  # noqa: S324
    return axioms[idx]


_API_PORT = int(os.environ.get("BOS_API_PORT", "7420"))
_MCP_PORT = int(os.environ.get("BOS_MCP_PORT", "7421"))
_HEALTH_PORT = int(os.environ.get("BOS_HEALTH_PORT", "8080"))


# ---------------------------------------------------------------------------
# Optional rich console (lazy proxy)
# ---------------------------------------------------------------------------
class _UIProxy:
    def print(self, *objects: object, justify: str | None = None, **kwargs: object) -> None:
        _get_ui().console.print(*objects, justify=justify, **kwargs)

    def rule(self, title: str = "", **kwargs: object) -> None:
        _get_ui().console.rule(title, **kwargs)

    def __repr__(self) -> str:
        return repr(_get_ui().console)


console = _UIProxy()


def _get_print_error() -> _PrintFn:
    return _get_ui().print_error


def _get_print_info() -> _PrintFn:
    return _get_ui().print_info


def _get_print_success() -> _PrintFn:
    return _get_ui().print_success


def _is_rich() -> bool:
    try:
        return importlib.util.find_spec("rich.console") is not None
    except ModuleNotFoundError:
        return False


def _coerce_int(value: object, default: int = 0) -> int:
    """Best-effort integer coercion for mixed probe payloads."""
    if isinstance(value, bool):
        return int(value)
    if isinstance(value, int):
        return value
    if isinstance(value, float):
        return int(value)
    if isinstance(value, str):
        try:
            return int(value)
        except ValueError:
            return default
    return default


def _coerce_float(value: object, default: float = 0.0) -> float:
    """Best-effort float coercion for mixed probe payloads."""
    if isinstance(value, bool):
        return float(value)
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        try:
            return float(value)
        except ValueError:
            return default
    return default


def _module_source_exists(module_name: str) -> bool:
    """Return True when a module or package source exists on disk.

    This is intentionally filesystem-only: status probes must not import
    runtime-heavy packages just to answer availability questions.
    """
    module_path = Path(*module_name.split("."))
    candidates = [
        PROJECT_ROOT / module_path.with_suffix(".py"),
        PROJECT_ROOT / module_path / "__init__.py",
    ]
    return any(candidate.exists() for candidate in candidates)


# ---------------------------------------------------------------------------
# Domain maturity data — DYNAMIC computation from live filesystem
# PRD-010: No static _DOMAIN_MATURITY dict; all values derived from organs/D-*/
# ---------------------------------------------------------------------------

# Domain metadata: labels and notes remain descriptive constants; maturity_pct
# is computed at runtime from the number of live source files per domain.
_DOMAIN_META: dict[str, dict[str, str]] = {
    "D-Gateway": {"phase": "10A", "note": "API & federation layer"},
    "D-Execution": {"phase": "10A", "note": "Task execution & workers"},
    "D-Memory": {"phase": "10A", "note": "Storage & retrieval"},
    "D-Monitoring": {
        "phase": "10C",
        "note": "Metrics, SLO, alerting, RLDashboard (Phase 10C improved)",
    },
    "D-Governance": {
        "phase": "10C",
        "note": "Committee, ADR, CognitiveLoop, EvolutionMetrics (Phase 10C improved)",
    },
    "D-Identity": {"phase": "10A", "note": "Roles, RBAC, possession"},
    "D-Reasoning": {"phase": "10A", "note": "Strategy & thinking paths"},
    "D-Communication": {"phase": "10A", "note": "Federation & collaboration"},
    "D-Platform": {"phase": "10A", "note": "Core infrastructure"},
    "D-Adaptation": {"phase": "10A", "note": "ML/RL & learning loops"},
}

# Maximum Python source files per domain to represent 100% maturity
_DOMAIN_FILE_CEILING = 30


def _discover_live_domains() -> list[tuple[str, Path]]:
    """Return canonical live domain names with their backing filesystem path."""
    organs_dir = PROJECT_ROOT / "organs"
    if not organs_dir.exists():
        return []

    discovered: list[tuple[str, Path]] = []
    seen: set[str] = set()
    domain_dirs = sorted(
        path
        for path in organs_dir.iterdir()
        if path.is_dir() and (path.name.startswith("D-") or path.name.startswith("D_"))
    )
    for path in domain_dirs:
        canonical_name = path.name.replace("_", "-")
        if canonical_name in seen:
            continue
        seen.add(canonical_name)
        discovered.append((canonical_name, path))
    return discovered


def _compute_domain_maturity() -> dict[str, dict[str, object]]:
    """Compute domain maturity dynamically from live organs/ directory.

    maturity_pct is derived from the count of .py source files in each D-*
    subdirectory, normalised against _DOMAIN_FILE_CEILING. Only domains that
    actually exist on disk are reported, so the dashboard stays aligned with
    the current repository layout instead of historical placeholders.
    """
    result: dict[str, dict[str, object]] = {}
    for canonical_name, path in _discover_live_domains():
        meta = _DOMAIN_META.get(
            canonical_name,
            {"phase": "unknown", "note": "Discovered from filesystem"},
        )
        py_count = sum(1 for _ in path.rglob("*.py"))
        maturity_pct = min(100, round(py_count / _DOMAIN_FILE_CEILING * 100))
        result[canonical_name] = {
            "label": canonical_name,
            "maturity_pct": maturity_pct,
            "phase": meta["phase"],
            "note": meta["note"],
        }

    return result


def _progress_bar(pct: int, width: int = 10) -> str:
    """Return a text progress bar like ████████░░."""
    filled = round(pct / 100 * width)
    empty = width - filled
    return "█" * filled + "░" * empty


# ---------------------------------------------------------------------------
# Subsystem probes (all gracefully degrade)
# ---------------------------------------------------------------------------


def _probe_metrics() -> dict[str, object]:
    """Passively detect whether the metrics subsystem is present."""
    module_name = "organs.D_Monitoring.organs.metrics_collector"
    if not _module_source_exists(module_name):
        return {"available": False, "collector": None, "mode": "missing"}

    metrics_db = PROJECT_ROOT / "data" / "db" / "organs" / "monitoring" / "metrics.db"
    return {
        "available": True,
        "collector": "MetricsCollector",
        "mode": "passive",
        "db_present": metrics_db.exists(),
    }


def _probe_alerts() -> dict[str, object]:
    """Passively detect whether the alert subsystem is present."""
    module_name = "organs.D_Monitoring.organs.alert_router"
    if not _module_source_exists(module_name):
        return {"available": False, "active_count": 0, "mode": "missing"}

    alerts_db = PROJECT_ROOT / "data" / "db" / "organs" / "monitoring" / "alerts.db"
    return {
        "available": True,
        "active_count": 0,
        "mode": "passive",
        "db_present": alerts_db.exists(),
    }


def _probe_workers() -> dict[str, object]:
    """Passively detect worker subsystem availability.

    Avoid instantiating WorkerRegistry because that import path currently
    drags in runtime membranes and security side effects.
    """
    module_name = "organs.D_Execution.organs.worker_registry"
    if not _module_source_exists(module_name):
        return {"available": False, "count": 0, "mode": "missing"}
    return {"available": True, "count": 0, "mode": "passive"}


def _probe_last_gate_review() -> dict[str, object]:
    """Try to get last gate review result."""
    try:
        completed_dir = PROJECT_ROOT / "docs" / "exec-plans" / "completed"
        if completed_dir.exists():
            files = sorted(
                completed_dir.glob("*.md"),
                key=lambda p: p.stat().st_mtime,
                reverse=True,
            )
            if files:
                return {"available": True, "last_file": files[0].name}
        return {"available": False, "last_file": None}
    except OSError:
        return {"available": False, "last_file": None}


def _discover_test_inventory() -> int:
    """Return the number of discovered test files without claiming execution success."""
    try:
        test_dir = PROJECT_ROOT / "tests"
        if test_dir.exists():
            return sum(1 for _ in test_dir.rglob("test_*.py"))
        return 0
    except OSError:
        return 0


def _probe_evolution() -> dict[str, object]:
    """Passively report evolution inventory without opening governance databases."""
    module_name = "organs.D_Governance.organs.evolution_metrics"
    if not _module_source_exists(module_name):
        return {
            "available": False,
            "archetypes": 0,
            "adrs": 0,
            "success_rate_pct": None,
            "knowledge_entries": 0,
            "mode": "missing",
        }

    archetypes_dir = PROJECT_ROOT / "nucleus" / "Z-Spore" / "archetypes"
    adr_dir = PROJECT_ROOT / "docs" / "90-internal" / "governance" / "adr"
    archetype_files = (
        sum(1 for p in archetypes_dir.rglob("*") if p.is_file()) if archetypes_dir.exists() else 0
    )
    adr_files = sum(1 for p in adr_dir.glob("*.md")) if adr_dir.exists() else 0
    return {
        "available": True,
        "archetypes": archetype_files,
        "adrs": adr_files,
        "success_rate_pct": None,
        "knowledge_entries": 0,
        "mode": "passive",
    }


# ---------------------------------------------------------------------------
# Main collector
# ---------------------------------------------------------------------------


def _probe_daemon_health() -> dict[str, object]:
    """UX-03: Try to get real health data from the running daemon.

    Returns a dict with ``online`` bool and optional live fields when the
    daemon's /health endpoint responds.  Never raises.
    """
    import json
    import os
    import urllib.request

    port = int(os.environ.get("BOS_API_PORT", "7420"))
    url = os.environ.get("BOS_DAEMON_URL", f"http://127.0.0.1:{port}") + "/health"
    try:
        with urllib.request.urlopen(url, timeout=5.0) as resp:
            data: dict[str, object] = json.loads(resp.read().decode())
        return {"online": True, "data": data}
    except (json.JSONDecodeError, ValueError, OSError):
        return {"online": False, "data": {}}


def _probe_ports() -> dict[int, bool]:
    """UX-03: Check whether B-OS ports are actually listening.

    Uses a non-blocking socket connect to 127.0.0.1 for each well-known
    port.  Returns a dict mapping port → bool (True = something is listening).
    Never raises.
    """
    import socket

    ports = {_API_PORT: False, _MCP_PORT: False, _HEALTH_PORT: False}
    for port in ports:
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=0.5):
                ports[port] = True
        except OSError:
            pass
    return ports


def _count_configured_domains() -> int:
    """UX-03: Count actual organs/D-* directories present on disk.

    Returns the filesystem-verified count; never uses hardcoded constants.
    """
    return len(_discover_live_domains())


def _probe_federation() -> dict[str, object]:
    """[Evolution V4] Probe P2P federation status via Daemon RPC."""
    from .api_client import DaemonConnectionError, bos_call

    try:
        res = bos_call("bos://gateway/p2p/status", {})
        if res.get("status") == "success":
            return {
                "online": True,
                "node_count": res.get("node_count", 0),
                "node_id": res.get("node_id", "?"),
            }
        return {"online": False, "node_count": 0}
    except (AttributeError, DaemonConnectionError, KeyError, OSError, TypeError, ValueError):
        return {"online": False, "node_count": 0}


def collect_system_status(verbose: bool = False) -> dict[str, object]:
    """Collect all system health data (always returns a dict, never raises).

    UX-03: When the daemon is online, uses real /health data rather than
    filesystem estimates.  When offline, labels estimated values clearly.
    """
    metrics = _probe_metrics()
    alerts = _probe_alerts()
    workers = _probe_workers()
    gate = _probe_last_gate_review()
    evolution = _probe_evolution()
    discovered_tests = _discover_test_inventory()
    federation = _probe_federation()

    # UX-03: quick daemon probe (non-blocking, 1.5 s timeout)
    daemon_probe = _probe_daemon_health()
    daemon_online: bool = bool(daemon_probe.get("online", False))
    raw_daemon_data = daemon_probe.get("data", {})
    daemon_data: dict[str, object] = raw_daemon_data if isinstance(raw_daemon_data, dict) else {}

    # UX-03: real port status (socket-level, not HTTP)
    port_status = _probe_ports()

    live_domain_maturity = _compute_domain_maturity()
    # UX-03: domain count from actual filesystem, not hardcoded constant
    configured_domains = _count_configured_domains()
    active_domains = sum(
        1 for d in live_domain_maturity.values() if _coerce_int(d["maturity_pct"]) > 0
    )
    avg_maturity = round(
        sum(_coerce_int(d["maturity_pct"]) for d in live_domain_maturity.values())
        / max(len(live_domain_maturity), 1)
    )
    daemon_status = str(daemon_data.get("status", "")).upper()
    if daemon_online:
        overall_health = (
            daemon_status if daemon_status in {"HEALTHY", "DEGRADED", "UNHEALTHY"} else "HEALTHY"
        )
    else:
        # Runtime health should reflect the live system, not repository file counts.
        overall_health = "DEGRADED"

    domains_detail: list[dict[str, object]] = [
        {
            "name": k,
            "maturity_pct": _coerce_int(v["maturity_pct"]),
            "phase": v["phase"],
            "note": v["note"],
            "bar": _progress_bar(_coerce_int(v["maturity_pct"])),
        }
        for k, v in live_domain_maturity.items()
    ]

    # UX-03: label tests_status honestly based on daemon availability
    if daemon_online:
        # Prefer daemon-reported test status when available
        tests_status: str = str(daemon_data.get("tests_status", "unverified"))
        uptime: object = daemon_data.get("uptime_seconds", "online")
    else:
        tests_status = "unverified"
        uptime = "offline"

    # Read version from version.json at project root
    import json as _json

    _version_str = "?"
    try:
        _vpath = PROJECT_ROOT / "version.json"
        _version_str = _json.loads(_vpath.read_text()).get("version", "?")
    except (json.JSONDecodeError, ValueError, OSError):
        pass

    # Load real system metrics from MetricsOracle
    health_score = 0.0
    api_success_rate = 1.0
    try:
        from nucleus.Z_Microkernel.engine.metrics_oracle import MetricsOracle

        oracle = MetricsOracle()
        health_score = oracle.get_system_health_score()
        api_success_rate = oracle.get_api_success_rate()
    except (ImportError, AttributeError):
        pass

    status: dict[str, object] = {
        "health": overall_health,
        "health_score": health_score,
        "api_success_rate": api_success_rate,
        "daemon_online": daemon_online,
        "version": {"version": _version_str},
        "domains_configured": configured_domains,
        "domains_active": active_domains,
        "domains_total": configured_domains,  # truth from filesystem
        "uptime": uptime,
        "tests_status": tests_status,
        "tests_discovered": discovered_tests,
        "tests_note": "" if daemon_online else "[daemon offline — run count unavailable]",
        "avg_maturity_pct": avg_maturity,
        "domains": domains_detail,
        "ports": {
            "api": {"port": _API_PORT, "listening": port_status.get(_API_PORT, False)},
            "mcp": {"port": _MCP_PORT, "listening": port_status.get(_MCP_PORT, False)},
            "health": {
                "port": _HEALTH_PORT,
                "listening": port_status.get(_HEALTH_PORT, False),
            },
        },
        "alerts": {
            "active": alerts.get("active_count", 0),
            "subsystem_available": alerts.get("available", False),
        },
        "workers": {
            "count": workers.get("count", 0),
            "subsystem_available": workers.get("available", False),
        },
        "metrics": {
            "subsystem_available": metrics.get("available", False),
        },
        "last_gate_review": gate.get("last_file"),
        "evolution": {
            "available": evolution.get("available", False),
            "archetypes": evolution.get("archetypes", 0),
            "adrs": evolution.get("adrs", 0),
            "success_rate_pct": evolution.get("success_rate_pct", 0.0),
            "knowledge_entries": evolution.get("knowledge_entries", 0),
        },
        "federation": federation,
    }

    if verbose:
        status["probes"] = {
            "metrics": metrics,
            "alerts": alerts,
            "workers": workers,
            "gate_review": gate,
            "evolution": evolution,
            "daemon": daemon_probe,
        }

    return status


# ---------------------------------------------------------------------------
# Display
# ---------------------------------------------------------------------------


def _port_indicator(listening: bool, port: int) -> str:
    """Return a human-readable port status indicator."""
    if listening:
        return f"● {port} (listening)"
    return f"○ {port} (not running)"


def _render_status_text(data: dict[str, object], verbose: bool = False) -> None:
    """Render the status dashboard as human-readable text."""
    health = data.get("health", "UNKNOWN")
    health_icon = "✅" if health == "HEALTHY" else "⚠️"
    configured_domains = data.get("domains_configured", data.get("domains_total", "?"))
    active_domains = data.get("domains_active", 0)
    uptime = data.get("uptime", "unknown")
    tests_status = str(data.get("tests_status", "unknown"))
    tests_note = str(data.get("tests_note", "")).strip()
    tests_discovered = data.get("tests_discovered", "?")
    daemon_online: bool = bool(data.get("daemon_online", False))
    if daemon_online:
        daemon_indicator = "✅ [bold green]online[/]"
    else:
        # UX Lubrication: Provide exact command to fix
        daemon_indicator = "○ [bold yellow]offline[/]  [dim](Fix: run [white]bos daemon start[/])"

    # UX-03: port status from real socket probes
    ports_data = data.get("ports", {})
    api_port = ports_data.get("api", {}) if isinstance(ports_data, dict) else {}
    mcp_port = ports_data.get("mcp", {}) if isinstance(ports_data, dict) else {}
    hlt_port = ports_data.get("health", {}) if isinstance(ports_data, dict) else {}
    api_listening = bool(api_port.get("listening", False)) if isinstance(api_port, dict) else False
    mcp_listening = bool(mcp_port.get("listening", False)) if isinstance(mcp_port, dict) else False
    hlt_listening = bool(hlt_port.get("listening", False)) if isinstance(hlt_port, dict) else False

    health_score = _coerce_float(data.get("health_score", 0.0))
    api_success = _coerce_float(data.get("api_success_rate", 1.0), default=1.0)

    console.rule("[bold cyan]B-OS System Status")

    # --- [RFC-034] Biological ASCII Art ---
    import random

    ascii_arts = [
        # Fractal Brain
        "[cyan]"
        r"      .     .       .  .   . .   .   ." + "\n"
        r"    .    .   .  .       . .    .     ." + "\n"
        r" .  .    . .  ..  ...  ..   .   .  .  " + "\n"
        r".   .   .  .   .  ...  .   .   .   .  " + "\n"
        r"  .   .  ..    .  ...  .    ..  .   . " + "\n"
        r"   . .  .   .  .  ...  .  .   .  . .  " + "\n"
        r"    .    .   .  . ... .  .   .    .   " + "\n"
        r"      .     .    .....    .     .     " + "\n"
        r"         .        ...        .        " + "\n"
        r"                   .                  [/]",
        # Leviathan Node
        "[magenta]"
        r"      /\  /\  /\  /\  /\      " + "\n"
        r"     /  \/  \/  \/  \/  \     " + "\n"
        r"    /    \  /    \  /    \    " + "\n"
        r"   /      \/      \/      \   " + "\n"
        r"  /  B-OS  \      /  V9.0  \  " + "\n"
        r" /          \    /          \ " + "\n"
        r"/____________\  /____________\ " + "\n"
        r"\            /  \            /" + "\n"
        r" \          /    \          / " + "\n"
        r"  \        /      \        /  " + "\n"
        r"   \      /\      /\      /   " + "\n"
        r"    \    /  \    /  \    /    " + "\n"
        r"     \  /\  /\  /\  /\  /     " + "\n"
        r"      \/  \/  \/  \/  \/      [/]",
    ]
    console.print(random.choice(ascii_arts), justify="center")
    print("══════════════════════════════════════")
    print(f"Health:      {health_icon} {health} ([bold]{health_score * 100:.1f}/100[/])")
    print(f"API Success: [bold green]{api_success * 100:.2f}%[/]")
    print(f"Daemon:      {daemon_indicator}")
    print(f"Domains:     {active_domains}/{configured_domains} configured  (organs/D-* dirs)")
    print(f"API Port:    {_port_indicator(api_listening, _API_PORT)}")
    print(f"MCP Port:    {_port_indicator(mcp_listening, _MCP_PORT)}")
    print(f"Health Port: {_port_indicator(hlt_listening, _HEALTH_PORT)}")

    # ── Connectivity State Display (RFC-022) ─────────────────────────────────────────────────────────────
    connectivity_state = "STANDALONE"
    try:
        from nucleus.Z_Microkernel.orchestrator.connectivity_state import get_connectivity_status

        conn_status = get_connectivity_status()
        connectivity_state = conn_status.get("state", "standalone")
    except (ImportError, AttributeError):
        pass

    print(f"Connectivity:   ● {connectivity_state.upper()}")

    # --- [RFC-032] Entropy Governance Metrics ---
    # Simplified calculation: high tests + low TODOs = High Order
    try:
        todo_output = subprocess.check_output(
            ["grep", "-r", "TODO", "organs/", "nucleus/"], text=True, stderr=subprocess.DEVNULL
        )
        todo_count = len([line for line in todo_output.splitlines() if "TODO" in line])
    except (OSError, subprocess.CalledProcessError, UnicodeError):
        todo_count = 0

    order_score = max(0.0, 100.0 - (todo_count * 5.0))
    entropy_color = "green" if order_score > 80 else "yellow" if order_score > 50 else "red"
    print(
        f"System Order:   [{entropy_color}]● {order_score:.1f}/100[/] (Entropy debts: {todo_count})"
    )

    # --- [RFC-033] Physical Shield (cgroups) Detection ---
    import platform

    shield_status = "SIMULATED"
    shield_color = "yellow"
    if os.name == "posix":
        cgroup_path = "/sys/fs/cgroup/sharedbrain"
        if os.path.exists(cgroup_path) and os.access(cgroup_path, os.W_OK):
            shield_status = "HARDENED (cgroups v2)"
            shield_color = "green"
        elif platform.system() == "Darwin":
            shield_status = "MAC-SANDBOX (Partial)"
            shield_color = "blue"

    print(f"Physical Shield: [{shield_color}]● {shield_status}[/]")

    print()

    fed = data.get("federation", {})
    if isinstance(fed, dict) and fed.get("online"):
        nodes = fed.get("node_count", 0)
        node_id = fed.get("node_id", "?")
        print(f"Federation:  ● ONLINE ({nodes} nodes) [dim]ID: {node_id}[/]")
    else:
        print("Federation:  ○ STANDALONE [dim](Offline/Local-only)[/]")
    print(f"Uptime:      {uptime}")
    tests_line = f"Tests:       {tests_discovered} discovered  (run status: {tests_status})"
    if tests_note:
        tests_line = f"{tests_line} {tests_note}"
    print(tests_line)
    print()

    # --- [RFC-034] Domain Heatmap ---
    console.print("[bold cyan]Organ Heatmap (Maturity & Health):[/]")
    domains = data.get("domains", [])
    if isinstance(domains, list):
        try:
            from rich.table import Table

            heatmap = Table(show_header=False, box=None, padding=(0, 2))

            # 将 Domain 拆分为 3 列的网格
            row_items = []
            for i, domain in enumerate(domains):
                name = str(domain.get("name", ""))
                pct = _coerce_int(domain.get("maturity_pct", 0))

                # 根据成熟度/健康度计算颜色
                if pct == 100:
                    color = "bold green"
                    icon = "■"
                elif pct >= 60:
                    color = "bold yellow"
                    icon = "▤"
                else:
                    color = "bold red"
                    icon = "□"

                cell = f"[{color}]{icon} {name} ({pct}%)[/]"
                row_items.append(cell)

                if len(row_items) == 3 or i == len(domains) - 1:
                    heatmap.add_row(*row_items)
                    row_items = []

            console.print(heatmap)
        except ImportError:
            plain_cells = []
            for domain in domains:
                name = str(domain.get("name", ""))
                pct = _coerce_int(domain.get("maturity_pct", 0))
                icon = "■" if pct == 100 else "▤" if pct >= 60 else "□"
                plain_cells.append(f"{icon} {name} ({pct}%)")
            for i in range(0, len(plain_cells), 3):
                print("  ".join(plain_cells[i : i + 3]))
    print()

    alerts_data = data.get("alerts", {})
    alert_count = 0
    if isinstance(alerts_data, dict):
        alert_count = _coerce_int(alerts_data.get("active", 0))
    print(f"Recent Alerts:     {alert_count} active")

    workers_data = data.get("workers", {})
    if isinstance(workers_data, dict):
        worker_avail = workers_data.get("subsystem_available", False)
        worker_count = _coerce_int(workers_data.get("count", 0))
        if worker_avail:
            print(f"Active Workers:    {worker_count}")
        else:
            print("Active Workers:    (subsystem offline)")

    last_gate = data.get("last_gate_review")
    if last_gate:
        print(f"Last Gate Review:  {last_gate}")
    else:
        print("Last Gate Review:  (none recorded)")

    # Evolution metrics line
    evo_data = data.get("evolution", {})
    if isinstance(evo_data, dict) and evo_data.get("available"):
        archetypes = evo_data.get("archetypes", 0)
        adrs = evo_data.get("adrs", 0)
        success_pct = evo_data.get("success_rate_pct", 0.0)
        if isinstance(success_pct, (float, int)):
            print(
                f"Evolution:         {archetypes} archetypes, {adrs} ADRs, {success_pct:.1f}% success rate"
            )
        else:
            print(
                f"Evolution:         {archetypes} archetypes, {adrs} ADRs, success rate unavailable"
            )
    else:
        print("Evolution:         (subsystem offline)")

    if verbose:
        probes = data.get("probes", {})
        if probes and isinstance(probes, dict):
            print()
            print("Subsystem Probes:")
            for probe_name, probe_data in probes.items():
                avail = (
                    probe_data.get("available", False) if isinstance(probe_data, dict) else False
                )
                icon = "✅" if avail else "⚠️"
                print(f"  {icon} {probe_name}")

    # ── Axiom Footer (PRD-009) ──────────────────────────────────────────────
    axiom = _daily_axiom()
    version_data = data.get("version", {})
    version_str = version_data.get("version", "?") if isinstance(version_data, dict) else "?"
    domains_a = data.get("domains_active", 0)
    domains_t = data.get("domains_configured", data.get("domains_total", "?"))
    tests_n = data.get("tests_discovered", "?")
    print()
    if _is_rich():
        try:
            from rich.text import Text

            footer = Text()
            footer.append(f"B-OS v{version_str}", style="bold cyan")
            footer.append(f" │ {domains_a}/{domains_t} domains", style="dim")
            footer.append(f" │ {tests_n} tests discovered", style="dim")
            footer.append(" │ SOUL: ", style="dim")
            footer.append(axiom, style="italic dim cyan")
            console.print(footer)
        except ImportError:
            print(
                f"B-OS v{version_str} │ {domains_a}/{domains_t} domains │ {tests_n} tests discovered"
            )
            print(f"  ⚡ {axiom}")
    else:
        print(f"B-OS v{version_str} │ {domains_a}/{domains_t} domains │ {tests_n} tests discovered")
        print(f"  ⚡ {axiom}")
    print()


# ---------------------------------------------------------------------------
# Handlers
# ---------------------------------------------------------------------------


def handle_bos_status(args: argparse.Namespace) -> None:
    """Main handler for 'bos status' global health dashboard."""
    output_json: bool = getattr(args, "json", False)
    verbose: bool = getattr(args, "verbose", False)

    if not output_json:
        print("Checking system status...", end="\r", flush=True)
    data = collect_system_status(verbose=verbose)
    if not output_json:
        # Clear the progress line before rendering the dashboard
        print(" " * 30, end="\r", flush=True)

    if output_json:
        print(json.dumps(data, indent=2, default=str))
    else:
        _render_status_text(data, verbose=verbose)


# ---------------------------------------------------------------------------
# Parser registration
# ---------------------------------------------------------------------------


def register_status_parser(subparsers: argparse._SubParsersAction) -> None:  # type: ignore[type-arg]
    """Register 'bos status' subcommand (global health dashboard)."""
    status_parser = subparsers.add_parser(
        "status",
        help="Global B-OS health dashboard (offline, no daemon required)",
        description="Show system health, domain maturity, and subsystem status.",
    )
    status_parser.add_argument(
        "--json",
        action="store_true",
        default=False,
        help="Output as machine-readable JSON",
    )
    status_parser.add_argument(
        "--verbose",
        action="store_true",
        default=False,
        help="Show detailed per-domain info and subsystem probes",
    )
    status_parser.set_defaults(func=handle_bos_status)
