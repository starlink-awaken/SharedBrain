"""
---
Type: Module
Status: ACTIVE
Layer: L3
Domain: D-Governance
Summary: "Approval router - handles governance/approval/* routes."
---
"""
from __future__ import annotations

import logging
from typing import Any

from .base import BaseGovernanceRouter

_log = logging.getLogger(__name__)


class ApprovalRouter(BaseGovernanceRouter):
    """Router for governance/approval/* endpoints."""

    async def _handler(self, uri: str, params: dict | None = None) -> dict[str, Any]:
        try:
            from organs.D_Governance.organs.voting.approval_queue import ApprovalQueue, RiskLevel
            queue = ApprovalQueue.get_instance()
            params = params or {}

            action = params.get("action")
            if action == "request":
                item = queue.request_approval(
                    action=params.get("action", {}),
                    context=params.get("context", {}),
                    requester=params.get("requester", "user"),
                )
                return {"status": "success", "item": item.to_dict()}
            elif action == "approve":
                result = queue.approve(
                    action_id=params["action_id"],
                    approver=params.get("approver", "@Prime"),
                    reason=params.get("reason"),
                )
                return {"status": "success" if result.success else "error", "result": {
                    "success": result.success,
                    "item_id": result.item_id,
                    "action": result.action,
                    "reason": result.reason,
                    "approver": result.approver,
                }}
            elif action == "reject":
                result = queue.reject(
                    action_id=params["action_id"],
                    reason=params.get("reason", "Rejected by user"),
                    approver=params.get("approver", "@Prime"),
                )
                return {"status": "success" if result.success else "error", "result": {
                    "success": result.success,
                    "item_id": result.item_id,
                    "action": result.action,
                    "reason": result.reason,
                    "approver": result.approver,
                }}
            elif action == "pending":
                items = queue.get_pending(
                    risk_level=RiskLevel(params["risk_level"]) if params.get("risk_level") else None,
                    requester=params.get("requester"),
                )
                return {"status": "success", "pending": [i.to_dict() for i in items]}
            elif action == "history":
                items = queue.get_history(
                    limit=params.get("limit", 100),
                    status=params.get("status"),
                )
                return {"status": "success", "history": [i.to_dict() for i in items]}
            elif action == "stats":
                stats = queue.get_queue_stats()
                return {"status": "success", "stats": stats}
            return {"status": "error", "message": f"Unknown approval action: {action}"}
        except Exception as exc:  # noqa: BLE001
            _log.error(f"[D-Governance URI] approval_queue_handler error: {exc}")
            return {"status": "error", "message": str(exc)}

    def register_routes(self, register) -> None:
        register("governance", "approval/request", self._handler)
        register("governance", "approval/approve", self._handler)
        register("governance", "approval/reject", self._handler)
        register("governance", "approval/pending", self._handler)
        register("governance", "approval/history", self._handler)
        register("governance", "approval/stats", self._handler)
