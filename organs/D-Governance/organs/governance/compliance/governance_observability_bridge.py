# ---
# domain: D-Governance
# layer: organ
# status: active
# ---
from __future__ import annotations

"""
Bridge validation failures into governance, audit, and event observability.

This module intentionally depends only on D-Governance local primitives plus
injected callbacks for audit logging and event publishing. That keeps the
bridge aligned with the B-OS layering rules while still letting integration
tests wire it to real D-Immunity and D-Execution surfaces.
"""

from dataclasses import dataclass
from typing import Any, Protocol

from organs.D_Governance.organs.governance.collaboration.collab_protocol import (
    ChecklistItem,
    PhaseGateReview,
    ProtocolStatus,
)
from organs.D_Governance.organs.governance.consensus.committee import Committee
from organs.D_Governance.organs.execution.workflow_engine import WorkflowEngine, WorkflowPhase


class AuditLogger(Protocol):
    def log_action(
        self,
        actor: str,
        action: str,
        resource: str,
        result: str,
        details: dict[str, Any] | None = None,
    ) -> None: ...


EventPublisher = callable


@dataclass
class GovernanceEscalationRecord:
    model_id: str
    decision: str
    question: str
    event_topic: str
    event_payload: dict[str, Any]
    gate_review: PhaseGateReview
    workflow: WorkflowEngine
    audit_logged: bool


class GovernanceObservabilityBridge:
    """Create a minimal governance escalation trail for failed validations."""

    EVENT_TOPIC = "governance.validation_failure_escalated"

    def __init__(
        self,
        committee: Committee | None = None,
        *,
        audit_logger: AuditLogger | None = None,
        event_publisher: Any | None = None,
    ) -> None:
        self._committee = committee or Committee.create_standard("Governance Observability")
        self._audit_logger = audit_logger
        self._event_publisher = event_publisher

    def escalate_validation_failure(
        self,
        validation_result: Any,
        *,
        actor: str,
        reviewer: str = "@Prime",
        trace_id: str = "",
        remediation: dict[str, Any] | None = None,
        reverified_result: Any | None = None,
    ) -> GovernanceEscalationRecord:
        model_id = str(getattr(validation_result, "model_id", "unknown-model"))
        issues = list(getattr(validation_result, "issues", []))
        status = self._enum_value(getattr(validation_result, "status", "unknown"))
        question = f"Should we remediate validation failure for {model_id}?"
        context = f"status={status}; issues={issues or ['unspecified failure']}"

        deliberation = self._committee.deliberate(
            question,
            context=context,
            options=["remediate", "ignore"],
        )
        decision = (
            "remediate" if not bool(getattr(validation_result, "is_valid", False)) else "accept"
        )
        self._committee.record_decision(
            deliberation,
            decision=decision,
            rationale="Validation failures should become visible governance items with audit evidence.",
        )

        gate_review = PhaseGateReview(
            phase_number=1,
            checklist=[
                ChecklistItem(
                    "Validation failure confirmed",
                    required=True,
                    passed=not bool(getattr(validation_result, "is_valid", False)),
                ),
                ChecklistItem("Governance decision recorded", required=True, passed=True),
                ChecklistItem(
                    "Re-verification passed",
                    required=True,
                    passed=self._reverified_passed(reverified_result),
                ),
            ],
            status=self._gate_status(reverified_result),
            reviewer=reviewer,
        )

        workflow = WorkflowEngine("Governance Observability Bridge")
        with workflow.phase(WorkflowPhase.OBSERVE) as ctx:
            ctx.record("validation_failure", self._result_to_dict(validation_result))
            ctx.record("trace_id", trace_id)
        with workflow.phase(WorkflowPhase.THINK) as ctx:
            ctx.record("question", question)
            ctx.record("decision", decision)
        with workflow.phase(WorkflowPhase.PLAN) as ctx:
            ctx.add_workstream(
                "ws-governance-escalation", "Escalate validation failure", owner=reviewer
            )
        with workflow.phase(WorkflowPhase.EXECUTE) as ctx:
            ctx.record("remediation", remediation or {"required": decision == "remediate"})
        with workflow.phase(WorkflowPhase.VERIFY) as ctx:
            ctx.record("gate_review_passed", gate_review.is_passing())
            if reverified_result is not None:
                ctx.record("reverified_result", self._result_to_dict(reverified_result))
        with workflow.phase(WorkflowPhase.LEARN) as ctx:
            ctx.record(
                "principle", "validation failures must produce a governance-visible audit trail"
            )

        event_payload = {
            "trace_id": trace_id,
            "model_id": model_id,
            "validation_status": status,
            "issues": issues,
            "decision": decision,
            "gate_review_status": gate_review.status.value,
            "gate_review_passed": gate_review.is_passing(),
            "remediation_attached": remediation is not None,
        }

        audit_logged = False
        if self._audit_logger is not None:
            self._audit_logger.log_action(
                actor,
                "governance.validation_escalation",
                model_id,
                decision.upper(),
                details=event_payload,
            )
            audit_logged = True

        if self._event_publisher is not None:
            self._event_publisher(self.EVENT_TOPIC, event_payload)

        return GovernanceEscalationRecord(
            model_id=model_id,
            decision=decision,
            question=question,
            event_topic=self.EVENT_TOPIC,
            event_payload=event_payload,
            gate_review=gate_review,
            workflow=workflow,
            audit_logged=audit_logged,
        )

    @staticmethod
    def _enum_value(value: Any) -> str:
        return str(getattr(value, "value", value))

    @staticmethod
    def _result_to_dict(result: Any) -> dict[str, Any]:
        to_dict = getattr(result, "to_dict", None)
        if callable(to_dict):
            return dict(to_dict())
        return {
            "is_valid": bool(getattr(result, "is_valid", False)),
            "issues": list(getattr(result, "issues", [])),
            "status": str(
                getattr(getattr(result, "status", None), "value", getattr(result, "status", ""))
            ),
            "model_id": str(getattr(result, "model_id", "")),
        }

    @staticmethod
    def _reverified_passed(reverified_result: Any | None) -> bool | None:
        if reverified_result is None:
            return None
        return bool(getattr(reverified_result, "is_valid", False))

    @staticmethod
    def _gate_status(reverified_result: Any | None) -> ProtocolStatus:
        if reverified_result is None:
            return ProtocolStatus.IN_PROGRESS
        if bool(getattr(reverified_result, "is_valid", False)):
            return ProtocolStatus.PASSED
        return ProtocolStatus.FAILED


__all__ = ["GovernanceEscalationRecord", "GovernanceObservabilityBridge"]
