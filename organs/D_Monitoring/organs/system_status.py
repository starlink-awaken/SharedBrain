from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Domain: D-Monitoring
Summary: Shared runtime seam for system status collection.
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""

import json
import os
import urllib.request
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]

_API_PORT = int(os.environ.get("BOS_API_PORT", "7420"))
_MCP_PORT = int(os.environ.get("BOS_MCP_PORT", "7421"))
_HEALTH_PORT = int(os.environ.get("BOS_HEALTH_PORT", "8080"))
_DAEMON_HTTP_TIMEOUT_S = float(os.environ.get("BOS_STATUS_HTTP_TIMEOUT_S", "1.0"))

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
_DOMAIN_FILE_CEILING = 30


def _coerce_int(value: object, default: int = 0) -> int:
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


def _module_source_exists(module_name: str) -> bool:
    module_path = Path(*module_name.split("."))
    candidates = [
        PROJECT_ROOT / module_path.with_suffix(".py"),
        PROJECT_ROOT / module_path / "__init__.py",
    ]
    return any(candidate.exists() for candidate in candidates)


def _discover_live_domains() -> list[tuple[str, Path]]:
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
    filled = round(pct / 100 * width)
    empty = width - filled
    return "█" * filled + "░" * empty


def _probe_metrics() -> dict[str, object]:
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
    module_name = "organs.D_Execution.organs.worker_registry"
    if not _module_source_exists(module_name):
        return {"available": False, "count": 0, "mode": "missing"}
    return {"available": True, "count": 0, "mode": "passive"}


def _probe_last_gate_review() -> dict[str, object]:
    try:
        completed_dir = PROJECT_ROOT / "docs" / "exec-plans" / "completed"
        if completed_dir.exists():
            files = sorted(
                completed_dir.glob("*.md"),
                key=lambda path: path.stat().st_mtime,
                reverse=True,
            )
            if files:
                return {"available": True, "last_file": files[0].name}
        return {"available": False, "last_file": None}
    except OSError:
        return {"available": False, "last_file": None}


def _discover_test_inventory() -> int:
    try:
        test_dir = PROJECT_ROOT / "tests"
        if test_dir.exists():
            return sum(1 for _ in test_dir.rglob("test_*.py"))
        return 0
    except OSError:
        return 0


def _probe_evolution() -> dict[str, object]:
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
        sum(1 for path in archetypes_dir.rglob("*") if path.is_file()) if archetypes_dir.exists() else 0
    )
    adr_files = sum(1 for path in adr_dir.glob("*.md")) if adr_dir.exists() else 0
    return {
        "available": True,
        "archetypes": archetype_files,
        "adrs": adr_files,
        "success_rate_pct": None,
        "knowledge_entries": 0,
        "mode": "passive",
    }


def _probe_daemon_health() -> dict[str, object]:
    port = int(os.environ.get("BOS_API_PORT", "7420"))
    url = os.environ.get("BOS_DAEMON_URL", f"http://127.0.0.1:{port}") + "/health"
    try:
        with urllib.request.urlopen(url, timeout=_DAEMON_HTTP_TIMEOUT_S) as response:
            data: dict[str, object] = json.loads(response.read().decode())
        return {"online": True, "data": data}
    except (json.JSONDecodeError, ValueError, OSError):
        return {"online": False, "data": {}}


def _probe_ports() -> dict[int, bool]:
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
    return len(_discover_live_domains())


def _probe_federation() -> dict[str, object]:
    base_url = os.environ.get("BOS_DAEMON_URL", f"http://127.0.0.1:{_API_PORT}")
    payload = json.dumps({"uri": "bos://gateway/p2p/status", "params": {}}).encode("utf-8")
    request = urllib.request.Request(
        f"{base_url}/bos/rpc",
        data=payload,
        headers={"Accept": "application/json", "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=_DAEMON_HTTP_TIMEOUT_S) as response:
            result = json.loads(response.read().decode())
        if result.get("status") == "success":
            return {
                "online": True,
                "node_count": result.get("node_count", 0),
                "node_id": result.get("node_id", "?"),
            }
        return {"online": False, "node_count": 0}
    except (json.JSONDecodeError, ValueError, OSError):
        return {"online": False, "node_count": 0}


def collect_system_status(verbose: bool = False) -> dict[str, object]:
    metrics = _probe_metrics()
    alerts = _probe_alerts()
    workers = _probe_workers()
    gate = _probe_last_gate_review()
    daemon_probe = _probe_daemon_health()
    daemon_online = bool(daemon_probe.get("online", False))
    raw_daemon_data = daemon_probe.get("data", {})
    daemon_data = raw_daemon_data if isinstance(raw_daemon_data, dict) else {}
    federation = _probe_federation() if daemon_online else {"online": False, "node_count": 0}

    evolution = _probe_evolution()
    discovered_tests = _discover_test_inventory()

    port_status = _probe_ports()

    live_domain_maturity = _compute_domain_maturity()
    configured_domains = _count_configured_domains()
    active_domains = sum(
        1 for domain in live_domain_maturity.values() if _coerce_int(domain["maturity_pct"]) > 0
    )
    avg_maturity = round(
        sum(_coerce_int(domain["maturity_pct"]) for domain in live_domain_maturity.values())
        / max(len(live_domain_maturity), 1)
    )
    daemon_status = str(daemon_data.get("status", "")).upper()
    if daemon_online:
        overall_health = (
            daemon_status if daemon_status in {"HEALTHY", "DEGRADED", "UNHEALTHY"} else "HEALTHY"
        )
    else:
        overall_health = "DEGRADED"

    domains_detail: list[dict[str, object]] = [
        {
            "name": name,
            "maturity_pct": _coerce_int(domain["maturity_pct"]),
            "phase": domain["phase"],
            "note": domain["note"],
            "bar": _progress_bar(_coerce_int(domain["maturity_pct"])),
        }
        for name, domain in live_domain_maturity.items()
    ]

    if daemon_online:
        tests_status = str(daemon_data.get("tests_status", "unverified"))
        uptime: object = daemon_data.get("uptime_seconds", "online")
    else:
        tests_status = "unverified"
        uptime = "offline"

    version = "?"
    try:
        version_path = PROJECT_ROOT / "version.json"
        version = json.loads(version_path.read_text()).get("version", "?")
    except (json.JSONDecodeError, ValueError, OSError):
        pass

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
        "version": {"version": version},
        "domains_configured": configured_domains,
        "domains_active": active_domains,
        "domains_total": configured_domains,
        "uptime": uptime,
        "tests_status": tests_status,
        "tests_discovered": discovered_tests,
        "tests_note": "" if daemon_online else "[daemon offline — run count unavailable]",
        "avg_maturity_pct": avg_maturity,
        "domains": domains_detail,
        "ports": {
            "api": {"port": _API_PORT, "listening": port_status.get(_API_PORT, False)},
            "mcp": {"port": _MCP_PORT, "listening": port_status.get(_MCP_PORT, False)},
            "health": {"port": _HEALTH_PORT, "listening": port_status.get(_HEALTH_PORT, False)},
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
            "gate": gate,
            "evolution": evolution,
            "daemon": daemon_probe,
        }

    return status
