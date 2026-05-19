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
# Mutation Registry ≡ Module
# 内涵 ≝ {Mutation, Registry}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, MutationRegistry)}
# 功能 ⊢ {Mutation_Registry, Init_Mutation, Validate_Registry}
# =============================================================================

# ---
# domain: Z-Genesis
# layer: genesis
# status: active
# ---

import time
import uuid
from dataclasses import dataclass, field
from enum import Enum


class MutationStatus(Enum):
    PROPOSED = "proposed"
    UNDER_REVIEW = "under_review"
    APPROVED = "approved"
    REJECTED = "rejected"
    APPLIED = "applied"
    ROLLED_BACK = "rolled_back"


_VALID_TRANSITIONS: dict[MutationStatus, set[MutationStatus]] = {
    MutationStatus.PROPOSED: {MutationStatus.UNDER_REVIEW, MutationStatus.REJECTED},
    MutationStatus.UNDER_REVIEW: {MutationStatus.APPROVED, MutationStatus.REJECTED},
    MutationStatus.APPROVED: {MutationStatus.APPLIED, MutationStatus.REJECTED},
    MutationStatus.APPLIED: {MutationStatus.ROLLED_BACK},
}


@dataclass
class MutationProposal:
    proposal_id: str
    target: str
    description: str
    status: MutationStatus = MutationStatus.PROPOSED
    confidence: float = 0.0
    created_at: float = field(default_factory=time.time)
    reviewed_at: float | None = None
    applied_at: float | None = None
    metadata: dict = field(default_factory=dict)


class MutationRegistry:
    """Registry tracking all evolution mutation proposals."""

    def __init__(self) -> None:
        self._proposals: dict[str, MutationProposal] = {}

    def propose(
        self,
        target: str,
        description: str,
        confidence: float = 0.0,
        metadata: dict | None = None,
    ) -> MutationProposal:
        proposal = MutationProposal(
            proposal_id=uuid.uuid4().hex[:12],
            target=target,
            description=description,
            confidence=confidence,
            metadata=metadata or {},
        )
        self._proposals[proposal.proposal_id] = proposal
        return proposal

    def transition(
        self, proposal_id: str, new_status: MutationStatus
    ) -> MutationProposal:
        proposal = self._proposals.get(proposal_id)
        if proposal is None:
            raise KeyError(f"Proposal {proposal_id} not found")

        allowed = _VALID_TRANSITIONS.get(proposal.status, set())
        if new_status not in allowed:
            raise ValueError(
                f"Cannot transition from {proposal.status.value} to {new_status.value}"
            )

        proposal.status = new_status
        if new_status == MutationStatus.UNDER_REVIEW:
            proposal.reviewed_at = time.time()
        elif new_status == MutationStatus.APPLIED:
            proposal.applied_at = time.time()
        return proposal

    def get(self, proposal_id: str) -> MutationProposal | None:
        return self._proposals.get(proposal_id)

    def list_by_status(
        self, status: MutationStatus | None = None
    ) -> list[MutationProposal]:
        proposals = list(self._proposals.values())
        if status is not None:
            proposals = [p for p in proposals if p.status == status]
        return sorted(proposals, key=lambda p: p.created_at, reverse=True)

    def get_stats(self) -> dict[str, int]:
        stats: dict[str, int] = {s.value: 0 for s in MutationStatus}
        for p in self._proposals.values():
            stats[p.status.value] += 1
        return stats
