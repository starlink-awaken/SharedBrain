"""
---
Type: Organ
Status: ACTIVE
Version: 0.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: "[!!] AUTO_ADDED_METADATA"
Summary: 'Auto-added metadata for organs/D-Immunity/organs/_witness_mixin.py'
Tags:
- auto-metadata
Authority: organs/D-Immunity/AGENTS.md
---
"""

from __future__ import annotations

import logging
import time
import uuid
from typing import Any

from .ils_types import Event, EventType

try:
    from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
except (ImportError, ModuleNotFoundError):
    BaseMembrane = object  # type: ignore[misc,assignment]

"""
Type: Infrastructure
Status: ACTIVE
Version: 0.0.0
Owner: '@Sisyphus'
Layer: L0-L2
Constraint: "[!!] AUTO_ADDED_METADATA"
Summary: 'Auto-added metadata for nucleus/Z-Microkernel/organs/_witness_mixin.py'
Tags:
- auto-metadata

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Microkernel_Component ≡ System_Bus
# 内涵 ≝ {Routing, Scheduling, Communication}
# 外延 ≝ {m | m ∈ Z-Microkernel ∧ orchestrates(m, Communication)}
# 功能 ⊢ {RouteMessages, ScheduleTasks, ManageBus}
# =============================================================================
"""

# duplicated from __future__ import annotations removed

_log = logging.getLogger(__name__)


class WitnessMixin(BaseMembrane):
    """
    WITNESS pillar mixin: audit trail and event recording.
    """

    # Attribute stubs for static type checkers and mixin consumers.
    # These are populated by the integrating class at runtime.
    event_logger: Any | None = None
    _event_cache: list[Event] = []

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _make_event(
        self,
        event_type: EventType,
        actor: str,
        action: str,
        target: str,
        status: str,
        details: dict[str, Any] | None = None,
    ) -> Event:
        """Construct a new :class:`Event` with a fresh UUID and current timestamp."""
        return Event(
            id=str(uuid.uuid4()),
            event_type=event_type,
            actor=actor,
            action=action,
            target=target,
            status=status,
            details=details or {},
            timestamp=time.time(),
        )

    def _log_event(
        self,
        event_type: EventType,
        actor: str,
        action: str,
        target: str,
        status: str,
        details: dict[str, Any] | None = None,
    ) -> None:
        """
        Create an audit event and route it to:
          1. ``self.event_logger.log()`` if the logger is present.
          2. ``self._event_cache`` if the cache list is present.
        """
        event = self._make_event(event_type, actor, action, target, status, details)
        if hasattr(self, "event_logger") and self.event_logger is not None:
            self.event_logger.log(event)
        if hasattr(self, "_event_cache"):
            self._event_cache.append(event)  # type: ignore[attr-defined]

    # ------------------------------------------------------------------
    # Public interface (used by engine for external / RFC calls)
    # ------------------------------------------------------------------

    def log_event(
        self,
        event_type: EventType,
        actor: str,
        action: str,
        target: str,
        status: str,
        details: dict[str, Any] | None = None,
    ) -> None:
        """
        Public alias for :meth:`_log_event`.
        """
        self._log_event(event_type, actor, action, target, status, details)

    # ------------------------------------------------------------------
    # Audit trail retrieval
    # ------------------------------------------------------------------

    def witness_get_audit_trail(self) -> list[Event]:
        """Return a snapshot of the in-process event cache."""
        if hasattr(self, "_event_cache"):
            return list(self._event_cache)  # type: ignore[attr-defined]
        return []

    def witness_clear_cache(self) -> None:
        """Discard the in-process event cache (e.g. after a flush to storage)."""
        if hasattr(self, "_event_cache"):
            self._event_cache.clear()  # type: ignore[attr-defined]
