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
# 0. 形式化摘要 ≝
# =============================================================================
# Health Controller ≡ Module
# 内涵 ≝ {Health, Controller}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, HealthController)}
# 功能 ⊢ {Health_Controller, Init_Health, Validate_Controller}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: infrastructure
# status: active
# ---

"""Health check endpoints, heartbeat pulse, metrics, and SSE observability.

Extracted from ``api.py`` to isolate health / observability concerns.
"""

import asyncio
import json
import logging
import os
import platform
import socket
import sqlite3
import sys
import time
from collections.abc import AsyncIterator
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import psutil
from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse, PlainTextResponse, StreamingResponse

from nucleus.Z_Core.L0_Genome.path_resolver import PathResolver
from nucleus.Z_Microkernel.utilities.sqlite_utils import managed_connection

from . import api as _api  # module ref — bound once to avoid reimport drift
from .event_stream_health import check_event_stream_component, load_event_stream_snapshot
from .metrics import get_metrics_collector

router = APIRouter()
_log = logging.getLogger(__name__)

_SSE_HEARTBEAT_INTERVAL: float = 15.0
_SSE_POLL_INTERVAL: float = 0.1
_LAST_EVENT_STREAM_DROPPED_EVENTS_TOTAL: int = 0

_HEARTBEAT_DISCOVERY_ERRORS = (sqlite3.Error, OSError, RuntimeError, ValueError)
_HEARTBEAT_ROUTER_STATUS_ERRORS = (AttributeError, OSError, RuntimeError, TypeError, ValueError)
_HEARTBEAT_PULSE_SCHEDULING_ERRORS = (OSError, RuntimeError, TypeError)


# ---------------------------------------------------------------------------
# Heartbeat (pulse)
# ---------------------------------------------------------------------------


async def heartbeat_loop() -> None:
    """Periodically register this node with the local Discovery DB and trigger system pulses."""
    ego_pulse_counter = 0
    memory_sync_counter = 0
    spore_distill_counter = 0
    is_standalone = False
    while True:
        try:
            cpu = psutil.cpu_percent()
            mem = psutil.virtual_memory().percent
            load = (cpu + mem) / 200.0

            caps: dict[str, Any] = {"arch": "mac", "llm_capable": True, "standalone": is_standalone}

            discovery = _api._get_discovery()
            if discovery is not None:
                try:
                    discovery.register(
                        "bos://test/remote",
                        f"http://localhost:{_api.BOS_API_PORT}",
                        caps,
                        load,
                    )
                except _HEARTBEAT_DISCOVERY_ERRORS as exc:
                    _api._log.warning(
                        "⚠️ [Heartbeat] Discovery registration failed (%s): %s",
                        type(exc).__name__,
                        exc,
                    )

            router_inst = _api._get_router()
            if router_inst is not None:
                try:
                    p2p_status = await router_inst.call("bos://gateway/p2p/status")
                    is_standalone = p2p_status.get("node_count", 0) == 0
                except _HEARTBEAT_ROUTER_STATUS_ERRORS as exc:
                    is_standalone = True
                    _api._log.warning(
                        "⚠️ [Heartbeat] Router status probe failed (%s): %s",
                        type(exc).__name__,
                        exc,
                    )

                if is_standalone:
                    _api._log.debug("📡 [Heartbeat] Running in STANDALONE mode (No peers detected)")

                ego_pulse_counter += 1
                if ego_pulse_counter >= 20:
                    ego_pulse_counter = 0
                    try:
                        asyncio.create_task(
                            router_inst.call("bos://genesis/ego/spark", {"force": False})
                        )
                    except _HEARTBEAT_PULSE_SCHEDULING_ERRORS as exc:
                        _api._log.warning(
                            "⚠️ EgoEngine pulse scheduling failed (%s): %s",
                            type(exc).__name__,
                            exc,
                        )

                memory_sync_counter += 1
                if memory_sync_counter >= 40:
                    memory_sync_counter = 0
                    try:
                        _api._log.info(
                            "📡 [Heartbeat] Triggering background Federated Memory Sync..."
                        )
                        asyncio.create_task(router_inst.call("bos://memory/fact/sync_trigger"))
                    except _HEARTBEAT_PULSE_SCHEDULING_ERRORS as exc:
                        _api._log.warning(
                            "⚠️ Memory Sync pulse scheduling failed (%s): %s",
                            type(exc).__name__,
                            exc,
                        )

                spore_distill_counter += 1
                if spore_distill_counter >= 60:
                    spore_distill_counter = 0
                    try:
                        _api._log.info("🧬 [Heartbeat] Triggering Autonomous Spore Distillation...")
                        asyncio.create_task(
                            router_inst.call(
                                "bos://genesis/spore/distill", {"eu_threshold": 1000.0}
                            )
                        )
                    except _HEARTBEAT_PULSE_SCHEDULING_ERRORS as exc:
                        _api._log.warning(
                            "⚠️ Spore Distillation scheduling failed (%s): %s",
                            type(exc).__name__,
                            exc,
                        )

        except (OSError, ValueError) as exc:
            _api._log.warning("⚠️ [Daemon Heartbeat] %s", exc)
        await asyncio.sleep(15)


# ---------------------------------------------------------------------------
# Health-check helpers
# ---------------------------------------------------------------------------


def _check_mcp_server(port: int | None = None) -> dict[str, Any]:
    """TCP-probe the MCP server. Returns status healthy or unavailable."""
    if port is None:
        port = _api.BOS_MCP_PORT
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=1.0):
            return {"status": "healthy", "port": port}
    except (ConnectionRefusedError, OSError, TimeoutError):
        return {"status": "unavailable", "port": port}


def _check_database(db_path: Path | None = None) -> dict[str, Any]:
    """Verify SQLite DB existence and run PRAGMA integrity_check."""
    if db_path is None:
        db_path = _api._DISCOVERY_DB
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

    if _api._local_worker is not None:
        info["local_worker"] = {
            "running": _api._local_worker._running,
            "active_tasks": len(_api._local_worker._tasks),
        }
        info["worker_runtime_ready"] = bool(_api._local_worker._running)
    else:
        info["worker_runtime_ready"] = True

    # Phase 3: Hatcher / Watchdog integration
    _hatcher = _api._get_hatcher()
    if _hatcher is not None:
        with _hatcher._lock:
            active = [
                {"worker_id": wid, "state": h.state.value, "spore_id": h.spore_id, "pid": h.pid}
                for wid, h in _hatcher._handles.items()
            ]
        info["hatcher"] = {"active_workers": len(active), "workers": active}
        _watchdog = _api._hatcher_ref.get("watchdog")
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
        from organs.D_Execution.organs.llm.quota_router import (
            CodexBarQuotaRouter,
        )

        import concurrent.futures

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
    except Exception as exc:
        _log.warning("LLM quota check failed: %s", exc)
        return {"status": "error", "note": str(exc)[:100]}


def _check_daemon_runtime(uptime_seconds: int) -> dict[str, Any]:
    """Report daemon runtime health based on core serving dependencies."""
    router_inst = _api._get_router()
    session_mgr = _api._get_session_manager()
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

    return load_event_stream_snapshot(load_event_bus_class=_load_event_bus_class)


def _check_event_stream() -> dict[str, Any]:
    """Expose event stream backpressure as a health component."""
    return check_event_stream_component(_load_event_stream_snapshot())


def _check_control_plane_posture() -> dict[str, Any]:
    """Expose daemon control-plane posture as a health/status component."""
    from .control_plane import get_control_plane_posture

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


# ---------------------------------------------------------------------------
# Health endpoints
# ---------------------------------------------------------------------------


@router.get("/health", summary="Detailed health check", tags=["Health"])
async def health_endpoint() -> dict[str, Any]:
    """Detailed health-check endpoint (P0).

    Checks daemon uptime, MCP server TCP reachability, SQLite discovery-DB
    integrity, and active worker count.
    """
    with _api._tracer.start_as_current_span("bos.health_check") as span:
        uptime = int(time.monotonic() - _api._STARTUP_TIME)
        span.set_attribute("service.name", "bos-daemon")
        span.set_attribute("bos.uptime_seconds", uptime)

        components: dict[str, Any] = {
            "daemon": _api._check_daemon_runtime(uptime),
            "mcp_server": _api._check_mcp_server(),
            "database": _api._check_database(),
            "workers": _api._check_workers(),
            "event_stream": _check_event_stream(),
            "control_plane": _check_control_plane_posture(),
            "llm_quota": _check_llm_quota(),
        }

        overall = _api._overall_status(components)
        span.set_attribute("bos.health_status", overall)
        return {
            "status": overall,
            "version": _api._VERSION,
            "timestamp": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "components": components,
            "metadata": {
                "python_version": sys.version.split()[0],
                "host": platform.node(),
            },
        }


@router.get("/health/simple", summary="Simple liveness probe", tags=["Health"])
async def health_simple() -> dict[str, str]:
    """Lightweight liveness probe — suitable for Docker HEALTHCHECK (< 50 ms)."""
    return {"status": "ok"}


@router.get("/ready", summary="Kubernetes readiness probe", tags=["Health"])
async def readiness_endpoint() -> Any:
    """K8s readinessProbe — verifies core dependencies are ready to serve traffic."""
    checks: dict[str, str] = {}
    all_ok = True

    try:
        with managed_connection(sqlite3.connect(str(_api._DISCOVERY_DB), timeout=2)) as con:
            con.execute("SELECT 1")
        checks["storage"] = "ok"
    except (sqlite3.Error, KeyError, AttributeError, OSError) as exc:
        checks["storage"] = f"error: {exc}"
        all_ok = False

    router_inst = _api._get_router()
    checks["router"] = "ok" if router_inst is not None else "unavailable"
    if router_inst is None:
        all_ok = False

    session_mgr = _api._get_session_manager()
    checks["session_manager"] = "ok" if session_mgr is not None else "unavailable"

    if not all_ok:
        return JSONResponse(
            {"status": "not_ready", "checks": checks},
            status_code=503,
        )

    return {"status": "ready", "checks": checks}


@router.get("/status", summary="Legacy status snapshot", tags=["Health"])
async def status_endpoint() -> dict[str, Any]:
    """Legacy status endpoint kept for older CLI/dashboard callers."""
    health = await health_endpoint()
    return {
        "microkernel": {
            "status": health.get("status", "unknown"),
            "version": health.get("version", "unknown"),
        },
        "components": health.get("components", {}),
        "uptime_seconds": health.get("components", {}).get("daemon", {}).get("uptime_seconds", 0),
        "metadata": health.get("metadata", {}),
    }


# ---------------------------------------------------------------------------
# Metrics
# ---------------------------------------------------------------------------


def _update_live_gauges() -> float:
    """Refresh daemon-level gauges and return uptime seconds."""
    global _LAST_EVENT_STREAM_DROPPED_EVENTS_TOTAL  # noqa: PLW0603
    collector = get_metrics_collector()
    uptime = time.monotonic() - _api._STARTUP_TIME
    collector.set("bos_daemon_uptime_seconds", uptime)
    workers_info = _check_workers()
    collector.set("bos_workers_active", float(workers_info.get("active_count", 0)))
    event_stream = _load_event_stream_snapshot()
    collector.set("bos_event_stream_listeners", float(event_stream["listeners"]))
    collector.set("bos_event_stream_pending_events", float(event_stream["pending_events"]))
    collector.set("bos_event_stream_max_queue_depth", float(event_stream["max_queue_depth"]))
    collector.set("bos_event_stream_max_queue_fill_ratio", event_stream["max_queue_fill_ratio"])
    collector.set("bos_event_stream_saturated_listeners", float(event_stream["saturated_listeners"]))
    dropped_events_total = int(event_stream["dropped_events_total"])
    dropped_delta = max(0, dropped_events_total - _LAST_EVENT_STREAM_DROPPED_EVENTS_TOTAL)
    if dropped_delta:
        collector.inc("bos_event_stream_dropped_events_total", value=float(dropped_delta))
    _LAST_EVENT_STREAM_DROPPED_EVENTS_TOTAL = dropped_events_total
    control_plane_posture = _check_control_plane_posture()
    control_plane_observability = control_plane_posture.get("observability", {})
    control_plane_queue = control_plane_observability.get("queue", {})
    control_plane_retries = control_plane_observability.get("retries", {})
    control_plane_failures = control_plane_observability.get("failures", {})
    control_plane_gate = control_plane_observability.get("gate", {})
    collector.set(
        "bos_control_plane_queue_depth",
        float(control_plane_queue.get("pending_proposals", 0)),
    )
    collector.set(
        "bos_control_plane_queue_latency_seconds",
        float(control_plane_queue.get("oldest_pending_age_seconds", 0.0)),
    )
    collector.set(
        "bos_control_plane_retries_total",
        float(control_plane_retries.get("total", 0)),
    )
    collector.set(
        "bos_control_plane_dead_letters_total",
        float(control_plane_failures.get("total_dead_letters", 0)),
    )
    collector.set(
        "bos_control_plane_block_rate",
        float(control_plane_gate.get("block_rate", 0.0)),
    )
    failure_classes = control_plane_failures.get("classes", {})
    if isinstance(failure_classes, dict):
        collector.sync_labeled_gauge(
            "bos_control_plane_failure_class_total",
            "failure_class",
            {
                str(failure_class): float(count)
                for failure_class, count in failure_classes.items()
            },
        )
    else:
        collector.sync_labeled_gauge(
            "bos_control_plane_failure_class_total",
            "failure_class",
            {},
        )
    event_stream_status = event_stream["health"] if event_stream["status"] == "active" else "unavailable"
    overall = _overall_status(
        {
            "daemon": _check_daemon_runtime(int(uptime)),
            "mcp_server": _check_mcp_server(),
            "database": _check_database(),
            "workers": workers_info,
            "event_stream": {"status": event_stream_status},
            "control_plane": {"status": str(control_plane_posture.get("status", "unknown"))},
        }
    )
    collector.set("bos_health_status", _health_status_code(overall))
    try:
        collector.set("bos_eu_balance", float(os.environ.get("BOS_EU_BALANCE", "0")))
    except ValueError:
        pass
    return uptime


@router.get(
    "/metrics",
    summary="Prometheus metrics",
    tags=["Observability"],
    response_class=PlainTextResponse,
)
async def metrics_endpoint() -> PlainTextResponse:
    """Prometheus metrics endpoint (M3/WS-H — full implementation)."""
    _update_live_gauges()
    collector = get_metrics_collector()
    text = collector.render_prometheus()
    return PlainTextResponse(
        text,
        media_type="text/plain; version=0.0.4; charset=utf-8",
    )


@router.get(
    "/bos/metrics_snapshot",
    summary="Prometheus metrics as JSON (observability enhancement)",
    description="Returns all registered Prometheus metrics in JSON format for dashboards.",
    response_model=dict,
)
async def metrics_snapshot() -> dict[str, Any]:
    """Return the current metrics state as a JSON dict."""
    uptime = _update_live_gauges()
    collector = get_metrics_collector()

    snapshot: dict[str, Any] = {
        "uptime_seconds": uptime,
        "timestamp": time.time(),
    }

    snapshot["eu"] = {
        "balance": collector.get_value("bos_eu_balance"),
        "spent_total": collector.get_counter_sum("bos_eu_spent_total"),
        "budget_remaining": collector.get_value("bos_eu_budget_remaining"),
    }

    snapshot["http"] = {
        "requests_total": collector.get_counter_sum("bos_http_requests_total"),
        "p99_latency_s": collector.get_value("bos_rpc_latency_p99_seconds"),
    }

    snapshot["workers"] = {
        "active": collector.get_value("bos_workers_active"),
        "total": collector.get_counter_sum("bos_workers_total"),
    }

    snapshot["event_stream"] = {
        "listeners": collector.get_value("bos_event_stream_listeners"),
        "pending_events": collector.get_value("bos_event_stream_pending_events"),
        "max_queue_depth": collector.get_value("bos_event_stream_max_queue_depth"),
        "max_queue_fill_ratio": collector.get_value("bos_event_stream_max_queue_fill_ratio"),
        "saturated_listeners": collector.get_value("bos_event_stream_saturated_listeners"),
        "dropped_events_total": collector.get_counter_sum("bos_event_stream_dropped_events_total"),
    }

    snapshot["health"] = {
        "status": "healthy" if collector.get_value("bos_health_status") < 1 else "degraded",
    }

    snapshot["agent_task_failures"] = collector.get_counter_sum("bos_agent_task_failure_total")

    snapshot["alerts"] = {
        "active_count": collector.get_value("bos_alert_count"),
        "escalation_total": collector.get_counter_sum("bos_alert_escalation_total"),
    }

    control_plane_posture = _check_control_plane_posture()
    control_plane_observability = control_plane_posture.get("observability", {})
    snapshot["control_plane"] = {
        "gate_mode": control_plane_posture.get("gate_mode", "unknown"),
        "queue": {
            "pending_proposals": collector.get_value("bos_control_plane_queue_depth"),
            "oldest_pending_age_seconds": collector.get_value("bos_control_plane_queue_latency_seconds"),
        },
        "retries": {
            "total": collector.get_value("bos_control_plane_retries_total"),
        },
        "failures": {
            "total_dead_letters": collector.get_value("bos_control_plane_dead_letters_total"),
            "classes": control_plane_observability.get("failures", {}).get("classes", {}),
        },
        "gate": {
            "decisions_total": collector.get_counter_sum("bos_control_plane_gate_decisions_total"),
            "blocked_total": collector.get_counter_sum("bos_control_plane_governance_blocks_total"),
            "block_rate": collector.get_value("bos_control_plane_block_rate"),
            "approval_required_total": collector.get_value(
                "bos_control_plane_governance_blocks_total",
                labels={"block_type": "approval_required"},
            ),
            "denied_total": collector.get_value(
                "bos_control_plane_governance_blocks_total",
                labels={"block_type": "denied"},
            ),
            "missing_envelope_total": collector.get_value(
                "bos_control_plane_governance_blocks_total",
                labels={"block_type": "missing_envelope"},
            ),
            "invalid_control_plane_total": collector.get_value(
                "bos_control_plane_governance_blocks_total",
                labels={"block_type": "invalid_control_plane"},
            ),
        },
        "approval": {
            "submissions_total": collector.get_counter_sum("bos_control_plane_approval_submissions_total"),
            "latest_decision_latency_seconds": collector.get_value(
                "bos_control_plane_approval_latency_seconds"
            ),
            "approved_total": collector.get_value(
                "bos_control_plane_approval_submissions_total",
                labels={"outcome": "approved"},
            ),
            "denied_total": collector.get_value(
                "bos_control_plane_approval_submissions_total",
                labels={"outcome": "denied"},
            ),
        },
        "continuity": {
            "signals_total": collector.get_counter_sum("bos_control_plane_continuity_signals_total"),
            "proposal_staged_total": collector.get_value(
                "bos_control_plane_continuity_signals_total",
                labels={"signal": "proposal_staged"},
            ),
            "dispatch_succeeded_total": collector.get_value(
                "bos_control_plane_continuity_signals_total",
                labels={"signal": "dispatch_succeeded"},
            ),
            "dispatch_failed_total": collector.get_value(
                "bos_control_plane_continuity_signals_total",
                labels={"signal": "dispatch_failed"},
            ),
            "denied_total": collector.get_value(
                "bos_control_plane_continuity_signals_total",
                labels={"signal": "denied"},
            ),
        },
        "dispatch": {
            "total": collector.get_counter_sum("bos_control_plane_dispatch_total"),
            "direct_success_total": collector.get_value(
                "bos_control_plane_dispatch_total",
                labels={"outcome": "success", "path": "router"},
            ),
            "fallback_success_total": collector.get_value(
                "bos_control_plane_dispatch_total",
                labels={"outcome": "success", "path": "execution_coordinator_fallback"},
            ),
            "gated_total": collector.get_value(
                "bos_control_plane_dispatch_total",
                labels={"outcome": "gated", "path": "control_plane_gate"},
            ),
            "error_total": collector.get_value(
                "bos_control_plane_dispatch_total",
                labels={"outcome": "error", "path": "dispatch_exception"},
            ),
        },
    }

    snapshot["memory_rss_bytes"] = collector.get_value("process_resident_memory_bytes")

    snapshot["metrics"] = {
        key: value for key, value in snapshot.items() if key != "metrics"
    }  # backward-compatible key
    return snapshot


# ---------------------------------------------------------------------------
# SSE Events (real-time observability)
# ---------------------------------------------------------------------------


async def _sse_event_generator(
    request: Request,
    *,
    filter_task_id: str | None = None,
    heartbeat: bool = False,
) -> AsyncIterator[str]:
    """Shared SSE generator for legacy and enhanced event streams."""
    from nucleus.Z_Microkernel.infrastructure.bos_daemon.event_interface import (
        _load_event_bus_class,
    )

    EventBus = _load_event_bus_class()  # noqa: N806
    if EventBus is None:
        yield 'data: {"event_type": "error", "payload": {"msg": "EventBus unavailable"}}\n\n'
        return

    bus = EventBus.get_instance()
    listener_id = bus.add_listener()
    try:
        yield (
            f"data: {json.dumps({'event_type': 'connected', 'listener_id': listener_id, 'timestamp': time.time()})}\n\n"
        )

        last_heartbeat = time.monotonic()
        while True:
            if await request.is_disconnected():
                break
            events = bus.get_events(listener_id)
            for ev in events:
                if filter_task_id and ev.payload.get("task_id") != filter_task_id:
                    continue
                frame = {
                    "event_type": ev.event_type,
                    "source": ev.source,
                    "payload": ev.payload,
                    "timestamp": ev.timestamp,
                    "event_id": ev.event_id,
                }
                yield f"data: {json.dumps(frame)}\n\n"

            if heartbeat:
                now = time.monotonic()
                # Read from api module so tests can patch api._SSE_HEARTBEAT_INTERVAL
                if now - last_heartbeat >= _api._SSE_HEARTBEAT_INTERVAL:
                    yield ":heartbeat\n\n"
                    last_heartbeat = now

            if not events:
                await asyncio.sleep(_api._SSE_POLL_INTERVAL)
    except asyncio.CancelledError:
        pass
    finally:
        bus.remove_listener(listener_id)


_SSE_HEADERS = {"Cache-Control": "no-cache", "X-Accel-Buffering": "no"}


@router.get("/bos/events", summary="Real-time SSE event stream (legacy)", tags=["Observability"])
async def sse_events_endpoint(request: Request) -> StreamingResponse:
    """Server-Sent Events stream for real-time agent observability (legacy path).

    Prefer ``/events/stream`` for new integrations (adds heartbeat + filter support).
    """
    return StreamingResponse(
        _sse_event_generator(request),
        media_type="text/event-stream",
        headers=_SSE_HEADERS,
    )


@router.get(
    "/events/stream", summary="Real-time SSE event stream with heartbeat", tags=["Observability"]
)
async def sse_events_stream_endpoint(
    request: Request,
    filter: str | None = None,  # noqa: A002
) -> StreamingResponse:
    """Enhanced SSE stream with heartbeat keep-alive and task_id filtering.

    Query params:
        filter: Optional task_id. When set, only events whose
                ``payload.task_id`` matches are forwarded to the client.
    """
    return StreamingResponse(
        _sse_event_generator(request, filter_task_id=filter, heartbeat=True),
        media_type="text/event-stream",
        headers=_SSE_HEADERS,
    )


@router.get(
    "/bos/events/status", summary="EventBus health and listener count", tags=["Observability"]
)
async def sse_status_endpoint() -> dict[str, Any]:
    """Return EventBus health: active listener count and availability status."""
    snapshot = _load_event_stream_snapshot()
    if snapshot["status"] == "unavailable":
        return {"listeners": 0, "status": "unavailable"}
    return snapshot


@router.get(
    "/immunity/threat-scores",
    summary="Top threat sources ranked by severity",
    tags=["Immunity"],
)
async def immunity_threat_scores(top: int = 5) -> dict[str, Any]:
    """Return top-N threat sources from ThreatResponseHandler, ranked by highest_level then count.

    Query params:
        top: Number of sources to return (default 5, max 50).
    """
    top = min(max(top, 1), 50)
    try:
        import importlib

        _tr_module = importlib.import_module("organs.D_Immunity.organs.threat_response")
        _handler_cls = _tr_module.ThreatResponseHandler
        handler = _handler_cls.get_instance()
        sources = handler.top_threat_sources(n=top)
        return {"status": "ok", "top": top, "sources": sources}
    except (AttributeError, ImportError, OSError, RuntimeError, TypeError, ValueError) as exc:
        _log.warning("[immunity/threat-scores] unavailable: %s", exc)
        return {"status": "unavailable", "top": top, "sources": [], "error": str(exc)}
