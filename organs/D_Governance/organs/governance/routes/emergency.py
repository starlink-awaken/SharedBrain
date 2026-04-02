"""
---
Type: Module
Status: ACTIVE
Layer: L3
Domain: D-Governance
Summary: "Emergency router - handles governance/emergency/* routes."
---
"""
from __future__ import annotations

import logging
from typing import Any

from .base import BaseGovernanceRouter

_log = logging.getLogger(__name__)


class EmergencyRouter(BaseGovernanceRouter):
    """Router for governance/emergency/* endpoints."""

    async def _handler(self, uri: str, params: dict | None = None) -> dict[str, Any]:
        try:
            from organs.D_Governance.organs.governance.emergency.emergency_stop import EmergencyStop
            stop = EmergencyStop.get_instance()
            params = params or {}

            action = params.get("action")
            if action == "stop":
                event = stop.emergency_stop(
                    reason=params.get("reason", "User initiated"),
                    actor=params.get("actor", "@Prime"),
                )
                return {"status": "success", "event": event.to_dict()}
            elif action == "resume":
                event = stop.resume(
                    actor=params.get("actor", "@Prime"),
                    reason=params.get("reason", "User initiated resume"),
                )
                return {"status": "success", "event": event.to_dict()}
            elif action == "status":
                status = stop.get_status()
                return {"status": "success", "emergency_status": status}
            elif action == "history":
                events = stop.get_stop_history(limit=params.get("limit", 50))
                return {"status": "success", "history": [e.to_dict() for e in events]}
            elif action == "is_stopped":
                is_stopped = stop.is_stopped()
                return {"status": "success", "is_stopped": is_stopped}
            return {"status": "error", "message": f"Unknown emergency action: {action}"}
        except Exception as exc:  # noqa: BLE001
            _log.error(f"[D-Governance URI] emergency_stop_handler error: {exc}")
            return {"status": "error", "message": str(exc)}

    def register_routes(self, register) -> None:
        register("governance", "emergency/stop", self._handler)
        register("governance", "emergency/resume", self._handler)
        register("governance", "emergency/status", self._handler)
        register("governance", "emergency/history", self._handler)
        register("governance", "emergency/is_stopped", self._handler)
