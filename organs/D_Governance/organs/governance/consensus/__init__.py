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
#   Init   ≡ Module
# 内涵 ≝ {, , Init, , }
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Init)}
# 功能 ⊢ {Init_  Init  , Execute_  Init  , Validate_  Init  }
# =============================================================================

"""Consensus mechanism, committee, and committee hall."""

from .ai_assisted_committee import AIAssistedCommittee, ProposalAnalysis, VoteRecommendation
from .committee import (
    Committee,
    CommitteeCharter,
    CommitteeFactory,
    CommitteeRole,
    DecisionAuthority,
    DeliberationItem,
    DeliberationResult,
    RoleType,
)
from .committee_hall import RFC, CommitteeHall, DecisionMode, RFCStatus
from .consensus_mechanism import (
    ConsensusMechanism,
    DecisionResult,
    DecisionStatus,
    VoteTally,
)

__all__ = [
    "ConsensusMechanism",
    "DecisionStatus",
    "DecisionResult",
    "VoteTally",
    "Committee",
    "CommitteeCharter",
    "CommitteeFactory",
    "CommitteeRole",
    "DeliberationItem",
    "DeliberationResult",
    "DecisionAuthority",
    "RoleType",
    "CommitteeHall",
    "RFC",
    "RFCStatus",
    "DecisionMode",
    "AIAssistedCommittee",
    "ProposalAnalysis",
    "VoteRecommendation",
]
