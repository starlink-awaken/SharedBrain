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

__all__ = [
    "PossessionState",
    "PossessionSession",
    "IPossessionManager",
]


class PossessionState(Enum):
    IDLE = "IDLE"           # No active possession
    POSSESSED = "POSSESSED" # Active possession session
    EVICTED = "EVICTED"     # Forcibly terminated
    EXPIRED = "EXPIRED"     # TTL exceeded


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
            A dict with ``role_id``, ``persona``, ``capabilities``, and
            ``constraints`` — safe to serialise as JSON and inject into worker
            environment variables (``BOS_ROLE_CONTEXT``).
        """
        identity = self.soul_data.get("identity", {})
        return {
            "role_id": self.role_id,
            "persona": identity.get("persona", ""),
            "capabilities": identity.get("capabilities", []),
            "constraints": self.soul_data.get("constraints", []),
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
