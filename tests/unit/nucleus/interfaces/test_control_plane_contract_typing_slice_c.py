from __future__ import annotations

from nucleus.Z_Spore.interfaces.contracts.control_plane_events import EventEnvelopeRequired
from nucleus.Z_Spore.interfaces.contracts.control_plane_messaging import (
    ControlPlaneMessagingContract,
    InboxRecord,
)
from nucleus.Z_Spore.interfaces.contracts.control_plane_work_items import (
    ControlPlaneWorkItemContract,
    DecisionProposalRecord,
)


def test_workflow_event_and_messaging_payload_support_nested_json_shape() -> None:
    event: EventEnvelopeRequired = {
        "event_id": "evt-1",
        "topic": "workflow.updated",
        "source": "workflow-engine",
        "occurred_at": "2026-04-12T10:00:00Z",
        "payload": {
            "work_id": "work-1",
            "meta": {"attempt": 2, "ok": True, "tags": ["governance", "execution"]},
        },
    }
    inbox: InboxRecord = {
        "message_id": "msg-1",
        "inbox_id": "inbox-a",
        "target_id": "worker-1",
        "topic": "workflow.updated",
        "status": "queued",
        "created_at": "2026-04-12T10:00:01Z",
        "payload": event["payload"],
    }

    assert inbox["payload"]["meta"]["attempt"] == 2


def test_governance_work_item_proposal_payload_supports_nested_json_shape() -> None:
    proposal: DecisionProposalRecord = {
        "proposal_id": "prop-1",
        "work_id": "work-1",
        "requested_by": "planner",
        "summary": "Request verify gate",
        "created_at": "2026-04-12T10:00:02Z",
        "payload": {
            "criteria": {"latency_ms_p95": 1000, "min_pass_rate": 0.95},
            "remediation": ["retry", "escalate"],
        },
    }

    assert proposal["payload"]["criteria"]["min_pass_rate"] == 0.95


def test_execution_contract_status_collections_match_expected_literals() -> None:
    assert tuple(ControlPlaneMessagingContract.DELIVERY_STATUSES) == (
        "queued",
        "delivered",
        "acked",
        "retrying",
        "dead_letter",
    )
    assert tuple(ControlPlaneWorkItemContract.PHASES) == (
        "observe",
        "think",
        "plan",
        "execute",
        "verify",
        "learn",
    )
