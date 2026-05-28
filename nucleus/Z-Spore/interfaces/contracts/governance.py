"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-GN01-01_differentiation_protocol.md
Layer: L3
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Governance ≡ Module
# 内涵 ≝ {Governance}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Governance)}
# 功能 ⊢ {Init_Governance, Execute_Governance, Validate_Governance}
# =============================================================================

"""
---
Type: Interface
Layer: L2
Domain: nucleus
Status: ACTIVE
Updated: 2026-03-31
Authority: 2
Keywords: [governance, adr, cognitive-loop, contract]
---
D-Governance API Contracts — authoritative signatures for governance organs.
"""


# ---------------------------------------------------------------------------
# ADR Status — valid string values for transition()
# ---------------------------------------------------------------------------

ADR_VALID_STATUSES = ["DRAFT", "REVIEW", "DECIDED", "ACCEPTED", "SUPERSEDED"]

ADR_TRANSITION_MAP: dict[str, list[str]] = {
    "DRAFT": ["REVIEW"],
    "REVIEW": ["DECIDED", "ACCEPTED", "DRAFT"],
    "DECIDED": ["SUPERSEDED", "REVIEW"],  # REVIEW = re-evaluation
    "ACCEPTED": ["SUPERSEDED", "REVIEW"],
    "SUPERSEDED": [],
}

# ---------------------------------------------------------------------------
# SQLiteADRStorage  (organs/D-Governance/adr_storage.py)
# ---------------------------------------------------------------------------
#
#   .create(title: str, context: str, author: str) -> ADRRecord
#   .get(adr_id: str) -> ADRRecord | None
#   .list(status: str | None = None) -> list[ADRRecord]
#   .transition(adr_id: str, new_status: str) -> ADRRecord
#   .search(query: str) -> list[ADRRecord]
#   .update(adr_id: str, **kwargs) -> ADRRecord
#
# ADRRecord fields:
#   {id, title, context, decision, status, author, created_at, updated_at}

# ---------------------------------------------------------------------------
# CognitiveLoop  (organs/D-Governance/cognitive_loop.py)
# ---------------------------------------------------------------------------
#
#   .run_iteration(context: dict) -> LoopIteration
#   .get_history(limit: int = 10) -> list[LoopIteration]
#
# LoopIteration fields:
#   {id, phase, inputs, outputs, started_at, completed_at, duration_ms}

# ---------------------------------------------------------------------------
# CommitteeFactory  (organs/D-Governance/committee.py)
# ---------------------------------------------------------------------------
#
# NOTE: class with classmethods — NOT .create()
#
#   CommitteeFactory.advisory_committee()  -> Committee
#   CommitteeFactory.product_committee()   -> Committee
#   CommitteeFactory.execution_committee() -> Committee
#   CommitteeFactory.for_domain(domain: str) -> Committee


class GovernanceContract:
    """
    Namespace sentinel — import this class to signal that a module depends on
    the D-Governance contract surface documented above.

    Not instantiated directly; serves as a documentation anchor and allows
    ``from nucleus.Z_Spore.interfaces.contracts import GovernanceContract`` to be used
    as a guard import in tests and type annotations.
    """

    #: Specification-only constants. ADR_VALID_STATUSES and ADR_TRANSITION_MAP
    #: are NOT currently enforced by SQLiteADRStorage.transition(); they serve
    #: as living documentation for the allowed ADR state machine. Consumers
    #: should validate transitions against these constants before calling
    #: .transition() to ensure forward-compatibility with future enforcement.
    VALID_STATUSES: list[str] = ADR_VALID_STATUSES
    TRANSITION_MAP: dict[str, list[str]] = ADR_TRANSITION_MAP
