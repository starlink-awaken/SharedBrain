from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L3
---
"""
# =============================================================================
# Health checks — extracted from health_controller.py
# =============================================================================

import concurrent.futures
import logging
import socket
import sqlite3
from pathlib import Path
from typing import Any

from nucleus.Z_Core.L0_Genome.path_resolver import PathResolver
from nucleus.Z_Microkernel.interfaces.domain_registry import DomainRegistry
from nucleus.Z_Microkernel.utilities.sqlite_utils import managed_connection


def _api() -> object:
    """Lazy import to avoid circular import with api.py."""
    import importlib
    return importlib.import_module("nucleus.Z_Microkernel.infrastructure.bos_daemon.api")

_log = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Health-check helpers
# ---------------------------------------------------------------------------


def _check_mcp_server(port: int | None = None) -> dict[str, Any]:
    """TCP-probe the MCP server. Returns status healthy or unavailable."""
    if port is None:
        port = _api().BOS_MCP_PORT
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=1.0):
            return {"status": "healthy", "port": port}
    except (ConnectionRefusedError, OSError, TimeoutError):
        return {"status": "unavailable", "port": port}


def _check_database(db_path: Path | None = None) -> dict[str, Any]:
    """Verify SQLite DB existence and run PRAGMA integrity_check."""
    if db_path is None:
        db_path = _api()._DISCOVERY_DB
    result: dict[str, Any] = {"path": str(db_path)}
    if not db_path.exists():
        result["status"] = "error"
        result["detail"] = "file not found"
        return result
    try:
        result["size_bytes"] = db_path.stat().st_size
        with managed_connection(
            sqlite3.connect(f"file:{db_path}?mode=ro", uri=True, timeout=2.0)
        ) as con:
            rows = con.execute("PRAGMA integrity_check").fetchall()
        ok = len(rows) == 1 and rows[0][0].lower() == "ok"
        result["status"] = "healthy" if ok else "error"
        if not ok:
            result["detail"] = str(rows[:3])
    except (sqlite3.Error, KeyError, AttributeError, OSError) as exc:
        result["status"] = "error"
        result["detail"] = str(exc)
    return result


def _check_workers() -> dict[str, Any]:
    """Return active worker count from the capability registry DB."""
    info: dict[str, Any]
    REGISTRY_DB = Path(PathResolver.resolve_core_db("registry.db"))
    try:
        if not REGISTRY_DB.exists():
            info = {
                "status": "healthy",
                "active_count": 0,
                "detail": "standalone mode — no registry database",
            }
        else:
            with managed_connection(
                sqlite3.connect(f"file:{REGISTRY_DB}?mode=ro", uri=True, timeout=2.0)
            ) as con:
                try:
                    row = con.execute(
                        "SELECT COUNT(*) FROM agents "
                        "WHERE status = 'ONLINE'",
                    ).fetchone()
                except sqlite3.OperationalError as exc:
                    if "no such table" in str(exc).lower():
                        info = {
                            "status": "healthy",
                            "active_count": 0,
                            "detail": "standalone mode — no agents table",
                        }
                    else:
                        raise
                else:
                    count = int(row[0]) if row else 0
                    info = {"status": "healthy", "active_count": count}
    except (sqlite3.Error, RuntimeError, AttributeError):
        info = {"status": "healthy", "active_count": 0, "detail": "standalone mode"}

    if _api()._local_worker is not None:
        info["local_worker"] = {
            "running": _api()._local_worker._running,
            "active_tasks": len(_api()._local_worker._tasks),
        }
        info["worker_runtime_ready"] = bool(_api()._local_worker._running)
    else:
        info["worker_runtime_ready"] = True

    # Phase 3: Hatcher / Watchdog integration
    _hatcher = _api()._get_hatcher()
    if _hatcher is not None:
        with _hatcher._lock:
            active = [
                {"worker_id": wid, "state": h.state.value, "spore_id": h.spore_id, "pid": h.pid}
                for wid, h in _hatcher._handles.items()
            ]
        info["hatcher"] = {"active_workers": len(active), "workers": active}
        _watchdog = _api()._hatcher_ref.get("watchdog")
        if _watchdog is not None:
            info["hatcher"]["per_spore"] = _watchdog.instance_counts()
    else:
        info["hatcher"] = {"active_workers": 0, "note": "not initialized"}
    return info


def _check_llm_quota() -> dict[str, Any]:
    """Return CodexBar LLM quota status if available.

    Runs with a short internal timeout so a slow codexbar CLI never
    blocks the health endpoint.
    """
    try:
        CodexBarQuotaRouter = DomainRegistry.get_symbol("CodexBarQuotaRouter")
        if CodexBarQuotaRouter is None:
            return {"status": "error", "message": "CodexBarQuotaRouter not registered"}

        with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
            fut = pool.submit(CodexBarQuotaRouter().get_available_models)
            try:
                models = fut.result(timeout=5)
            except concurrent.futures.TimeoutError:
                return {
                    "status": "degraded",
                    "note": "CodexBar quota check timed out (>5s)",
                }

        return {
            "status": "healthy" if models else "degraded",
            "available_models": len(models),
            "model_list": models[:5],
            "note": "cached, refreshes hourly via cron",
        }
    except ImportError:
        return {"status": "unavailable", "note": "CodexBar router not installed"}
    except (AttributeError, OSError, RuntimeError, TypeError, ValueError) as exc:
        _log.warning("LLM quota check failed: %s", exc)
        return {"status": "error", "note": str(exc)[:100]}


def _check_daemon_runtime(uptime_seconds: int) -> dict[str, Any]:
    """Report daemon runtime health based on core serving dependencies."""
    router_inst = _api()._get_router()
    session_mgr = _api()._get_session_manager()
    status = "healthy" if router_inst is not None and session_mgr is not None else "degraded"
    return {
        "status": status,
        "uptime_seconds": uptime_seconds,
        "router": "ok" if router_inst is not None else "unavailable",
        "router_ready": router_inst is not None,
        "session_manager": "ok" if session_mgr is not None else "unavailable",
    }


def _load_event_stream_snapshot() -> dict[str, Any]:
    """Return SSE listener/backpressure stats from the D-Execution EventBus."""
    from nucleus.Z_Microkernel.infrastructure.bos_daemon.event_interface import (
        _load_event_bus_class,
    )

    from ..event_stream_health import load_event_stream_snapshot  # noqa: PLC0415

    return load_event_stream_snapshot(load_event_bus_class=_load_event_bus_class)


def _check_event_stream() -> dict[str, Any]:
    """Expose event stream backpressure as a health component."""
    from ..event_stream_health import check_event_stream_component  # noqa: PLC0415

    return check_event_stream_component(_load_event_stream_snapshot())


def _check_control_plane_posture() -> dict[str, Any]:
    """Expose daemon control-plane posture as a health/status component."""
    from ..control_plane import get_control_plane_posture  # noqa: PLC0415

    return get_control_plane_posture()


def _overall_status(components: dict[str, dict[str, Any]]) -> str:
    """Derive overall health from component statuses."""
    statuses = {v.get("status") for v in components.values()}
    if "error" in statuses:
        return "unhealthy"
    if "degraded" in statuses or "unavailable" in statuses or "unknown" in statuses:
        return "degraded"
    return "healthy"


def _health_status_code(status: str) -> float:
    """Map textual health states onto bos_health_status gauge values."""
    return {
        "healthy": 0.0,
        "degraded": 1.0,
        "unhealthy": 2.0,
    }.get(status, 2.0)
