from __future__ import annotations

"""
---
Type: Interface
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: nucleus/interfaces
Summary: "Lineage governance contract - auditable lineage records and safe freeze/downgrade/reclaim actions."
Authority: docs/20-architecture/protocols/lineage-governance-contract.md
Tags:
  - lineage
  - governance
  - sovereignty
  - freeze
  - reclaim
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Lineage Governance ≡ Module
# 内涵 ≝ {Lineage, Governance}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, LineageGovernance)}
# 功能 ⊢ {Lineage_Governance, Init_Lineage, Validate_Governance}
# =============================================================================



from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from enum import StrEnum
from typing import Any

from nucleus.interfaces.node_identity import NodeIdentity


class GovernanceStatus(StrEnum):
    """Stable governance states for a managed hive node."""

    ACTIVE = "ACTIVE"
    FROZEN = "FROZEN"
    DEGRADED = "DEGRADED"
    RECLAIMED = "RECLAIMED"


class GovernanceAction(StrEnum):
    """Governance actions supported by the first compatibility contract."""

    FREEZE = "FREEZE"
    DOWNGRADE = "DOWNGRADE"
    RECLAIM = "RECLAIM"
    RESTORE = "RESTORE"


class InvalidGovernanceTransition(RuntimeError):
    """Raised when a governance action is not valid for the current status."""


_ALLOWED_TRANSITIONS: dict[GovernanceStatus, dict[GovernanceAction, GovernanceStatus]] = {
    GovernanceStatus.ACTIVE: {
        GovernanceAction.FREEZE: GovernanceStatus.FROZEN,
        GovernanceAction.DOWNGRADE: GovernanceStatus.DEGRADED,
        GovernanceAction.RECLAIM: GovernanceStatus.RECLAIMED,
    },
    GovernanceStatus.FROZEN: {
        GovernanceAction.DOWNGRADE: GovernanceStatus.DEGRADED,
        GovernanceAction.RECLAIM: GovernanceStatus.RECLAIMED,
        GovernanceAction.RESTORE: GovernanceStatus.ACTIVE,
    },
    GovernanceStatus.DEGRADED: {
        GovernanceAction.FREEZE: GovernanceStatus.FROZEN,
        GovernanceAction.RECLAIM: GovernanceStatus.RECLAIMED,
        GovernanceAction.RESTORE: GovernanceStatus.ACTIVE,
    },
    GovernanceStatus.RECLAIMED: {},
}


def _utc_now() -> str:
    """Return an ISO timestamp suitable for audit trails."""
    return datetime.now(UTC).isoformat()


@dataclass
class GovernanceEvent:
    """A single auditable governance action."""

    action: GovernanceAction
    actor_id: str
    reason: str
    previous_status: GovernanceStatus
    current_status: GovernanceStatus
    occurred_at: str = field(default_factory=_utc_now)

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-serialisable mapping."""
        return asdict(self)


@dataclass
class GovernanceState:
    """Current governance state plus audit history."""

    status: GovernanceStatus = GovernanceStatus.ACTIVE
    history: list[GovernanceEvent] = field(default_factory=list)

    @property
    def is_terminal(self) -> bool:
        """Return whether the current state is terminal."""
        return self.status is GovernanceStatus.RECLAIMED

    def apply_action(
        self,
        action: GovernanceAction,
        *,
        actor_id: str,
        reason: str,
        occurred_at: str | None = None,
    ) -> GovernanceEvent:
        """Apply a governance action and append an audit event."""
        transition_map = _ALLOWED_TRANSITIONS[self.status]
        if action not in transition_map:
            raise InvalidGovernanceTransition(
                f"Cannot apply {action} while node is {self.status}"
            )

        previous_status = self.status
        current_status = transition_map[action]
        event = GovernanceEvent(
            action=action,
            actor_id=actor_id,
            reason=reason,
            previous_status=previous_status,
            current_status=current_status,
            occurred_at=occurred_at or _utc_now(),
        )
        self.status = current_status
        self.history.append(event)
        return event

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-serialisable mapping."""
        return {
            "status": self.status,
            "history": [event.to_dict() for event in self.history],
        }


@dataclass
class LineageRecord:
    """Auditable lineage record for a governable node."""

    node_id: str
    role_id: str
    owner_id: str = ""
    parent_node_id: str = ""
    hive_id: str = ""
    template_id: str = ""
    template_version: str = "1.0.0"
    created_by: str = ""
    created_at: str = field(default_factory=_utc_now)
    source_type: str = ""
    governance_scope: str = ""
    risk_tier: str = "standard"
    lineage_path: list[str] = field(default_factory=list)
    governance: GovernanceState = field(default_factory=GovernanceState)

    @classmethod
    def from_node_identity(
        cls,
        identity: NodeIdentity,
        *,
        template_id: str,
        created_by: str,
        template_version: str = "1.0.0",
        hive_id: str = "",
        created_at: str | None = None,
    ) -> LineageRecord:
        """Project a shared node identity into a lineage record."""
        lineage_path = [identity.node_id]
        if identity.parent_node_id:
            lineage_path.insert(0, identity.parent_node_id)

        return cls(
            node_id=identity.node_id,
            role_id=identity.role_id,
            owner_id=identity.owner_id,
            parent_node_id=identity.parent_node_id,
            hive_id=hive_id,
            template_id=template_id,
            template_version=template_version,
            created_by=created_by,
            created_at=created_at or _utc_now(),
            source_type=identity.source_type,
            governance_scope=identity.governance_scope,
            risk_tier=identity.risk_tier,
            lineage_path=lineage_path,
        )

    def record_action(
        self,
        action: GovernanceAction,
        *,
        actor_id: str,
        reason: str,
        occurred_at: str | None = None,
    ) -> GovernanceEvent:
        """Apply and record a governance action."""
        return self.governance.apply_action(
            action,
            actor_id=actor_id,
            reason=reason,
            occurred_at=occurred_at,
        )

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-serialisable mapping."""
        payload = asdict(self)
        payload["governance"] = self.governance.to_dict()
        return payload
