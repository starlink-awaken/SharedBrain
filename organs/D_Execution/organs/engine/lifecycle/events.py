"""
---
Type: Engine Submodule
Status: ACTIVE
Layer: L3
Summary: SwarmEventEmitter — EventBus integration for lifecycle events.
  Extracted from SwarmLifecycleManager._emit_lifecycle_event().
Version: 1.0.0
Authority: organs/D-Execution/AGENTS.md
---

Responsibility: Single — emit lifecycle events on the EventBus.
Best-effort only; never disrupts core logic.
"""

from __future__ import annotations

import logging
from typing import Any

_log = logging.getLogger(__name__)


class SwarmEventEmitter:
    """
    Thin EventBus integration for swarm lifecycle events.

    Responsibility: Single — publish events to the EventBus.
    All failures are silently swallowed so the event layer never
    disrupts the core lifecycle logic.
    """

    SOURCE_NAME = "swarm_lifecycle_manager"

    def __init__(self) -> None:
        self._bus_cls: type | None = None  # lazily resolved

    # ─── Public API ───────────────────────────────────────────────────────────

    def emit(
        self,
        event_type: str,
        payload: dict[str, Any],
    ) -> None:
        """Emit a lifecycle event on the EventBus. Best-effort; never raises."""
        try:
            from organs.D_Execution.organs.engine.event_bus import (  # noqa: PLC0415
                EventBus,
                make_event,
            )
        except (ImportError, OSError, RuntimeError) as _exc:
            _log.debug(
                "[SwarmEventEmitter] EventBus unavailable: %s",
                _exc,
            )
            return

        try:
            bus = EventBus.get_instance()
            bus.publish(make_event(event_type, self.SOURCE_NAME, payload))
        except (AttributeError, RuntimeError, TypeError, ValueError) as _exc:
            _log.debug(
                "[SwarmEventEmitter] Event publish failed for '%s': %s",
                event_type,
                _exc,
            )
