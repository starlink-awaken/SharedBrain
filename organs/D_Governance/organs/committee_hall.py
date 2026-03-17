from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Owner: "@Builder"
Layer: L3
Summary: CommitteeHall — The sovereign deliberation hub for multi-agent governance and RFC management.
---
"""

import time
import uuid
from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any, Dict, List, Optional

from .committee import Committee, CommitteeRole, DecisionAuthority, RoleType

# ─────────────────────────────────────────────────────────────────────────────
# RFC Protocol
# ─────────────────────────────────────────────────────────────────────────────

class RFCStatus(StrEnum):
    DRAFT = "draft"
    DELIBERATING = "deliberating"
    APPROVED = "approved"
    REJECTED = "rejected"
    IMPLEMENTED = "implemented"
    CANCELLED = "cancelled"

@dataclass
class RFC:
    """Request for Change (RFC) — The standard protocol for system evolution proposals."""
    title: str
    description: str
    proposer: str  # Role name
    domain: str = "general"
    impact_level: str = "low"  # low, medium, high, critical
    rfc_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    status: RFCStatus = RFCStatus.DRAFT
    created_at: float = field(default_factory=time.time)
    metadata: Dict[str, Any] = field(default_factory=dict)
    votes: Dict[str, str] = field(default_factory=dict)  # role_name -> vote (approve/reject/abstain)
    perspectives: Dict[str, str] = field(default_factory=dict)  # role_name -> comment

# ─────────────────────────────────────────────────────────────────────────────
# CommitteeHall
# ─────────────────────────────────────────────────────────────────────────────

class CommitteeHall:
    """The central hub for multi-agent deliberation and RFC management."""

    def __init__(self):
        # Create the sovereign committee with core LLM mirrors
        self._committee = Committee(
            name="Sovereign Evolution Committee",
            purpose="Govern the self-evolution and structural integrity of SharedBrain B-OS",
            domain="governance"
        )
        self._init_sovereign_roles()
        self._rfcs: Dict[str, RFC] = {}

    def _init_sovereign_roles(self):
        """Initialise the trinity of sovereign roles: @Builder, @Devil, @Sage."""
        
        # @Builder — Focus on Engineering & MVP
        self._committee.add_role(CommitteeRole(
            name="@Builder",
            archetype="CTO",
            role_type=RoleType.TECH_LEAD,
            responsibilities=[
                "Engineering feasibility assessment",
                "MVP definition and implementation path",
                "Technical debt vs speed trade-offs"
            ],
            decision_weight=1.0,
            authority=DecisionAuthority.CONSENSUS,
            agent_prompt_hint="You are @Builder. You prioritize 'How' and 'MVP'. Focus on practical implementation."
        ))

        # @Devil — Focus on Risk & Anti-fragility
        self._committee.add_role(CommitteeRole(
            name="@Devil",
            archetype="QA",
            role_type=RoleType.DEVIL_ADVOCATE,
            responsibilities=[
                "Edge case identification",
                "Security and stability risk assessment",
                "Challenging underlying assumptions"
            ],
            decision_weight=1.0,
            authority=DecisionAuthority.CONSENSUS,
            agent_prompt_hint="You are @Devil. You prioritize 'Risk' and 'ROI'. Focus on what could go wrong."
        ))

        # @Sage — Focus on Context & Essence
        self._committee.add_role(CommitteeRole(
            name="@Sage",
            archetype="Architect",
            role_type=RoleType.CTO,
            responsibilities=[
                "Architectural alignment with SOUL.md",
                "Long-term system consistency",
                "Holistic impact analysis"
            ],
            decision_weight=1.2,
            authority=DecisionAuthority.CONSENSUS,
            agent_prompt_hint="You are @Sage. You prioritize 'Context' and 'Essence'. Focus on the 'Why' and the 'Soul'."
        ))

    def get_role_names(self) -> List[str]:
        """Return the names of all registered sovereign roles."""
        return self._committee.role_names()

    def submit_rfc(self, rfc: RFC) -> str:
        """Submit a new RFC to the hall."""
        self._rfcs[rfc.rfc_id] = rfc
        return rfc.rfc_id

    def get_rfc(self, rfc_id: str) -> Optional[RFC]:
        """Retrieve an RFC by its unique ID."""
        return self._rfcs.get(rfc_id)

    def start_deliberation(self, rfc_id: str):
        """Transition an RFC from DRAFT to DELIBERATING status."""
        rfc = self.get_rfc(rfc_id)
        if rfc:
            rfc.status = RFCStatus.DELIBERATING
