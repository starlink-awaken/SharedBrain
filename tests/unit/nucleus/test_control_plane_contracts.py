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
# Test Control Plane Contracts ≡ Test
# 内涵 ≝ {Test, Control, Plane, Contracts}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestControlPlaneContracts)}
# 功能 ⊢ {Test_Control, Control_Plane, Plane_Init}
# =============================================================================

# ---
# domain: nucleus
# layer: test
# status: active
# ---

from nucleus.Z_Spore.interfaces.contracts import (
    CapabilityMatrixRecord,
    ControlPlaneEventContract,
    ControlPlaneMessagingContract,
    ControlPlaneRoleContract,
    ControlPlaneWorkItemContract,
    DeadLetterRecord,
    DecisionProposalRecord,
    DecisionRecord,
    DeliverableRecord,
    EventEnvelope,
    InboxRecord,
    OutboxRecord,
    RetryRecord,
    RoleBindingStateRecord,
    RoleCapabilityRecord,
    RolePolicyRecord,
    RoleProfileRecord,
    VerificationRecord,
    WorkItemRecord,
)


def test_contract_package_exports_control_plane_types() -> None:
    assert "event_id" in ControlPlaneEventContract.REQUIRED_FIELDS
    assert "pending" in ControlPlaneWorkItemContract.WORK_ITEM_STATUSES
    assert "allow" in ControlPlaneRoleContract.POLICY_EFFECTS


def test_event_envelope_contract_supports_legacy_aliases() -> None:
    envelope: EventEnvelope = {
        "event_id": "evt-1",
        "topic": "execution.task.submitted",
        "source": "task_manager",
        "occurred_at": "2026-03-16T12:00:00Z",
        "payload": {"task_id": "TASK_1"},
        "event_type": "task_submitted",
        "timestamp": 123.45,
    }
    assert set(ControlPlaneEventContract.REQUIRED_FIELDS).issubset(envelope)
    assert ControlPlaneEventContract.COMPATIBILITY_ALIASES["event_type"] == "topic"
    assert ControlPlaneEventContract.COMPATIBILITY_ALIASES["timestamp"] == "occurred_at"


def test_work_item_contract_forms_minimum_evidence_chain() -> None:
    work_item: WorkItemRecord = {
        "work_id": "work-1",
        "title": "Wire cognition slice",
        "phase": "execute",
        "status": "in_progress",
        "owner": "@Builder",
        "created_at": "2026-03-16T12:00:00Z",
    }
    deliverable: DeliverableRecord = {
        "deliverable_id": "deliv-1",
        "work_id": work_item["work_id"],
        "title": "Contract draft",
        "status": "submitted",
        "created_at": "2026-03-16T12:05:00Z",
    }
    proposal: DecisionProposalRecord = {
        "proposal_id": "prop-1",
        "work_id": work_item["work_id"],
        "requested_by": "@Builder",
        "summary": "Approve contract shape",
        "created_at": "2026-03-16T12:06:00Z",
    }
    decision: DecisionRecord = {
        "decision_id": "dec-1",
        "proposal_id": proposal["proposal_id"],
        "work_id": work_item["work_id"],
        "outcome": "approved",
        "approver": "@Prime",
        "reason": "Fits current architecture",
        "decided_at": "2026-03-16T12:07:00Z",
    }
    verification: VerificationRecord = {
        "verification_id": "ver-1",
        "work_id": work_item["work_id"],
        "status": "passed",
        "verifier": "@QA",
        "verified_at": "2026-03-16T12:08:00Z",
    }

    assert work_item["work_id"] == deliverable["work_id"] == proposal["work_id"]
    assert decision["proposal_id"] == proposal["proposal_id"]
    assert verification["work_id"] == work_item["work_id"]


def test_role_contract_aligns_with_runtime_state_shape() -> None:
    capability: RoleCapabilityRecord = {
        "capability_id": "cap-approve",
        "name": "approve-governance",
        "domain": "governance",
        "safety_level": "high",
    }
    profile: RoleProfileRecord = {
        "role_id": "role-governor",
        "name": "Governor",
        "domain": "governance",
        "default_binding_strategy": "on_demand",
        "capabilities": [capability],
    }
    matrix: CapabilityMatrixRecord = {
        "matrix_id": "matrix-1",
        "roles": {profile["role_id"]: profile["capabilities"]},
        "created_at": "2026-03-16T12:08:30Z",
    }
    runtime_state: RoleBindingStateRecord = {
        "role_id": profile["role_id"],
        "binding_strategy": "on_demand",
        "current_worker": "worker-1",
        "current_task_id": "TASK_1",
        "session_id": "sess-1",
        "last_active": "2026-03-16T12:09:00Z",
        "accumulated_load": 0.5,
        "version": 2,
    }
    policy: RolePolicyRecord = {
        "role_id": profile["role_id"],
        "resource": "bos://governance/approval/submit",
        "action": "submit",
        "effect": "require_approval",
        "required_approval_type": "architecture",
    }

    assert set(ControlPlaneRoleContract.REQUIRED_ROLE_PROFILE_FIELDS).issubset(profile)
    assert set(ControlPlaneRoleContract.REQUIRED_CAPABILITY_MATRIX_FIELDS).issubset(matrix)
    assert set(ControlPlaneRoleContract.REQUIRED_RUNTIME_STATE_FIELDS).issubset(runtime_state)
    assert policy["effect"] in ControlPlaneRoleContract.POLICY_EFFECTS


def test_messaging_contract_covers_inbox_outbox_retry_and_dead_letter() -> None:
    outbox: OutboxRecord = {
        "message_id": "msg-1",
        "outbox_id": "out-1",
        "source_id": "role-orchestrator",
        "topic": "execution.result.ready",
        "status": "queued",
        "created_at": "2026-03-16T12:10:00Z",
        "payload": {"task_id": "TASK_1"},
    }
    inbox: InboxRecord = {
        "message_id": outbox["message_id"],
        "inbox_id": "in-1",
        "target_id": "worker-1",
        "topic": outbox["topic"],
        "status": "delivered",
        "created_at": "2026-03-16T12:10:01Z",
        "payload": outbox["payload"],
    }
    retry: RetryRecord = {
        "message_id": outbox["message_id"],
        "attempt_count": 1,
        "max_attempts": 3,
        "retry_after_s": 5.0,
        "scheduled_at": "2026-03-16T12:10:02Z",
        "reason": "queue full",
    }
    dead_letter: DeadLetterRecord = {
        "message_id": outbox["message_id"],
        "topic": outbox["topic"],
        "source_id": outbox["source_id"],
        "failed_at": "2026-03-16T12:10:03Z",
        "reason": "exhausted retries",
        "payload": outbox["payload"],
    }

    assert set(ControlPlaneMessagingContract.REQUIRED_OUTBOX_FIELDS).issubset(outbox)
    assert set(ControlPlaneMessagingContract.REQUIRED_INBOX_FIELDS).issubset(inbox)
    assert retry["attempt_count"] < retry["max_attempts"]
    assert dead_letter["reason"] == "exhausted retries"
