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
"""
from __future__ import annotations

import time
from typing import TYPE_CHECKING, Any
from uuid import uuid4

if TYPE_CHECKING:
    from organs.D_Execution.organs.engine.event_bus import EventBus

from organs.D_Execution.organs.engine.event_bus import BOSEvent

VALID_STEP_EVENT_TYPES = frozenset(
    {"step_started", "step_completed", "step_failed", "task_output"}
)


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
