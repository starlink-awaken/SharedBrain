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

from collections.abc import Callable
from typing import Any, cast

from nucleus.Z_Spore.interfaces.contracts.control_plane_work_items import (
    DecisionProposalRecord,
    DecisionRecord,
)

from .control_plane_policy import (
    apply_approval_decision_params as _apply_approval_decision_params,
)
from .control_plane_policy import (
    build_router_approval_proposal as _build_router_approval_proposal,
)

type EnsureTruthRequestId = Callable[[DecisionProposalRecord], str]
type RecordContinuitySignal = Callable[[str], None]


def _proposal_requests_continuity(proposal: dict[str, Any]) -> bool:
    return str(proposal.get("requested_by", "") or "").strip() == "memory:legacy-continuity"


def stage_router_approval_proposal(
    *,
    bridge: Any,
    uri: str,
    params: dict[str, Any],
    approval_result: dict[str, Any],
    ensure_truth_request_id: EnsureTruthRequestId,
    record_continuity_signal: RecordContinuitySignal,
    now: str,
) -> None:
    """Persist a router-originated approval request for later replay."""
    proposal_id = approval_result.get("proposal_id")
    if not isinstance(proposal_id, str) or not proposal_id:
        return

    proposal = _build_router_approval_proposal(
        uri=uri,
        params=params,
        approval_result=approval_result,
        created_at=now,
    )
    is_continuity_requested = _proposal_requests_continuity(proposal)
    ensure_truth_request_id(proposal)
    bridge.stage_delivery(
        source_id=proposal["requested_by"],
        target_id="governance:approval-router",
        topic="control_plane.proposals",
        payload=dict(proposal),
    )
    if is_continuity_requested:
        record_continuity_signal("proposal_staged")


def retrieve_proposal_record(bridge: Any, proposal_id: str) -> dict[str, Any] | None:
    """Look up a queued approval proposal record by ID from the durable message bridge."""
    for record in bridge.list_outbox(statuses={"queued"}):
        if (
            record.get("topic") == "control_plane.proposals"
            and record.get("payload", {}).get("proposal_id") == proposal_id
        ):
            return cast(dict[str, Any], record)
    return None


def retrieve_proposal(bridge: Any, proposal_id: str) -> dict[str, Any] | None:
    record = retrieve_proposal_record(bridge, proposal_id)
    if record is None:
        return None
    payload = record.get("payload")
    if isinstance(payload, dict):
        return payload
    return None


def proposal_has_decision(bridge: Any, proposal_id: str) -> bool:
    return any(
        record.get("topic") == "control_plane.decisions"
        and record.get("payload", {}).get("proposal_id") == proposal_id
        for record in bridge.list_outbox()
    )


def persist_approval_decision(
    bridge: Any,
    *,
    approver: str,
    decision_record: DecisionRecord,
) -> None:
    bridge.stage_delivery(
        source_id=f"approver:{approver}",
        target_id="control-plane:daemon-gate",
        topic="control_plane.decisions",
        payload=dict(decision_record),
    )


def build_approval_replay_request(
    proposal: dict[str, Any],
    *,
    decision_id: str,
) -> tuple[str, dict[str, Any]]:
    original = proposal.get("payload")
    payload = original if isinstance(original, dict) else {}
    uri = str(payload.get("uri", ""))
    params_value = payload.get("params")
    params = dict(params_value) if isinstance(params_value, dict) else {}
    replay_params = _apply_approval_decision_params(
        params=params,
        required_fields=payload.get("required_fields", []),
        decision_id=decision_id,
    )
    return uri, replay_params


__all__ = [
    "build_approval_replay_request",
    "persist_approval_decision",
    "proposal_has_decision",
    "retrieve_proposal",
    "retrieve_proposal_record",
    "stage_router_approval_proposal",
]
