from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Decision State Machine ≡ Module
# 内涵 ≝ {Decision, State, Machine}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, DecisionStateMachine)}
# 功能 ⊢ {Decision_State, State_Machine, Machine_Init}
# =============================================================================

# ---
# domain: nucleus
# layer: microkernel
# status: active
# ---

"""
Decision state machine for proposal→decision→execution lifecycle.

Manages the lifecycle of governance proposals through a formal state machine
backed by DurableMessageBridge for persistence and audit trail.
"""

import logging
import uuid
from collections.abc import Mapping
from datetime import UTC, datetime
from enum import Enum
from typing import Any, Literal, TypedDict, cast

from nucleus.Z_Microkernel.syscall.durable_message_bridge import DurableMessageBridge
from nucleus.Z_Microkernel.syscall.role_policy_gate import RolePolicyDecision
from nucleus.Z_Spore.interfaces.contracts.control_plane_work_items import (
    DecisionOutcomeValue,
    DecisionRecord,
)

logger = logging.getLogger(__name__)

DecisionInput = Literal["approved", "denied"]


class ProposalRecord(TypedDict):
    proposal_id: str
    state: str
    request_context: dict[str, Any]
    gate_allowed: bool
    gate_effect: str
    gate_reason: str
    requires_approval: bool
    approval_type: str
    created_at: str
    updated_at: str


class ProposalState(Enum):
    """Lifecycle states for a governance proposal."""

    pending = "pending"
    approved = "approved"
    denied = "denied"
    timed_out = "timed_out"
    expired = "expired"


class DecisionStateMachine:
    """Formal state machine for proposal→decision→execution lifecycle.

    Uses DurableMessageBridge as an append-only ledger so every state
    transition is persisted and replayable.
    """

    PROPOSAL_TOPIC = "decision_sm.proposals"
    DECISION_TOPIC = "decision_sm.decisions"

    def __init__(self, bridge: DurableMessageBridge | None = None) -> None:
        self._bridge = bridge or DurableMessageBridge()

    def create_proposal(
        self,
        request_context: Mapping[str, Any],
        gate_decision: RolePolicyDecision,
    ) -> str:
        """Create a new proposal from a gate decision and return its id."""
        proposal_id = f"proposal:{uuid.uuid4()}"
        now = datetime.now(UTC).isoformat()

        record: ProposalRecord = {
            "proposal_id": proposal_id,
            "state": ProposalState.pending.value,
            "request_context": dict(request_context),
            "gate_allowed": gate_decision.allowed,
            "gate_effect": gate_decision.effect,
            "gate_reason": gate_decision.reason,
            "requires_approval": gate_decision.requires_approval,
            "approval_type": gate_decision.approval_type,
            "created_at": now,
            "updated_at": now,
        }
        self._publish_proposal(record)
        logger.info("Created proposal %s (effect=%s)", proposal_id, gate_decision.effect)
        return proposal_id

    def submit_decision(
        self,
        proposal_id: str,
        decision: DecisionInput,
        approver: str,
        reason: str,
    ) -> DecisionRecord:
        """Submit a decision (approved/denied) for an existing proposal."""
        proposal = self.get_proposal(proposal_id)
        if proposal is None:
            raise ValueError(f"proposal '{proposal_id}' not found")

        current = proposal["state"]
        if current != ProposalState.pending.value:
            raise ValueError(
                f"proposal '{proposal_id}' is in state '{current}', expected 'pending'"
            )

        new_state = ProposalState.approved if decision == "approved" else ProposalState.denied
        now = datetime.now(UTC).isoformat()

        updated = cast(
            ProposalRecord,
            {
                **proposal,
                "state": new_state.value,
                "updated_at": now,
            },
        )
        self._publish_proposal(updated)

        decision_id = f"decision:{uuid.uuid4()}"
        outcome: DecisionOutcomeValue = "approved" if decision == "approved" else "rejected"
        decision_record: DecisionRecord = {
            "decision_id": decision_id,
            "proposal_id": proposal_id,
            "work_id": proposal.get("request_context", {}).get("work_id", ""),
            "outcome": outcome,
            "approver": approver,
            "reason": reason,
            "decided_at": now,
        }
        self._publish_decision(decision_record)
        logger.info(
            "Decision %s on proposal %s: %s by %s",
            decision_id,
            proposal_id,
            outcome,
            approver,
        )
        return decision_record

    def get_proposal(self, proposal_id: str) -> ProposalRecord | None:
        """Return the latest state of a proposal, or None if not found."""
        for record in self._latest_proposals():
            if record.get("proposal_id") == proposal_id:
                return record
        return None

    def check_timeout(
        self,
        proposal_id: str,
        timeout_seconds: float = 3600,
    ) -> bool:
        """Auto-expire a stale pending proposal. Returns True if expired."""
        proposal = self.get_proposal(proposal_id)
        if proposal is None:
            return False
        if proposal["state"] != ProposalState.pending.value:
            return False

        created = datetime.fromisoformat(proposal["created_at"])
        elapsed = (datetime.now(UTC) - created).total_seconds()
        if elapsed < timeout_seconds:
            return False

        updated = cast(
            ProposalRecord,
            {
                **proposal,
                "state": ProposalState.timed_out.value,
                "updated_at": datetime.now(UTC).isoformat(),
            },
        )
        self._publish_proposal(updated)
        logger.info("Proposal %s timed out after %.0fs", proposal_id, elapsed)
        return True

    def list_pending(self) -> list[ProposalRecord]:
        """Return all proposals currently in pending state."""
        return [
            record
            for record in self._latest_proposals()
            if record.get("state") == ProposalState.pending.value
        ]

    def _latest_proposals(self) -> list[ProposalRecord]:
        """Replay proposal topic and return latest version of each proposal."""
        events = self._bridge.event_store.replay(self.PROPOSAL_TOPIC)
        latest: dict[str, ProposalRecord] = {}
        for event in events:
            pid = event.payload.get("proposal_id")
            if pid:
                latest[pid] = cast(ProposalRecord, dict(event.payload))
        return list(latest.values())

    def _publish_proposal(self, record: ProposalRecord) -> None:
        self._bridge.event_store.publish(
            self.PROPOSAL_TOPIC,
            payload=dict(record),
            publisher="decision_state_machine",
            subscribers=[],
        )

    def _publish_decision(self, record: DecisionRecord) -> None:
        self._bridge.event_store.publish(
            self.DECISION_TOPIC,
            payload=dict(record),
            publisher="decision_state_machine",
            subscribers=[],
        )


__all__ = ["DecisionStateMachine", "ProposalState"]
