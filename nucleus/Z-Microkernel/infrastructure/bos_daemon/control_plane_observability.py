from __future__ import annotations

"""
# ---
# Type: Module
# Status: ACTIVE
# Version: 1.0.0
# Authority: nucleus/Z-Microkernel/infrastructure/bos_daemon/AGENTS.md
# Layer: L3
# ---
"""

from datetime import UTC, datetime
from typing import Any, Protocol


class _BridgeProtocol(Protocol):
    def list_outbox(self, statuses: set[str] | None = None) -> list[dict[str, Any]]: ...

    def list_retries(self) -> list[dict[str, Any]]: ...

    def list_dead_letters(self) -> list[dict[str, Any]]: ...


class _CollectorProtocol(Protocol):
    def get_counter_sum(self, name: str) -> float: ...

    def get_value(self, name: str, *, labels: dict[str, str]) -> float: ...


def _parse_iso_age_seconds(created_at: Any, *, now: datetime) -> float:
    if not isinstance(created_at, str) or not created_at:
        return 0.0
    try:
        created = datetime.fromisoformat(created_at)
    except ValueError:
        return 0.0
    if created.tzinfo is None:
        created = created.replace(tzinfo=UTC)
    return max(0.0, (now - created).total_seconds())


def _failure_class_from_reason(reason: Any) -> str:
    raw = str(reason or "").strip().lower()
    if not raw:
        return "unknown"
    token = raw.split(":", 1)[0].replace(" ", "_").replace("-", "_")
    normalized = "".join(ch for ch in token if ch.isalnum() or ch == "_")
    return normalized or "unknown"


def approval_latency_seconds(proposal: dict[str, Any], *, now: datetime) -> float:
    return _parse_iso_age_seconds(proposal.get("created_at"), now=now)


def build_control_plane_observability_snapshot(
    *,
    bridge: _BridgeProtocol,
    collector: _CollectorProtocol,
    now: datetime | None = None,
) -> dict[str, Any]:
    current_time = now or datetime.now(UTC)
    queued_proposals = [
        record
        for record in bridge.list_outbox(statuses={"queued"})
        if record.get("topic") == "control_plane.proposals"
    ]
    queue_ages = [_parse_iso_age_seconds(record.get("created_at"), now=current_time) for record in queued_proposals]
    oldest_queue_age = max(queue_ages, default=0.0)
    avg_queue_age = (sum(queue_ages) / len(queue_ages)) if queue_ages else 0.0

    retry_records = bridge.list_retries()
    max_retry_attempt = max(
        (int(record.get("attempt_count", 0)) for record in retry_records),
        default=0,
    )

    control_plane_dead_letters = [
        record
        for record in bridge.list_dead_letters()
        if str(record.get("topic", "")).startswith("control_plane.")
    ]
    failure_classes: dict[str, int] = {}
    for record in control_plane_dead_letters:
        failure_class = _failure_class_from_reason(record.get("reason"))
        failure_classes[failure_class] = failure_classes.get(failure_class, 0) + 1

    gate_total = collector.get_counter_sum("bos_control_plane_gate_decisions_total")
    blocked_total = collector.get_counter_sum("bos_control_plane_governance_blocks_total")
    block_rate = blocked_total / gate_total if gate_total else 0.0

    return {
        "queue": {
            "pending_proposals": len(queued_proposals),
            "oldest_pending_age_seconds": oldest_queue_age,
            "avg_pending_age_seconds": avg_queue_age,
        },
        "retries": {
            "total": len(retry_records),
            "max_attempt_count": max_retry_attempt,
        },
        "failures": {
            "total_dead_letters": len(control_plane_dead_letters),
            "classes": failure_classes,
        },
        "gate": {
            "decisions_total": gate_total,
            "blocked_total": blocked_total,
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
            "block_rate": block_rate,
        },
    }


__all__ = [
    "approval_latency_seconds",
    "build_control_plane_observability_snapshot",
]
