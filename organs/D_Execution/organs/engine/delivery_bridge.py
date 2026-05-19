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
# Delivery Bridge ≡ Module
# 内涵 ≝ {Delivery, Bridge}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, DeliveryBridge)}
# 功能 ⊢ {Delivery_Bridge, Init_Delivery, Validate_Bridge}
# =============================================================================

# ---
# domain: D-Execution
# layer: organ
# status: active
# ---

"""
Bridge for task delivery lifecycle inside the execution engine.

Emits structured events to EventBus at each delivery phase:
  - delivery.task.dispatched  — task handed to a worker
  - delivery.task.completed   — worker finished successfully
  - delivery.task.failed      — worker reported an error
  - delivery.retry.triggered  — automatic retry was scheduled
  - delivery.result.delivered — final result returned to caller

All cross-organ imports are lazy to avoid circular dependencies.
"""

import logging
import time
from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any
from uuid import uuid4

_log = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Data models
# ---------------------------------------------------------------------------


class DeliveryStatus(StrEnum):
    """Lifecycle state of a single task delivery."""

    DISPATCHED = "dispatched"
    COMPLETED = "completed"
    FAILED = "failed"
    RETRYING = "retrying"
    DELIVERED = "delivered"


@dataclass
class DeliveryRecord:
    """Immutable snapshot of a delivery event."""

    task_id: str
    worker_id: str
    status: DeliveryStatus
    attempt: int = 1
    error: str | None = None
    result: dict[str, Any] | None = None
    timestamp: float = field(default_factory=time.time)
    trace_id: str = field(default_factory=lambda: str(uuid4())[:8])


# ---------------------------------------------------------------------------
# Bridge
# ---------------------------------------------------------------------------


class DeliveryBridge:
    """Track task delivery lifecycle and emit events to EventBus.

    Each method corresponds to a lifecycle transition and returns a
    :class:`DeliveryRecord` describing the state change.  Events are
    broadcast to the process-wide EventBus so that SSE consumers
    (``/bos/events``, ``/events/stream``) observe the transition in
    real time.
    """

    DEFAULT_MAX_RETRIES: int = 3

    def __init__(
        self,
        *,
        max_retries: int | None = None,
        event_publisher: object | None = None,
    ) -> None:
        self._max_retries = max_retries if max_retries is not None else self.DEFAULT_MAX_RETRIES
        self._event_publisher = event_publisher
        # task_id → current attempt count
        self._attempts: dict[str, int] = {}

    # ── Lifecycle transitions ─────────────────────────────────────────────

    async def on_task_dispatched(
        self,
        task_id: str,
        worker_id: str,
        *,
        metadata: dict[str, Any] | None = None,
    ) -> DeliveryRecord:
        """Record that *task_id* has been dispatched to *worker_id*."""
        self._attempts.setdefault(task_id, 0)
        self._attempts[task_id] += 1
        attempt = self._attempts[task_id]

        record = DeliveryRecord(
            task_id=task_id,
            worker_id=worker_id,
            status=DeliveryStatus.DISPATCHED,
            attempt=attempt,
        )

        self._emit(
            "delivery.task.dispatched",
            {
                "task_id": task_id,
                "worker_id": worker_id,
                "attempt": attempt,
                "metadata": metadata or {},
                "trace_id": record.trace_id,
            },
        )

        _log.info(
            "[DeliveryBridge] dispatched task=%s worker=%s attempt=%d",
            task_id,
            worker_id,
            attempt,
        )
        return record

    async def on_task_completed(
        self,
        task_id: str,
        worker_id: str,
        result: dict[str, Any] | None = None,
    ) -> DeliveryRecord:
        """Record successful completion of *task_id*."""
        record = DeliveryRecord(
            task_id=task_id,
            worker_id=worker_id,
            status=DeliveryStatus.COMPLETED,
            attempt=self._attempts.get(task_id, 1),
            result=result,
        )

        self._emit(
            "delivery.task.completed",
            {
                "task_id": task_id,
                "worker_id": worker_id,
                "attempt": record.attempt,
                "trace_id": record.trace_id,
            },
        )

        _log.info("[DeliveryBridge] completed task=%s worker=%s", task_id, worker_id)
        return record

    async def on_task_failed(
        self,
        task_id: str,
        worker_id: str,
        error: str,
    ) -> DeliveryRecord:
        """Record that *task_id* failed on *worker_id*."""
        record = DeliveryRecord(
            task_id=task_id,
            worker_id=worker_id,
            status=DeliveryStatus.FAILED,
            attempt=self._attempts.get(task_id, 1),
            error=error,
        )

        self._emit(
            "delivery.task.failed",
            {
                "task_id": task_id,
                "worker_id": worker_id,
                "error": error,
                "attempt": record.attempt,
                "trace_id": record.trace_id,
            },
        )

        _log.warning(
            "[DeliveryBridge] failed task=%s worker=%s error=%s",
            task_id,
            worker_id,
            error,
        )
        return record

    async def on_retry_triggered(
        self,
        task_id: str,
        worker_id: str,
        reason: str,
    ) -> DeliveryRecord | None:
        """Schedule a retry for *task_id* if under max retries.

        Returns ``None`` when the retry budget is exhausted.
        """
        current = self._attempts.get(task_id, 1)
        if current >= self._max_retries:
            _log.warning(
                "[DeliveryBridge] retry budget exhausted task=%s attempts=%d",
                task_id,
                current,
            )
            self._emit(
                "delivery.retry.exhausted",
                {
                    "task_id": task_id,
                    "worker_id": worker_id,
                    "attempts": current,
                    "max_retries": self._max_retries,
                },
            )
            return None

        record = DeliveryRecord(
            task_id=task_id,
            worker_id=worker_id,
            status=DeliveryStatus.RETRYING,
            attempt=current + 1,
        )

        self._emit(
            "delivery.retry.triggered",
            {
                "task_id": task_id,
                "worker_id": worker_id,
                "reason": reason,
                "next_attempt": current + 1,
                "trace_id": record.trace_id,
            },
        )

        _log.info(
            "[DeliveryBridge] retry task=%s attempt=%d reason=%s",
            task_id,
            current + 1,
            reason,
        )
        return record

    async def on_result_delivered(
        self,
        task_id: str,
        worker_id: str,
        result: dict[str, Any],
        *,
        caller_id: str = "",
    ) -> DeliveryRecord:
        """Record that the final result was delivered to the caller."""
        record = DeliveryRecord(
            task_id=task_id,
            worker_id=worker_id,
            status=DeliveryStatus.DELIVERED,
            attempt=self._attempts.get(task_id, 1),
            result=result,
        )

        self._emit(
            "delivery.result.delivered",
            {
                "task_id": task_id,
                "worker_id": worker_id,
                "caller_id": caller_id,
                "trace_id": record.trace_id,
            },
        )

        # Clean up attempt tracking
        self._attempts.pop(task_id, None)

        _log.info(
            "[DeliveryBridge] delivered task=%s caller=%s",
            task_id,
            caller_id or "(unknown)",
        )
        return record

    # ── Introspection ─────────────────────────────────────────────────────

    def current_attempt(self, task_id: str) -> int:
        """Return the current attempt count for *task_id* (0 if unknown)."""
        return self._attempts.get(task_id, 0)

    @property
    def max_retries(self) -> int:
        return self._max_retries

    # ── Event emission ────────────────────────────────────────────────────

    def _emit(self, event_type: str, payload: dict[str, Any]) -> None:
        """Emit event to EventBus (lazy import) and optional publisher."""
        if self._event_publisher is not None:
            self._event_publisher(event_type, payload)

        try:
            from organs.D_Execution.organs.engine.event_bus import EventBus, make_event

            bus = EventBus.get_instance()
            bus.publish(make_event(event_type, "delivery_bridge", payload))
        except (ImportError, RuntimeError):
            _log.debug("[DeliveryBridge] EventBus unavailable — event dropped: %s", event_type)


__all__ = [
    "DeliveryBridge",
    "DeliveryRecord",
    "DeliveryStatus",
]
