from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Microkernel/AGENTS.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Control Plane Messaging ≡ Module
# 内涵 ≝ {Control, Plane, Messaging}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, ControlPlaneMessaging)}
# 功能 ⊢ {Control_Plane, Plane_Messaging, Messaging_Init}
# =============================================================================

# ---
# domain: nucleus
# layer: interface
# status: active
# ---

"""
Durable messaging contracts for inbox/outbox, retry, and dead-letter semantics.

These contracts sit above current RoleMessage / MessageBroker / ResultBus /
EventStore shapes and define the minimum persistent records needed to connect
them without replacing existing runtime components.
"""

from collections.abc import Mapping
from typing import Final, Literal, NotRequired, TypeAlias, TypedDict

JSONScalar: TypeAlias = str | int | float | bool | None
JSONValue: TypeAlias = JSONScalar | list["JSONValue"] | Mapping[str, "JSONValue"]
JSONPayload: TypeAlias = Mapping[str, JSONValue]

DeliveryStatusValue = Literal[
    "queued",
    "delivered",
    "acked",
    "retrying",
    "dead_letter",
]


class InboxRecord(TypedDict):
    """Durable inbox entry associated with a target role or worker."""

    message_id: str
    inbox_id: str
    target_id: str
    topic: str
    status: DeliveryStatusValue
    created_at: str | float
    payload: JSONPayload
    trace_id: NotRequired[str]
    correlation_id: NotRequired[str]


class OutboxRecord(TypedDict):
    """Durable outbox entry emitted before runtime delivery occurs."""

    message_id: str
    outbox_id: str
    source_id: str
    topic: str
    status: DeliveryStatusValue
    created_at: str | float
    payload: JSONPayload
    target_id: NotRequired[str]
    trace_id: NotRequired[str]
    correlation_id: NotRequired[str]


class RetryRecord(TypedDict):
    """Retry metadata for a delivery attempt."""

    message_id: str
    attempt_count: int
    max_attempts: int
    retry_after_s: float
    scheduled_at: str | float
    reason: str


class DeadLetterRecord(TypedDict):
    """Dead-letter entry for an undeliverable or exhausted message."""

    message_id: str
    topic: str
    source_id: str
    failed_at: str | float
    reason: str
    payload: JSONPayload
    target_id: NotRequired[str]
    trace_id: NotRequired[str]
    correlation_id: NotRequired[str]


class ControlPlaneMessagingContract:
    """Namespace sentinel for durable messaging contract constants."""

    DELIVERY_STATUSES: Final[tuple[DeliveryStatusValue, ...]] = (
        "queued",
        "delivered",
        "acked",
        "retrying",
        "dead_letter",
    )

    REQUIRED_INBOX_FIELDS: list[str] = [
        "message_id",
        "inbox_id",
        "target_id",
        "topic",
        "status",
        "created_at",
        "payload",
    ]

    REQUIRED_OUTBOX_FIELDS: list[str] = [
        "message_id",
        "outbox_id",
        "source_id",
        "topic",
        "status",
        "created_at",
        "payload",
    ]

    COMPATIBILITY_HINTS: dict[str, dict[str, str]] = {
        "organs.D_Execution.organs.communication.role_message.RoleMessage": {
            "message_id": "message_id",
            "sender_role_id": "source_id",
            "target_role_id": "target_id",
            "correlation_id": "correlation_id",
        },
        "organs.D_Execution.organs.engine.result_bus.ResultBus": {
            "worker_id": "target_id",
            "task_id": "correlation_id",
        },
        "nucleus.Z_Microkernel.organs.event_store.BusEvent": {
            "id": "message_id",
            "publisher": "source_id",
            "topic": "topic",
            "published_at": "created_at",
        },
    }


__all__ = [
    "ControlPlaneMessagingContract",
    "DeadLetterRecord",
    "DeliveryStatusValue",
    "InboxRecord",
    "OutboxRecord",
    "RetryRecord",
]
