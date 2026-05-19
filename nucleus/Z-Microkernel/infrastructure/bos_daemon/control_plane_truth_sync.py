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

from typing import Any, Literal, Protocol, cast

from nucleus.Z_Spore.interfaces.contracts.control_plane_work_items import DecisionProposalRecord

_TRUTH_STATUS_APPROVED = "approved"
_TRUTH_STATUS_REJECTED = "rejected"
_TRUTH_STATUS_ROUTED = "routed"


class _TruthRouter(Protocol):
    def get_request(self, request_id: str) -> Any: ...

    def submit_request(
        self,
        *,
        request_type: str,
        payload: dict[str, Any],
        requester: str,
    ) -> Any: ...

    def route_to_committee(self, request_id: str, committee_id: str) -> bool: ...

    def record_decision(
        self,
        *,
        request_id: str,
        decision: str,
        reason: str,
        approver: str,
    ) -> bool: ...


def _normalize_truth_request_id(value: Any) -> str | None:
    if not isinstance(value, str):
        return None
    stripped = value.strip()
    return stripped or None


def _serialize_truth_payload(proposal: dict[str, Any]) -> dict[str, Any]:
    payload = proposal.get("payload", {})
    params = payload.get("params", {})
    required_fields = payload.get("required_fields", [])
    ownership = payload.get("ownership", {})
    return {
        "proposal_id": proposal.get("proposal_id", ""),
        "work_id": proposal.get("work_id", ""),
        "summary": proposal.get("summary", ""),
        "uri": payload.get("uri", ""),
        "params": dict(params) if isinstance(params, dict) else {},
        "approval_type": payload.get("approval_type", ""),
        "governance_scope": payload.get("governance_scope", ""),
        "blast_radius": payload.get("blast_radius", ""),
        "required_fields": list(required_fields) if isinstance(required_fields, list) else [],
        "ownership": dict(ownership) if isinstance(ownership, dict) else {},
    }


def ensure_truth_request_id(
    proposal: DecisionProposalRecord | dict[str, Any],
    *,
    truth_router: _TruthRouter,
    committee_id: str,
) -> str:
    proposal_data = cast(dict[str, Any], proposal)
    payload = proposal_data.setdefault("payload", {})
    existing_request_id = _normalize_truth_request_id(payload.get("truth_request_id"))
    if existing_request_id is not None:
        existing_request = truth_router.get_request(existing_request_id)
        if existing_request is not None:
            return existing_request_id

    requester = (
        str(proposal_data.get("requested_by", "") or "").strip() or "control-plane:daemon-gate"
    )
    approval_type = str(payload.get("approval_type", "") or "").strip() or "control_plane"
    request = truth_router.submit_request(
        request_type=approval_type,
        payload=_serialize_truth_payload(proposal_data),
        requester=requester,
    )
    request_id = str(request.id)
    routed = truth_router.route_to_committee(request_id, committee_id)
    if routed is not True:
        raise RuntimeError(f"Failed to route canonical approval request {request_id}")
    payload["truth_request_id"] = request_id
    return request_id


def sync_truth_decision(
    *,
    proposal: dict[str, Any],
    decision: Literal["approve", "deny"],
    approver: str,
    reason: str,
    truth_router: _TruthRouter,
    committee_id: str,
) -> str:
    truth_request_id = ensure_truth_request_id(
        proposal,
        truth_router=truth_router,
        committee_id=committee_id,
    )
    request = truth_router.get_request(truth_request_id)
    desired_status = _TRUTH_STATUS_APPROVED if decision == "approve" else _TRUTH_STATUS_REJECTED

    if request is not None and request.status == desired_status:
        return truth_request_id

    if request is not None and request.status == "pending":
        routed = truth_router.route_to_committee(truth_request_id, committee_id)
        if routed is not True:
            raise RuntimeError(f"Failed to route canonical approval request {truth_request_id}")
        request = truth_router.get_request(truth_request_id)

    if request is not None and request.status not in {_TRUTH_STATUS_ROUTED, desired_status}:
        raise RuntimeError(
            f"Canonical approval request {truth_request_id} is already in terminal state {request.status}"
        )

    decision_recorded = truth_router.record_decision(
        request_id=truth_request_id,
        decision=desired_status,
        reason=reason,
        approver=approver,
    )
    if decision_recorded is not True:
        raise RuntimeError(f"Failed to record canonical approval decision for {truth_request_id}")
    return truth_request_id


__all__ = [
    "ensure_truth_request_id",
    "sync_truth_decision",
]
