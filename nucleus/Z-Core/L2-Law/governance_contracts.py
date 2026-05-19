from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-LG01-01_meta_rules.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Governance Contracts ≡ Module
# 内涵 ≝ {Governance, Contracts}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, GovernanceContracts)}
# 功能 ⊢ {Governance_Contracts, Init_Governance, Validate_Contracts}
# =============================================================================

# ---
# domain: Z-Core
# layer: law
# status: active
# ---

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class DecisionStatus(Enum):
    """Possible outcomes of a governance decision."""

    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    ESCALATED = "escalated"


@dataclass
class DecisionRequest:
    """A request submitted to a governance decision pipeline."""

    request_id: str
    request_type: str
    payload: dict[str, Any]
    requester: str
    priority: int = 0


@dataclass
class DecisionResult:
    """The outcome of a governance decision."""

    request_id: str
    status: DecisionStatus
    reason: str = ""
    decided_by: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)


class IPolicyEngine(ABC):
    """Abstract interface for policy evaluation engines.

    Organs in D-Governance MUST implement this contract when providing
    policy-based decision making.
    """

    @abstractmethod
    def register_policy(self, policy_id: str, rules: dict[str, Any]) -> bool:
        """Register a new policy with the engine. Returns True on success."""
        ...

    @abstractmethod
    def evaluate(self, context: dict[str, Any]) -> bool:
        """Evaluate the given context against all active policies."""
        ...

    @abstractmethod
    def list_policies(self) -> list[str]:
        """Return IDs of all registered policies."""
        ...


class IDecisionAuditor(ABC):
    """Abstract interface for recording and querying governance decisions.

    Every decision pipeline MUST route results through an auditor that
    implements this contract.
    """

    @abstractmethod
    def record_decision(self, result: DecisionResult) -> str:
        """Persist a decision result. Returns the audit record ID."""
        ...

    @abstractmethod
    def query_decisions(
        self, filters: dict[str, Any]
    ) -> list[DecisionResult]:
        """Query stored decisions matching the given filters."""
        ...

    @abstractmethod
    def get_decision(self, decision_id: str) -> DecisionResult | None:
        """Retrieve a single decision by its ID, or None if not found."""
        ...


class IConsensusMechanism(ABC):
    """Abstract interface for consensus/voting mechanisms.

    Any voting system (majority, supermajority, weighted, etc.) MUST
    implement this contract.
    """

    @abstractmethod
    def submit_vote(
        self,
        proposal_id: str,
        voter: str,
        vote: bool,
        reason: str = "",
    ) -> None:
        """Record a vote on a proposal."""
        ...

    @abstractmethod
    def tally(self, proposal_id: str) -> DecisionResult:
        """Tally votes for a proposal and return the decision."""
        ...

    @abstractmethod
    def get_quorum_threshold(self) -> float:
        """Return the minimum participation ratio required for quorum."""
        ...
