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

"""Collaboration protocol and collective mind."""

from .collab_protocol import (
    ADRRecord,
    ChecklistItem,
    CollabArtifact,
    CollabProtocolRegistry,
    GateReviewProtocol,
    PhaseGateReview,
    PhaseHandoffProtocol,
    PhaseRetrospective,
    PrincipleExtractionProtocol,
    ProtocolStatus,
    ProtocolType,
    RetrospectiveProtocol,
    WorkstreamHandshakeProtocol,
)
from .collective_mind import (
    ConsensusMode,
    DeliberationOutcome,
    DeliberationSession,
    EmergentInsight,
    EmergentIntelligence,
    FederatedLearning,
    FederatedRound,
    MultiTwinDeliberation,
    Proposal,
    SessionStatus,
    Vote,
    VoteType,
)

__all__ = [
    "CollabProtocolRegistry",
    "CollabArtifact",
    "ADRRecord",
    "GateReviewProtocol",
    "RetrospectiveProtocol",
    "PhaseGateReview",
    "PhaseRetrospective",
    "PhaseHandoffProtocol",
    "WorkstreamHandshakeProtocol",
    "PrincipleExtractionProtocol",
    "ChecklistItem",
    "ProtocolStatus",
    "ProtocolType",
    "EmergentIntelligence",
    "EmergentInsight",
    "FederatedRound",
    "FederatedLearning",
    "MultiTwinDeliberation",
    "Proposal",
    "SessionStatus",
    "Vote",
    "VoteType",
    "DeliberationOutcome",
    "DeliberationSession",
    "ConsensusMode",
]
