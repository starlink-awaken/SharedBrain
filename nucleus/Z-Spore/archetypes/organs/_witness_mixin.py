from __future__ import annotations

"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Copilot'
Authority: AGENTS.md
Layer: L0-L2
Summary: 'ILS WITNESS mixin archetype for audit event construction and buffering.'
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
#  Witness Mixin ≡ Module
# 内涵 ≝ {, Witness, Mixin}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, WitnessMixin)}
# 功能 ⊢ {Witness_Mixin, Init_Witness, Validate_Mixin}
# =============================================================================



import time
import uuid
from typing import Any

from .ils_types import Event, EventType


class WitnessMixin:
    """WITNESS pillar mixin: audit trail and event recording."""

    event_logger: Any | None = None
    _event_cache: list[Event] = []

    def _make_event(
        self,
        event_type: EventType,
        actor: str,
        action: str,
        target: str,
        status: str,
        details: dict[str, Any] | None = None,
    ) -> Event:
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
        event = self._make_event(event_type, actor, action, target, status, details)
        if hasattr(self, "event_logger") and self.event_logger is not None:
            self.event_logger.log(event)
        if hasattr(self, "_event_cache"):
            self._event_cache.append(event)  # type: ignore[attr-defined]

    def log_event(
        self,
        event_type: EventType,
        actor: str,
        action: str,
        target: str,
        status: str,
        details: dict[str, Any] | None = None,
    ) -> None:
        self._log_event(event_type, actor, action, target, status, details)

    def witness_get_audit_trail(self) -> list[Event]:
        if hasattr(self, "_event_cache"):
            return list(self._event_cache)  # type: ignore[attr-defined]
        return []

    def witness_clear_cache(self) -> None:
        if hasattr(self, "_event_cache"):
            self._event_cache.clear()  # type: ignore[attr-defined]
