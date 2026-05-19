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
# Control Plane Events ≡ Module
# 内涵 ≝ {Control, Plane, Events}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, ControlPlaneEvents)}
# 功能 ⊢ {Control_Plane, Plane_Events, Events_Init}
# =============================================================================

# ---
# domain: nucleus
# layer: interface
# status: active
# ---

"""
Control-plane event contracts for runtime correlation and orchestration.

This file defines the minimum event envelope that higher layers can adopt
without replacing existing EventBus payload shapes. It is intentionally a
contract-only module: TypedDicts, constants, and compatibility hints.
"""

from collections.abc import Mapping
from typing import NotRequired, TypeAlias, TypedDict

JSONScalar: TypeAlias = str | int | float | bool | None
JSONValue: TypeAlias = JSONScalar | list["JSONValue"] | Mapping[str, "JSONValue"]
JSONPayload: TypeAlias = Mapping[str, JSONValue]


class EventEnvelopeRequired(TypedDict):
    """Required fields for the canonical control-plane event envelope."""

    event_id: str
    topic: str
    source: str
    occurred_at: str | float
    payload: JSONPayload


class EventEnvelope(EventEnvelopeRequired, total=False):
    """Extended event envelope with correlation fields and legacy aliases."""

    trace_id: str
    causation_id: str
    work_id: str
    role_id: str
    decision_id: str
    verification_id: str
    remediation_id: str
    event_type: NotRequired[str]
    timestamp: NotRequired[float]


class ControlPlaneEventContract:
    """Namespace sentinel for control-plane event envelope constants."""

    REQUIRED_FIELDS: list[str] = [
        "event_id",
        "topic",
        "source",
        "occurred_at",
        "payload",
    ]

    CORRELATION_FIELDS: list[str] = [
        "trace_id",
        "causation_id",
        "work_id",
        "role_id",
        "decision_id",
        "verification_id",
        "remediation_id",
    ]

    COMPATIBILITY_ALIASES: dict[str, str] = {
        "event_type": "topic",
        "timestamp": "occurred_at",
    }

    LEGACY_SOURCES: dict[str, str] = {
        "organs.D_Execution.organs.engine.event_bus.BOSEvent": "event envelope source",
        "organs.D_Execution.organs.engine.result_bus.ResultBus": "result publication source",
        "organs.D_Execution.organs.communication.message_broker.MessageBroker": "message delivery source",
    }


__all__ = [
    "ControlPlaneEventContract",
    "EventEnvelope",
    "EventEnvelopeRequired",
]
