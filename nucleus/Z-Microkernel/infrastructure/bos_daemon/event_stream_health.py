from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Microkernel/infrastructure/bos_daemon/AGENTS.md
Layer: L3
---
"""

from collections.abc import Callable
from typing import Any

_EVENT_STREAM_DEGRADED_FILL_RATIO = 0.8

type LoadEventBusClass = Callable[[], type | None]


def load_event_stream_snapshot(*, load_event_bus_class: LoadEventBusClass) -> dict[str, Any]:
    """Return SSE listener/backpressure stats from the D-Execution EventBus."""
    event_bus_class = load_event_bus_class()
    if event_bus_class is None:
        return {
            "status": "unavailable",
            "health": "unavailable",
            "listeners": 0,
            "max_listeners": 0,
            "pending_events": 0,
            "max_queue_depth": 0,
            "max_queue_size": 0,
            "max_queue_fill_ratio": 0.0,
            "saturated_listeners": 0,
            "dropped_events_total": 0,
            "delivery_loss_detected": False,
        }

    bus = event_bus_class.get_instance()
    snapshot_method = getattr(bus, "snapshot", None)
    if callable(snapshot_method):
        snapshot = dict(snapshot_method())
    else:
        max_listeners = int(getattr(event_bus_class, "MAX_LISTENERS", 0))
        max_queue_size = int(getattr(event_bus_class, "MAX_QUEUE_SIZE", 0))
        listeners = int(bus.listener_count())
        snapshot = {
            "listeners": listeners,
            "max_listeners": max_listeners,
            "pending_events": 0,
            "max_queue_depth": 0,
            "max_queue_size": max_queue_size,
            "max_queue_fill_ratio": 0.0,
            "saturated_listeners": 0,
            "dropped_events_total": 0,
        }

    max_queue_fill_ratio = float(snapshot.get("max_queue_fill_ratio", 0.0))
    dropped_events_total = int(snapshot.get("dropped_events_total", 0))
    health = (
        "degraded"
        if int(snapshot.get("saturated_listeners", 0)) > 0
        or max_queue_fill_ratio >= _EVENT_STREAM_DEGRADED_FILL_RATIO
        else "healthy"
    )

    return {
        "status": "active",
        "health": health,
        "listeners": int(snapshot.get("listeners", 0)),
        "max_listeners": int(snapshot.get("max_listeners", 0)),
        "pending_events": int(snapshot.get("pending_events", 0)),
        "max_queue_depth": int(snapshot.get("max_queue_depth", 0)),
        "max_queue_size": int(snapshot.get("max_queue_size", 0)),
        "max_queue_fill_ratio": max_queue_fill_ratio,
        "saturated_listeners": int(snapshot.get("saturated_listeners", 0)),
        "dropped_events_total": dropped_events_total,
        "delivery_loss_detected": dropped_events_total > 0,
    }


def check_event_stream_component(snapshot: dict[str, Any]) -> dict[str, Any]:
    """Expose event-stream backpressure as a health component payload."""
    component = dict(snapshot)
    component["status"] = snapshot["health"] if snapshot["status"] == "active" else "unavailable"
    return component


__all__ = ["check_event_stream_component", "load_event_stream_snapshot"]
