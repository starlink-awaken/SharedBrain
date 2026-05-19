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
# Mutation Proposal Engine ≡ Engine
# 内涵 ≝ {Mutation, Proposal, Engine}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, MutationProposalEngine)}
# 功能 ⊢ {Mutation_Proposal, Proposal_Engine, Engine_Init}
# =============================================================================

# ---
# domain: D-Genesis
# layer: organ
# status: active
# ---

import logging
import uuid
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except ImportError:
    class BaseMembrane:
        metadata_path = ""
        def __init__(self) -> None: pass
        def get_status(self) -> dict[str, str]: return {"status": "active"}
        def health_check(self) -> bool: return True


class MutationType(Enum):
    ADDITIVE = "additive"
    SUBTRACTIVE = "subtractive"
    TRANSFORMATIVE = "transformative"
    STRUCTURAL = "structural"


@dataclass
class MutationProposal:
    proposal_id: str
    mutation_type: MutationType
    target: str
    description: str
    expected_impact: float = 0.0
    risk_level: str = "low"
    status: str = "proposed"
    reject_reason: str = ""


class MutationProposalEngine(BaseMembrane):
    """Engine for proposing, evaluating, and executing system mutations."""

    def __init__(self) -> None:
        super().__init__()
        self._proposals: dict[str, MutationProposal] = {}

    def propose(
        self,
        mutation_type: MutationType,
        target: str,
        description: str,
        expected_impact: float = 0.0,
        risk_level: str = "low",
    ) -> MutationProposal:
        proposal_id = uuid.uuid4().hex[:12]
        proposal = MutationProposal(
            proposal_id=proposal_id,
            mutation_type=mutation_type,
            target=target,
            description=description,
            expected_impact=expected_impact,
            risk_level=risk_level,
        )
        self._proposals[proposal_id] = proposal
        logger.info("Proposed mutation %s on %s", proposal_id, target)
        return proposal

    def evaluate(self, proposal_id: str) -> dict:
        proposal = self._proposals.get(proposal_id)
        if proposal is None:
            raise KeyError(f"Proposal {proposal_id} not found")
        risk_score = {"low": 0.2, "medium": 0.5, "high": 0.8, "critical": 1.0}.get(
            proposal.risk_level, 0.5
        )
        feasibility = max(0.0, 1.0 - risk_score * 0.5)
        return {
            "proposal_id": proposal_id,
            "risk_score": risk_score,
            "feasibility": feasibility,
            "recommendation": "approve" if feasibility >= 0.5 else "reject",
        }

    def approve(self, proposal_id: str) -> MutationProposal:
        proposal = self._proposals.get(proposal_id)
        if proposal is None:
            raise KeyError(f"Proposal {proposal_id} not found")
        if proposal.status != "proposed":
            raise ValueError(f"Cannot approve proposal in status '{proposal.status}'")
        proposal.status = "approved"
        logger.info("Approved mutation %s", proposal_id)
        return proposal

    def reject(self, proposal_id: str, reason: str) -> MutationProposal:
        proposal = self._proposals.get(proposal_id)
        if proposal is None:
            raise KeyError(f"Proposal {proposal_id} not found")
        if proposal.status != "proposed":
            raise ValueError(f"Cannot reject proposal in status '{proposal.status}'")
        proposal.status = "rejected"
        proposal.reject_reason = reason
        logger.info("Rejected mutation %s: %s", proposal_id, reason)
        return proposal

    def execute(self, proposal_id: str) -> dict:
        proposal = self._proposals.get(proposal_id)
        if proposal is None:
            raise KeyError(f"Proposal {proposal_id} not found")
        if proposal.status != "approved":
            raise ValueError(f"Cannot execute proposal in status '{proposal.status}'")
        proposal.status = "executed"
        logger.info("Executed mutation %s", proposal_id)
        return {"proposal_id": proposal_id, "status": "executed", "target": proposal.target}

    def get_proposal(self, proposal_id: str) -> MutationProposal | None:
        return self._proposals.get(proposal_id)

    def list_proposals(self, status: str | None = None) -> list[MutationProposal]:
        proposals = list(self._proposals.values())
        if status is not None:
            proposals = [p for p in proposals if p.status == status]
        return proposals

    def get_history(self, target: str) -> list[MutationProposal]:
        return [p for p in self._proposals.values() if p.target == target]
