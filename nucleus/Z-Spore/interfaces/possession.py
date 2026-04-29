from __future__ import annotations

"""
---
Type: Interface
Status: Active
Layer: nucleus/interfaces
Summary: IPossession — Abstract contract for agent possession lifecycle management
Authority: nucleus/Z-Microkernel/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Possession ≡ Interface
# 内涵 ≝ {Possession, Lifecycle, Session}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, IPossessionManager)}
# 功能 ⊢ {Enter_Possession, Exit_Possession, Evict_Possession, Heartbeat}
# =============================================================================

import time
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import Any

from .node_identity import NodeIdentity
from .node_registration_view import NodeRegistrationView
from .possession_binding import CockpitSession, PossessionBinding

__all__ = [
    "PossessionState",
    "PossessionSession",
    "IPossessionManager",
]


class PossessionState(Enum):
    IDLE = "IDLE"  # No active possession
    POSSESSED = "POSSESSED"  # Active possession session
    EVICTED = "EVICTED"  # Forcibly terminated
    EXPIRED = "EXPIRED"  # TTL exceeded


@dataclass
class PossessionSession:
    """Represents a single active agent possession session.

    Attributes:
        session_id:      Unique identifier for this session.
        role_id:         The role identifier being possessed.
        soul_data:       Full soul YAML payload for context injection.
        state:           Current lifecycle state of the session.
        started_at:      UNIX timestamp when possession was entered.
        last_heartbeat:  UNIX timestamp of most recent heartbeat.
        ttl_seconds:     Maximum session lifetime in seconds (default 1 h).
    """

    session_id: str
    role_id: str
    soul_data: dict[str, Any]
    state: PossessionState = PossessionState.POSSESSED
    started_at: float = field(default_factory=time.time)
    last_heartbeat: float = field(default_factory=time.time)
    ttl_seconds: float = 3600.0  # 1 hour default

    @property
    def is_active(self) -> bool:
        """True if the session is in POSSESSED state."""
        return self.state == PossessionState.POSSESSED

    @property
    def is_expired(self) -> bool:
        """True if the session has exceeded its TTL."""
        return (time.time() - self.started_at) > self.ttl_seconds

    def role_context(self) -> dict[str, Any]:
        """Extract role context from soul_data for worker environment injection.

        Returns:
            A dict with ``role_id``, ``persona``, ``capabilities``, ``constraints``,
            ``soul_md``, ``level_system`` — safe to serialise as JSON and inject
            into worker environment variables (``BOS_ROLE_CONTEXT``).
        """

        def _filter_non_json(obj: Any) -> Any:
            """Filter out non-JSON-serializable objects"""
            if obj is None:
                return None
            if isinstance(obj, (str, int, float, bool)):
                return obj
            if isinstance(obj, dict):
                return {k: _filter_non_json(v) for k, v in obj.items() if v is not None}
            if isinstance(obj, (list, tuple)):
                return [_filter_non_json(item) for item in obj]
            # Convert dates/times to ISO string
            if hasattr(obj, "isoformat"):
                return obj.isoformat()
            # Convert anything else to string
            return str(obj)

        identity = self.soul_data.get("identity", {})
        cockpit_mode = bool(identity.get("cockpit_mode", False))
        node_id = identity.get("node_id", self.role_id)
        return {
            "role_id": self.role_id,
            "session_id": self.session_id,
            "node_id": node_id,
            "owner_id": identity.get("owner_id", identity.get("owner", "")),
            "parent_node_id": identity.get("parent_node_id", ""),
            "run_mode": "possession",
            "hive_id": _filter_non_json(
                identity.get("hive_id", identity.get("governance_scope", ""))
            ),
            "risk_tier": _filter_non_json(identity.get("risk_tier", "standard")),
            "governance_scope": _filter_non_json(identity.get("governance_scope", "")),
            "sovereignty_level": _filter_non_json(identity.get("sovereignty_level", "")),
            "cockpit_mode": _filter_non_json(cockpit_mode),
            "control_plane": "cockpit" if cockpit_mode else "passive",
            "controller_session_id": self.session_id if cockpit_mode else "",
            "controller_node_id": str(node_id) if cockpit_mode else "",
            "controlled_worker_ids": _filter_non_json(self.soul_data.get("_controlled_worker_ids", [])),
            "binding_mode": "exclusive-single-session",
            "session_kind": "cockpit" if cockpit_mode else "worker-bound",
            "persona": identity.get("persona", ""),
            "name": identity.get("name", ""),
            "avatar_type": identity.get("avatar_type", ""),
            "capabilities": _filter_non_json(
                identity.get("capabilities", self.soul_data.get("capabilities", []))
            ),
            "constraints": _filter_non_json(self.soul_data.get("constraints", [])),
            # docs/archive/root_cleanup_20260428/SOUL.md content for full identity
            "soul_md": self.soul_data.get("_soul_md", ""),
            "soul_path": self.soul_data.get("_soul_path", ""),
            # Level system
            "level_system": _filter_non_json(self.soul_data.get("level_system", {})),
            "xp_rules": _filter_non_json(self.soul_data.get("xp_rules", {})),
            # Personality
            "personality": _filter_non_json(self.soul_data.get("personality", {})),
            "permissions": _filter_non_json(self.soul_data.get("permissions", {})),
        }

    def to_node_identity(self) -> NodeIdentity:
        """Project the possession session into the shared node-identity surface."""
        identity = self.soul_data.get("identity", {})
        return NodeIdentity(
            node_id=str(identity.get("node_id", self.role_id)),
            role_id=self.role_id,
            owner_id=str(identity.get("owner_id", identity.get("owner", ""))),
            parent_node_id=str(identity.get("parent_node_id", "")),
            session_id=self.session_id,
            run_mode="possession",
            risk_tier=str(identity.get("risk_tier", "standard")),
            governance_scope=str(identity.get("governance_scope", "")),
            source_type="possession_session",
        )

    def to_possession_binding(self) -> PossessionBinding:
        """Project the current session into the normalized possession-binding surface."""
        role_context = self.role_context()
        common = {
            "session_id": self.session_id,
            "role_id": self.role_id,
            "owner_id": str(role_context.get("owner_id", "")),
            "parent_node_id": str(role_context.get("parent_node_id", "")),
            "hive_id": str(role_context.get("hive_id", "")),
            "governance_scope": str(role_context.get("governance_scope", "")),
            "sovereignty_level": str(role_context.get("sovereignty_level", "")),
            "cockpit_mode": bool(role_context.get("cockpit_mode", False)),
            "control_plane": str(role_context.get("control_plane", "passive")),
            "controller_session_id": str(role_context.get("controller_session_id", "")),
            "controller_node_id": str(role_context.get("controller_node_id", "")),
            "controlled_worker_ids": list(role_context.get("controlled_worker_ids", [])),
            "run_mode": "possession",
            "state": self.state.value,
            "binding_mode": str(role_context.get("binding_mode", "exclusive-single-session")),
            "session_kind": str(role_context.get("session_kind", "worker-bound")),
        }
        if common["cockpit_mode"]:
            return CockpitSession(**common)
        return PossessionBinding(**common)

    def to_node_registration_view(self) -> NodeRegistrationView:
        """Project the session into the normalized node-registration surface."""
        return NodeRegistrationView.from_runtime_projection(self.runtime_projection())

    def runtime_projection(self) -> dict[str, Any]:
        """Return a structured, JSON-safe runtime view of the active possession.

        This projection is the formal runtime surface for consumers that need
        current possession state without scraping process environment variables.
        """
        binding = self.to_possession_binding()
        return {
            "session_id": self.session_id,
            "role_id": self.role_id,
            "state": self.state.value,
            "is_active": self.is_active,
            "is_expired": self.is_expired,
            "started_at": self.started_at,
            "last_heartbeat": self.last_heartbeat,
            "ttl_seconds": self.ttl_seconds,
            "node_identity": self.to_node_identity().to_dict(),
            "role_context": self.role_context(),
            "hive_id": binding.hive_id,
            "governance_scope": binding.governance_scope,
            "sovereignty_level": binding.sovereignty_level,
            "control_plane": binding.control_plane,
            "controller_session_id": binding.controller_session_id,
            "controller_node_id": binding.controller_node_id,
            "workers": list(binding.controlled_worker_ids),
            "binding_mode": binding.binding_mode,
            "session_kind": binding.session_kind,
            "run_mode": binding.run_mode,
            "source_type": "possession_runtime_projection",
            "status": binding.state,
            "template_id": str(self.soul_data.get("_template_id", "")),
            "template_version": str(self.soul_data.get("_template_version", "")),
            "updated_at": self.last_heartbeat,
        }


class IPossessionManager(ABC):
    """Abstract contract for agent possession lifecycle management.

    Implementations MUST be thread-safe and enforce the single-possession
    invariant: only one active ``PossessionSession`` may exist per node at
    any given time.
    """

    @abstractmethod
    def enter_possession(self, soul_data: dict[str, Any]) -> PossessionSession:
        """Begin a new possession session from *soul_data*.

        Args:
            soul_data: Validated soul YAML payload.  MUST contain an
                ``"identity"`` key.

        Returns:
            A fresh :class:`PossessionSession` in ``POSSESSED`` state.

        Raises:
            PossessionError: If a session is already active (double-possession)
                or if ``soul_data`` is structurally invalid.
        """
        ...

    @abstractmethod
    def exit_possession(self, session_id: str) -> None:
        """Gracefully terminate an active possession session.

        Transitions the session from ``POSSESSED`` → ``IDLE`` and clears
        all environment variables that were set during
        :meth:`enter_possession`.

        Args:
            session_id: The ID returned by :meth:`enter_possession`.

        Raises:
            PossessionError: If *session_id* does not match the current
                active session.
        """
        ...

    @abstractmethod
    def evict_possession(self, session_id: str, reason: str) -> None:
        """Force-terminate a possession session.

        Unlike :meth:`exit_possession`, eviction transitions the session to
        ``EVICTED`` and is logged with the supplied *reason*.  Use this for
        security enforcement, resource reclamation, or administrative overrides.

        Args:
            session_id: The ID of the session to evict.
            reason:     Human-readable explanation recorded in the audit log.

        Raises:
            PossessionError: If *session_id* does not correspond to any
                known session.
        """
        ...

    @abstractmethod
    def get_current_session(self) -> PossessionSession | None:
        """Return the currently active session, or ``None`` if not possessed."""
        ...

    @abstractmethod
    def get_current_runtime_projection(self) -> dict[str, Any] | None:
        """Return the formal runtime projection for the active possession session."""
        ...

    @abstractmethod
    def heartbeat(self, session_id: str) -> None:
        """Refresh the ``last_heartbeat`` timestamp for *session_id*.

        Args:
            session_id: The ID of the session to update.

        Raises:
            PossessionError: If *session_id* does not match the active session.
        """
        ...

    @abstractmethod
    def is_possessed(self) -> bool:
        """Return ``True`` if a non-expired active session currently exists."""
        ...
