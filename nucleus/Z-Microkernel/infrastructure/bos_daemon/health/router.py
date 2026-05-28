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
# Health endpoints & metrics — extracted from health_controller.py
# =============================================================================

import asyncio
import json
import logging
import os
import platform
import sqlite3
import sys
import time
from collections.abc import AsyncIterator
from datetime import UTC, datetime
from typing import Any

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse, PlainTextResponse, StreamingResponse

from nucleus.Z_Microkernel.interfaces.domain_registry import DomainRegistry


def _api() -> object:
    """Lazy import to avoid circular import with api.py."""
    import importlib
    return importlib.import_module("nucleus.Z_Microkernel.infrastructure.bos_daemon.api")
from ..metrics import get_metrics_collector
from .checks import (
    _check_control_plane_posture,
    _check_daemon_runtime,
    _check_database,
    _check_event_stream,
    _check_llm_quota,
    _check_mcp_server,
    _check_workers,
    _health_status_code,
    _load_event_stream_snapshot,
    _overall_status,
)

router = APIRouter()
_log = logging.getLogger(__name__)

_LAST_EVENT_STREAM_DROPPED_EVENTS_TOTAL: int = 0


# ---------------------------------------------------------------------------
# Live gauge updater
# ---------------------------------------------------------------------------


def _update_live_gauges() -> float:
    """Refresh daemon-level gauges and return uptime seconds."""
    global _LAST_EVENT_STREAM_DROPPED_EVENTS_TOTAL  # noqa: PLW0603
    collector = get_metrics_collector()
    uptime = time.monotonic() - _api()._STARTUP_TIME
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


# ---------------------------------------------------------------------------
# Health endpoints
# ---------------------------------------------------------------------------


@router.get("/health", summary="Detailed health check", tags=["Health"])
async def health_endpoint() -> dict[str, Any]:
    """Detailed health-check endpoint (P0).

    Checks daemon uptime, MCP server TCP reachability, SQLite discovery-DB
    integrity, and active worker count.
    """
    with _api()._tracer.start_as_current_span("bos.health_check") as span:
        uptime = int(time.monotonic() - _api()._STARTUP_TIME)
        span.set_attribute("service.name", "bos-daemon")
        span.set_attribute("bos.uptime_seconds", uptime)

        components: dict[str, Any] = {
            "daemon": _check_daemon_runtime(uptime),
            "mcp_server": _check_mcp_server(),
            "database": _check_database(),
            "workers": _check_workers(),
            "event_stream": _check_event_stream(),
            "control_plane": _check_control_plane_posture(),
            "llm_quota": _check_llm_quota(),
        }

        overall = _overall_status(components)
        span.set_attribute("bos.health_status", overall)
        return {
            "status": overall,
            "version": _api()._VERSION,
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
    from nucleus.Z_Microkernel.utilities.sqlite_utils import managed_connection  # noqa: PLC0415

    checks: dict[str, str] = {}
    all_ok = True

    try:
        with managed_connection(sqlite3.connect(str(_api()._DISCOVERY_DB), timeout=2)) as con:
            con.execute("SELECT 1")
        checks["storage"] = "ok"
    except (sqlite3.Error, KeyError, AttributeError, OSError) as exc:
        checks["storage"] = f"error: {exc}"
        all_ok = False

    router_inst = _api()._get_router()
    checks["router"] = "ok" if router_inst is not None else "unavailable"
    if router_inst is None:
        all_ok = False

    session_mgr = _api()._get_session_manager()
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

    # LLM Quota (fetched from health check, may take up to 5s on first call)
    try:
        from .checks import _check_llm_quota

        llm = _check_llm_quota()
        if llm:
            snapshot["llm_quota"] = llm
    except (AttributeError, ImportError, OSError, RuntimeError, TypeError, ValueError):
        pass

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
                if now - last_heartbeat >= _api()._SSE_HEARTBEAT_INTERVAL:
                    yield ":heartbeat\n\n"
                    last_heartbeat = now

            if not events:
                await asyncio.sleep(_api()._SSE_POLL_INTERVAL)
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
        _handler_cls = DomainRegistry.get_symbol("ThreatResponseHandler")
        if _handler_cls is None:
            return {"status": "error", "message": "ThreatResponseHandler not registered"}
        handler = _handler_cls.get_instance()
        sources = handler.top_threat_sources(n=top)
        return {"status": "ok", "top": top, "sources": sources}
    except (AttributeError, ImportError, OSError, RuntimeError, TypeError, ValueError) as exc:
        _log.warning("[immunity/threat-scores] unavailable: %s", exc)
        return {"status": "unavailable", "top": top, "sources": [], "error": str(exc)}
