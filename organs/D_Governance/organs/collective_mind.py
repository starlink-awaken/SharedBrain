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
# Collective Mind ≡ Module
# 内涵 ≝ {Collective, Mind}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, CollectiveMind)}
# 功能 ⊢ {Collective_Mind, Init_Collective, Validate_Mind}
# =============================================================================

# ---
# domain: D-Governance
# layer: organ
# status: active
# ---

"""Compatibility facade for the migrated D-Governance collective mind surface."""

from importlib import import_module
from typing import TYPE_CHECKING

_TARGET_MODULE = "organs.D_Governance.organs.governance.collaboration.collective_mind"
_PRIVATE_EXPORTS: set[str] = set()

if TYPE_CHECKING:
    from organs.D_Governance.organs.governance.collaboration.collective_mind import (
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
    "ConsensusMode",
    "DeliberationOutcome",
    "DeliberationSession",
    "EmergentInsight",
    "EmergentIntelligence",
    "FederatedLearning",
    "FederatedRound",
    "MultiTwinDeliberation",
    "Proposal",
    "SessionStatus",
    "Vote",
    "VoteType",
]


def __getattr__(name: str) -> object:
    if name in _PRIVATE_EXPORTS or not name.startswith("_"):
        return getattr(import_module(_TARGET_MODULE), name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def __dir__() -> list[str]:
    return sorted(set(globals()) | set(__all__))
