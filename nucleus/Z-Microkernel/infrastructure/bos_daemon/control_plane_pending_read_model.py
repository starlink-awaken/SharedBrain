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

from typing import Any, Protocol


class _OutboxReadBridge(Protocol):
    def list_outbox(self, statuses: set[str] | None = None) -> list[dict[str, Any]]: ...


def serialize_pending_proposal(proposal: dict[str, Any]) -> dict[str, Any]:
    payload = proposal.get("payload", {})
    ownership = payload.get("ownership")
    return {
        "proposal_id": proposal.get("proposal_id", ""),
        "work_id": proposal.get("work_id", ""),
        "requested_by": proposal.get("requested_by", ""),
        "summary": proposal.get("summary", ""),
        "created_at": proposal.get("created_at", ""),
        "uri": payload.get("uri", ""),
        "approval_type": payload.get("approval_type", ""),
        "governance_scope": payload.get("governance_scope", ""),
        "blast_radius": payload.get("blast_radius", ""),
        "required_fields": list(payload.get("required_fields", []))
        if isinstance(payload.get("required_fields"), list)
        else [],
        "ownership": dict(ownership) if isinstance(ownership, dict) else {},
    }


def list_pending_proposals(
    bridge: _OutboxReadBridge, *, limit: int = 20
) -> list[dict[str, Any]]:
    proposals: list[dict[str, Any]] = []
    for record in bridge.list_outbox(statuses={"queued"}):
        if record.get("topic") != "control_plane.proposals":
            continue
        proposal = record.get("payload", {})
        if isinstance(proposal, dict):
            proposals.append(serialize_pending_proposal(proposal))
    return proposals[: max(limit, 0)]


__all__ = [
    "list_pending_proposals",
    "serialize_pending_proposal",
]
