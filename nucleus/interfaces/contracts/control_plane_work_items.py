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
# Control Plane Work Items ≡ Module
# 内涵 ≝ {Control, Plane, Work, Items}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, ControlPlaneWorkItems)}
# 功能 ⊢ {Control_Plane, Plane_Work, Work_Init}
# =============================================================================

# ---
# domain: nucleus
# layer: interface
# status: active
# ---

"""
Control-plane work item contracts for execution, verification, and governance.

The goal is to define a shared evidence-chain vocabulary without replacing
existing domain models such as WorkstreamSpec, Decision, or VerificationResult.
"""

from collections.abc import Mapping
from typing import Final, Literal, NotRequired, TypeAlias, TypedDict

JSONScalar: TypeAlias = str | int | float | bool | None
JSONValue: TypeAlias = JSONScalar | list["JSONValue"] | Mapping[str, "JSONValue"]
JSONPayload: TypeAlias = Mapping[str, JSONValue]

WorkflowPhaseValue = Literal["observe", "think", "plan", "execute", "verify", "learn"]
WorkItemStatusValue = Literal[
    "pending",
    "in_progress",
    "done",
    "blocked",
    "failed",
    "cancelled",
]
DeliverableStatusValue = Literal["draft", "submitted", "accepted", "rejected", "superseded"]
DecisionOutcomeValue = Literal["approved", "rejected", "routed", "cancelled"]
VerificationStatusValue = Literal["pending", "passed", "failed", "waived"]
RemediationStatusValue = Literal["open", "in_progress", "verified", "closed", "rejected"]


class WorkItemRecord(TypedDict):
    """Canonical work item that can wrap task/workstream style entities."""

    work_id: str
    title: str
    phase: WorkflowPhaseValue
    status: WorkItemStatusValue
    owner: str
    created_at: str | float
    description: NotRequired[str]
    task_id: NotRequired[str]
    session_id: NotRequired[str]
    trace_id: NotRequired[str]
    parent_work_id: NotRequired[str]


class DeliverableRecord(TypedDict):
    """Artifact acceptance record attached to a work item."""

    deliverable_id: str
    work_id: str
    title: str
    status: DeliverableStatusValue
    created_at: str | float
    evidence: NotRequired[list[str]]
    summary: NotRequired[str]


class DecisionProposalRecord(TypedDict):
    """Approval or routing proposal awaiting a decision."""

    proposal_id: str
    work_id: str
    requested_by: str
    summary: str
    created_at: str | float
    payload: NotRequired[JSONPayload]
    approval_required: NotRequired[bool]
    trace_id: NotRequired[str]


class DecisionRecord(TypedDict):
    """Resolved decision linked to a work item and proposal."""

    decision_id: str
    proposal_id: str
    work_id: str
    outcome: DecisionOutcomeValue
    approver: str
    reason: str
    decided_at: str | float
    request_id: NotRequired[str]
    trace_id: NotRequired[str]


class VerificationRecord(TypedDict):
    """Verification outcome for a work item or deliverable."""

    verification_id: str
    work_id: str
    status: VerificationStatusValue
    verifier: str
    verified_at: str | float
    gate_name: NotRequired[str]
    notes: NotRequired[list[str]]
    evidence: NotRequired[list[str]]


class RemediationItem(TypedDict):
    """Follow-up correction item created from verification or governance failure."""

    remediation_id: str
    work_id: str
    status: RemediationStatusValue
    opened_at: str | float
    reason: str
    owner: NotRequired[str]
    related_decision_id: NotRequired[str]
    related_verification_id: NotRequired[str]
    trace_id: NotRequired[str]


class ControlPlaneWorkItemContract:
    """Namespace sentinel for work item contract constants and compatibility hints."""

    PHASES: Final[tuple[WorkflowPhaseValue, ...]] = (
        "observe",
        "think",
        "plan",
        "execute",
        "verify",
        "learn",
    )
    WORK_ITEM_STATUSES: Final[tuple[WorkItemStatusValue, ...]] = (
        "pending",
        "in_progress",
        "done",
        "blocked",
        "failed",
        "cancelled",
    )
    DELIVERABLE_STATUSES: Final[tuple[DeliverableStatusValue, ...]] = (
        "draft",
        "submitted",
        "accepted",
        "rejected",
        "superseded",
    )
    DECISION_OUTCOMES: Final[tuple[DecisionOutcomeValue, ...]] = (
        "approved",
        "rejected",
        "routed",
        "cancelled",
    )
    VERIFICATION_STATUSES: Final[tuple[VerificationStatusValue, ...]] = (
        "pending",
        "passed",
        "failed",
        "waived",
    )
    REMEDIATION_STATUSES: Final[tuple[RemediationStatusValue, ...]] = (
        "open",
        "in_progress",
        "verified",
        "closed",
        "rejected",
    )

    COMPATIBILITY_HINTS: dict[str, dict[str, str]] = {
        "organs.D_Governance.organs.workflow_engine.WorkstreamSpec": {
            "ws_id": "work_id",
            "title": "title",
            "owner": "owner",
            "status": "status",
        },
        "organs.D_Governance.organs.approval_router.Decision": {
            "id": "decision_id",
            "request_id": "request_id",
            "decision": "outcome",
            "created_at": "decided_at",
        },
        "organs.D_Immunity.organs.audit_ledger.VerificationResult": {
            "valid": "status",
            "first_violation_id": "related_verification_id",
        },
    }


__all__ = [
    "ControlPlaneWorkItemContract",
    "DecisionOutcomeValue",
    "DecisionProposalRecord",
    "DecisionRecord",
    "DeliverableRecord",
    "DeliverableStatusValue",
    "RemediationItem",
    "RemediationStatusValue",
    "VerificationRecord",
    "VerificationStatusValue",
    "WorkItemRecord",
    "WorkItemStatusValue",
    "WorkflowPhaseValue",
]
