from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Worker Events ≡ Worker
# 内涵 ≝ {Worker, Events}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, WorkerEvents)}
# 功能 ⊢ {Worker_Events, Init_Worker, Validate_Events}
# =============================================================================

# ---
# domain: D-Execution
# layer: organ
# status: active
# ---
"""Structured worker-step event helpers for B-OS real-time observability.

Provides :func:`emit_step_event` — a thin convenience wrapper around
:meth:`EventBus.publish` that enforces a consistent event schema for
worker step lifecycle events (``step_started``, ``step_completed``,
``step_failed``, ``task_output``).

Also provides :func:`stream_worker_event` for higher-level worker
lifecycle event streaming (spawn, start, complete, fail, cancel).
"""


import enum
import time
from typing import TYPE_CHECKING, Any
from uuid import uuid4

if TYPE_CHECKING:
    from organs.D_Execution.organs.engine.event_bus import EventBus

from nucleus.Z_Microkernel.syscall.trace_context import get_current_trace
from organs.D_Execution.organs.engine.event_bus import BOSEvent

VALID_STEP_EVENT_TYPES = frozenset({"step_started", "step_completed", "step_failed", "task_output"})

WORKER_LIFECYCLE_TOPIC = "worker.lifecycle"


class WorkerEventType(enum.Enum):
    """High-level worker lifecycle event types."""

    worker_spawned = "worker_spawned"
    worker_started = "worker_started"
    worker_completed = "worker_completed"
    worker_failed = "worker_failed"
    worker_cancelled = "worker_cancelled"


def emit_step_event(
    event_bus: EventBus,
    task_id: str,
    step: str,
    status: str,
    detail: dict[str, Any] | None = None,
) -> BOSEvent:
    """Publish a structured worker-step event to the EventBus.

    Args:
        event_bus: The :class:`EventBus` singleton to publish through.
        task_id:   Identifier of the owning task.
        step:      Human-readable step name (e.g. ``"fetch_context"``).
        status:    One of ``step_started``, ``step_completed``,
                   ``step_failed``, or ``task_output``.
        detail:    Optional extra payload merged into the event.

    Returns:
        The :class:`BOSEvent` that was published.

    Raises:
        ValueError: If *status* is not one of the recognised event types.
    """
    if status not in VALID_STEP_EVENT_TYPES:
        raise ValueError(
            f"Invalid step event status {status!r}; "
            f"expected one of {sorted(VALID_STEP_EVENT_TYPES)}"
        )

    payload: dict[str, Any] = {"task_id": task_id, "step": step}
    if detail:
        payload.update(detail)

    event = BOSEvent(
        event_type=status,
        source="worker",
        payload=payload,
        timestamp=time.time(),
        event_id=str(uuid4())[:8],
    )
    event_bus.publish(event)
    return event


def stream_worker_event(
    event_bus: EventBus,
    event_type: WorkerEventType,
    worker_id: str,
    payload: dict[str, Any] | None = None,
) -> BOSEvent:
    """Publish a structured worker lifecycle event to the EventBus.

    Args:
        event_bus: The :class:`EventBus` singleton to publish through.
        event_type: A :class:`WorkerEventType` enum member.
        worker_id: Identifier of the worker.
        payload: Optional extra payload merged into the event.

    Returns:
        The :class:`BOSEvent` that was published.

    Raises:
        TypeError: If *event_type* is not a :class:`WorkerEventType`.
    """
    if not isinstance(event_type, WorkerEventType):
        raise TypeError(f"event_type must be a WorkerEventType, got {type(event_type).__name__}")

    event_payload: dict[str, Any] = {
        "topic": WORKER_LIFECYCLE_TOPIC,
        "worker_id": worker_id,
        "event": event_type.value,
    }
    # Auto-attach trace_id from thread-local trace context if active.
    _trace = get_current_trace()
    if _trace is not None:
        event_payload["trace_id"] = _trace.trace_id
    if payload:
        event_payload.update(payload)

    event = BOSEvent(
        event_type=event_type.value,
        source="hatcher",
        payload=event_payload,
        timestamp=time.time(),
        event_id=str(uuid4())[:8],
    )
    event_bus.publish(event)
    return event
