from __future__ import annotations

"""
---
Type: TestSuite
Status: ACTIVE
Version: 1.0.0
Authority: tests/AGENTS.md
Layer: L4
Domain: nucleus/Z-Microkernel/infrastructure/bos_daemon
---
"""

from nucleus.Z_Microkernel.infrastructure.bos_daemon import (
    control_plane_pending_read_model as pending_read_model,
)
from nucleus.Z_Microkernel.organs.event_store import EventStore
from nucleus.Z_Microkernel.syscall.durable_message_bridge import DurableMessageBridge


def _stage_pending_proposal(
    bridge: DurableMessageBridge,
    *,
    proposal_id: str,
    topic: str = "control_plane.proposals",
) -> None:
    bridge.stage_delivery(
        source_id="governance:hive-federation",
        target_id="governance:approval-router",
        topic=topic,
        payload={
            "proposal_id": proposal_id,
            "work_id": f"gate:bos://hive/federate/{proposal_id}",
            "requested_by": "governance:hive-federation",
            "summary": f"Approval required for {proposal_id}",
            "created_at": "2026-03-30T00:00:00+00:00",
            "payload": {
                "uri": f"bos://hive/federate/{proposal_id}",
                "params": {"proposal_id": proposal_id},
                "approval_type": "governance",
                "governance_scope": "cluster",
                "blast_radius": "cluster",
                "required_fields": ["consent_acknowledged", "approval_receipt"],
                "ownership": {
                    "truth_owner": "organs/D-Governance/organs/voting/approval_router.py",
                    "runtime_owner": "nucleus/Z-Microkernel/infrastructure/bos_daemon/control_plane.py",
                    "ingress_surface": "organs/D-Governance/organs/governance/routes/hive.py",
                },
            },
            "approval_required": True,
        },
    )


def test_pending_read_model_public_surface_stays_narrow() -> None:
    assert pending_read_model.__all__ == [
        "list_pending_proposals",
        "serialize_pending_proposal",
    ]
    assert not hasattr(pending_read_model, "proposal_has_decision")
    assert not hasattr(pending_read_model, "retrieve_proposal")
    assert not hasattr(pending_read_model, "retrieve_proposal_record")


def test_list_pending_proposals_serializes_control_plane_records() -> None:
    bridge = DurableMessageBridge(EventStore())
    bridge.stage_delivery(
        source_id="governance:hive-federation",
        target_id="governance:approval-router",
        topic="control_plane.proposals",
        payload={
            "proposal_id": "proposal-hive-1",
            "work_id": "gate:bos://hive/federate/init_round",
            "requested_by": "governance:hive-federation",
            "summary": "Approval required for bos://hive/federate/init_round (cluster)",
            "created_at": "2026-03-30T00:00:00+00:00",
            "payload": {
                "uri": "bos://hive/federate/init_round",
                "params": {"participant_twin_ids": ["family-alpha", "family-beta"]},
                "approval_type": "governance",
                "governance_scope": "cluster",
                "blast_radius": "cluster",
                "required_fields": ["consent_acknowledged", "approval_receipt"],
                "ownership": {
                    "truth_owner": "organs/D-Governance/organs/voting/approval_router.py",
                    "runtime_owner": "nucleus/Z-Microkernel/infrastructure/bos_daemon/control_plane.py",
                    "ingress_surface": "organs/D-Governance/organs/governance/routes/hive.py",
                },
            },
            "approval_required": True,
        },
    )
    bridge.stage_delivery(
        source_id="worker-ops",
        target_id="governance:approval-router",
        topic="control_plane.proposals",
        payload={
            "proposal_id": "proposal-runtime-2",
            "work_id": "gate:bos://execution/task/kill",
            "requested_by": "worker-ops",
            "summary": "Approval required for execution kill",
            "created_at": "2026-03-30T00:01:00+00:00",
            "payload": {
                "uri": "bos://execution/task/kill",
                "params": {"task_id": "task-2"},
                "approval_type": "governance",
                "required_fields": "approval_receipt",
                "ownership": "runtime-owner",
            },
            "approval_required": True,
        },
    )
    bridge.stage_delivery(
        source_id="approver:ops@bos",
        target_id="governance:approval-router",
        topic="control_plane.decisions",
        payload={"proposal_id": "proposal-runtime-2"},
    )

    approvals = pending_read_model.list_pending_proposals(bridge, limit=1)

    assert approvals == [
        {
            "proposal_id": "proposal-hive-1",
            "work_id": "gate:bos://hive/federate/init_round",
            "requested_by": "governance:hive-federation",
            "summary": "Approval required for bos://hive/federate/init_round (cluster)",
            "created_at": "2026-03-30T00:00:00+00:00",
            "uri": "bos://hive/federate/init_round",
            "approval_type": "governance",
            "governance_scope": "cluster",
            "blast_radius": "cluster",
            "required_fields": ["consent_acknowledged", "approval_receipt"],
            "ownership": {
                "truth_owner": "organs/D-Governance/organs/voting/approval_router.py",
                "runtime_owner": "nucleus/Z-Microkernel/infrastructure/bos_daemon/control_plane.py",
                "ingress_surface": "organs/D-Governance/organs/governance/routes/hive.py",
            },
        }
    ]


def test_list_pending_proposals_enforces_limit_boundaries_and_filters_status_and_topic() -> None:
    bridge = DurableMessageBridge(EventStore())
    first_record, _ = bridge.stage_delivery(
        source_id="governance:hive-federation",
        target_id="governance:approval-router",
        topic="control_plane.proposals",
        payload={
            "proposal_id": "proposal-queued-1",
            "work_id": "gate:bos://hive/federate/init_round",
            "requested_by": "governance:hive-federation",
            "summary": "Approval required for bos://hive/federate/init_round (cluster)",
            "created_at": "2026-03-30T00:00:00+00:00",
            "payload": {
                "uri": "bos://hive/federate/init_round",
                "params": {"participant_twin_ids": ["family-alpha", "family-beta"]},
                "approval_type": "governance",
                "governance_scope": "cluster",
                "blast_radius": "cluster",
                "required_fields": ["consent_acknowledged", "approval_receipt"],
                "ownership": {
                    "truth_owner": "organs/D-Governance/organs/voting/approval_router.py",
                    "runtime_owner": "nucleus/Z-Microkernel/infrastructure/bos_daemon/control_plane.py",
                    "ingress_surface": "organs/D-Governance/organs/governance/routes/hive.py",
                },
            },
            "approval_required": True,
        },
    )
    _stage_pending_proposal(bridge, proposal_id="proposal-queued-2")
    _stage_pending_proposal(bridge, proposal_id="proposal-other-topic", topic="control_plane.decisions")
    bridge.ack_delivery(
        message_id=first_record["message_id"],
        target_id="governance:approval-router",
    )
    _stage_pending_proposal(bridge, proposal_id="proposal-queued-3")

    assert pending_read_model.list_pending_proposals(bridge, limit=0) == []
    assert pending_read_model.list_pending_proposals(bridge, limit=-5) == []
    assert [item["proposal_id"] for item in pending_read_model.list_pending_proposals(bridge, limit=99)] == [
        "proposal-queued-2",
        "proposal-queued-3",
    ]


def test_serialize_pending_proposal_returns_exact_keyset_with_defensive_copies() -> None:
    required_fields = ["consent_acknowledged", "approval_receipt"]
    ownership = {
        "truth_owner": "organs/D-Governance/organs/voting/approval_router.py",
        "runtime_owner": "nucleus/Z-Microkernel/infrastructure/bos_daemon/control_plane.py",
        "ingress_surface": "organs/D-Governance/organs/governance/routes/hive.py",
    }
    proposal = {
        "proposal_id": "proposal-hive-1",
        "work_id": "gate:bos://hive/federate/init_round",
        "requested_by": "governance:hive-federation",
        "summary": "Approval required for bos://hive/federate/init_round (cluster)",
        "created_at": "2026-03-30T00:00:00+00:00",
        "payload": {
            "uri": "bos://hive/federate/init_round",
            "approval_type": "governance",
            "governance_scope": "cluster",
            "blast_radius": "cluster",
            "required_fields": required_fields,
            "ownership": ownership,
        },
    }

    serialized = pending_read_model.serialize_pending_proposal(proposal)
    required_fields.append("mutated")
    ownership["new_key"] = "mutated"

    assert tuple(serialized.keys()) == (
        "proposal_id",
        "work_id",
        "requested_by",
        "summary",
        "created_at",
        "uri",
        "approval_type",
        "governance_scope",
        "blast_radius",
        "required_fields",
        "ownership",
    )
    assert serialized["required_fields"] == ["consent_acknowledged", "approval_receipt"]
    assert serialized["ownership"] == {
        "truth_owner": "organs/D-Governance/organs/voting/approval_router.py",
        "runtime_owner": "nucleus/Z-Microkernel/infrastructure/bos_daemon/control_plane.py",
        "ingress_surface": "organs/D-Governance/organs/governance/routes/hive.py",
    }
