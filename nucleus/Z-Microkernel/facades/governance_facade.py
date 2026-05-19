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
# Governance Facade ≡ Module
# 内涵 ≝ {Governance, Facade}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, GovernanceFacade)}
# 功能 ⊢ {Governance_Facade, Init_Governance, Validate_Facade}
# =============================================================================

"""
---
Type: Infrastructure
Layer: L1
Domain: Z-Microkernel
Status: ACTIVE
Version: 1.0.0
Summary: Governance facade for L2 organs
---

Provides a clean interface for Organs to access governance services
without directly importing from nucleus.Z_Core.L2_Law.
"""


import logging
from dataclasses import dataclass
from enum import Enum, auto
from typing import Any, ClassVar, Protocol, runtime_checkable

logger = logging.getLogger(__name__)


class DecisionStatus(Enum):
    """Decision status enumeration."""
    PENDING = auto()
    APPROVED = auto()
    REJECTED = auto()
    EXPIRED = auto()


@dataclass
class DecisionResult:
    """Result of a governance decision."""
    decision_id: str
    status: DecisionStatus
    metadata: dict[str, Any]


@dataclass
class PermissionCheck:
    """Permission check result."""
    actor: str
    action: str
    resource: str
    allowed: bool


@runtime_checkable
class IConsensusMechanism(Protocol):
    """Protocol for consensus mechanisms."""

    async def propose(self, proposal: dict[str, Any]) -> DecisionResult:
        """Propose a decision."""
        ...

    async def vote(self, decision_id: str, voter: str, choice: bool) -> DecisionResult:
        """Cast a vote."""
        ...


@runtime_checkable
class IPermissionChecker(Protocol):
    """Protocol for permission checking."""

    def check(self, actor: str, action: str, resource: str) -> bool:
        """Check if action is permitted."""
        ...


@runtime_checkable
class IDecisionAuditor(Protocol):
    """Protocol for decision auditing."""

    async def record(self, decision_id: str, event: str, metadata: dict[str, Any]) -> None:
        """Record an audit event."""
        ...

    async def get_trail(self, decision_id: str) -> list[dict[str, Any]]:
        """Get audit trail for a decision."""
        ...


class GovernanceFacade:
    """Facade for governance services.

    This facade provides governance functionality for Organs (L2) without
    requiring direct imports from nucleus.Z_Core.L2_Law.
    """

    _instance: ClassVar[GovernanceFacade | None] = None

    def __new__(cls) -> GovernanceFacade:
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self) -> None:
        # Use getattr to avoid mypy issues with instance variables
        initialized: bool = getattr(self, '_initialized', False)
        if initialized:
            return

        self._consensus_engine: Any | None = None
        self._permission_checker: Any | None = None
        self._auditor: Any | None = None
        self._initialized: bool = True

    def _get_consensus_engine(self) -> Any:
        """Lazy load consensus engine."""
        if self._consensus_engine is None:
            try:
                # Import and type as Any since module may not have these attributes
                from nucleus.Z_Core.L2_Law import governance_contracts
                ConsensusEngine: Any = getattr(governance_contracts, 'ConsensusEngine', None)
                if ConsensusEngine is not None:
                    self._consensus_engine = ConsensusEngine()
                else:
                    logger.warning("ConsensusEngine not available, using fallback")
                    self._consensus_engine = None
            except ImportError:
                logger.warning("ConsensusEngine not available, using fallback")
                self._consensus_engine = None
        return self._consensus_engine

    def _get_permission_checker(self) -> Any:
        """Lazy load permission checker."""
        if self._permission_checker is None:
            try:
                from nucleus.Z_Core.L2_Law import permission_model
                PermissionChecker: Any = getattr(permission_model, 'PermissionChecker', None)
                if PermissionChecker is not None:
                    self._permission_checker = PermissionChecker()
                else:
                    logger.warning("PermissionChecker not available, using fallback")
                    self._permission_checker = None
            except ImportError:
                logger.warning("PermissionChecker not available, using fallback")
                self._permission_checker = None
        return self._permission_checker

    def _get_auditor(self) -> Any:
        """Lazy load auditor."""
        if self._auditor is None:
            try:
                from nucleus.Z_Core.L2_Law import governance_contracts
                DecisionAuditor: Any = getattr(governance_contracts, 'DecisionAuditor', None)
                if DecisionAuditor is not None:
                    self._auditor = DecisionAuditor()
                else:
                    logger.warning("DecisionAuditor not available, using fallback")
                    self._auditor = None
            except ImportError:
                logger.warning("DecisionAuditor not available, using fallback")
                self._auditor = None
        return self._auditor

    async def check_permission(
        self,
        actor: str,
        action: str,
        resource: str
    ) -> PermissionCheck:
        """Check if an action is permitted.

        Args:
            actor: The actor requesting permission
            action: The action being requested
            resource: The resource being accessed

        Returns:
            PermissionCheck result
        """
        checker = self._get_permission_checker()

        if checker is not None:
            try:
                allowed = checker.check(actor, action, resource)
                return PermissionCheck(
                    actor=actor,
                    action=action,
                    resource=resource,
                    allowed=allowed
                )
            except (AttributeError, RuntimeError, ValueError) as e:
                logger.debug("Permission check failed: %s", str(e))

        # Fallback: deny by default
        return PermissionCheck(
            actor=actor,
            action=action,
            resource=resource,
            allowed=False
        )

    async def submit_decision(
        self,
        decision_type: str,
        payload: dict[str, Any],
        timeout_ms: int = 5000
    ) -> DecisionResult:
        """Submit a decision for governance processing.

        Args:
            decision_type: Type of decision
            payload: Decision payload
            timeout_ms: Timeout in milliseconds

        Returns:
            DecisionResult
        """
        engine = self._get_consensus_engine()

        if engine is not None:
            try:
                result = await engine.propose({
                    "type": decision_type,
                    "payload": payload,
                    "timeout_ms": timeout_ms
                })
                return DecisionResult(
                    decision_id=result.id,
                    status=DecisionStatus(result.status),
                    metadata=result.metadata
                )
            except (AttributeError, RuntimeError, TimeoutError) as e:
                logger.warning(
                    "Decision submission failed, returning rejected fallback: %s",
                    str(e),
                )

        # Fallback: explicit non-success
        import uuid
        return DecisionResult(
            decision_id=str(uuid.uuid4()),
            status=DecisionStatus.REJECTED,
            metadata={
                "fallback": True,
                "reason": "governance_unavailable",
                "decision_type": decision_type,
            },
        )

    async def audit_decision(self, decision_id: str) -> list[dict[str, Any]]:
        """Get audit trail for a decision.

        Args:
            decision_id: The decision ID

        Returns:
            List of audit events
        """
        auditor = self._get_auditor()

        if auditor is not None:
            try:
                trail: list[dict[str, Any]] = await auditor.get_trail(decision_id)
                return trail
            except (AttributeError, RuntimeError) as e:
                logger.warning(
                    "Audit retrieval failed, returning fallback event: %s",
                    str(e),
                )

        return [{
            "decision_id": decision_id,
            "event": "audit_unavailable",
            "fallback": True,
            "reason": "governance_unavailable",
        }]

    def get_policy_engine(self) -> Any | None:
        """Get policy engine if available.

        Returns:
            Policy engine instance or None
        """
        try:
            from nucleus.Z_Core.L2_Law import governance_contracts
            PolicyEngine: Any = getattr(governance_contracts, 'PolicyEngine', None)
            if PolicyEngine is not None:
                return PolicyEngine()
            else:
                logger.warning("PolicyEngine not available")
                return None
        except ImportError:
            logger.warning("PolicyEngine not available")
            return None


def get_governance_facade() -> GovernanceFacade:
    """Get the GovernanceFacade singleton instance."""
    return GovernanceFacade()
