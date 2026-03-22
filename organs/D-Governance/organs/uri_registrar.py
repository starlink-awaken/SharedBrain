"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Architect'
Layer: L3
Summary: D-Governance owned BOS-URI registration seam.
---
"""
from __future__ import annotations

import importlib
import logging
from typing import Any

from nucleus.interfaces.bos_uri import BOSUri

_log = logging.getLogger(__name__)

def register_governance_routes(router: Any) -> None:
    """Register all governance endpoints locally."""

    async def _committee_handler(uri: str, params: dict | None = None) -> Any:
        try:
            mod = importlib.import_module("organs.D_Governance.organs.committee_hall")
            # In a real system, we might use a singleton pattern here
            hall = mod.CommitteeHall()
            parsed = BOSUri.parse(uri)

            # Ensure params is a dict
            if params is None:
                params = {}

            if parsed.action == "submit_rfc":
                from organs.D_Governance.organs.committee_hall import RFC
                rfc = RFC(**params)
                rfc_id = hall.submit_rfc(rfc)
                return {"status": "success", "rfc_id": rfc_id}
            elif parsed.action == "vote":
                # [RFC-024] Handle remote or local votes
                hall.cast_vote(
                    params["rfc_id"],
                    params["role_name"],
                    params["vote"],
                    params["perspective"]
                )
                return {"status": "success"}
            elif parsed.action == "status":
                rfc = hall.get_rfc(params.get("rfc_id", ""))
                return {"status": "success", "rfc": rfc.__dict__ if rfc else None}
            elif parsed.action == "deliberate":
                # Integrate op2 multi-perspective analysis for RFC deliberation
                result = await hall.deliberate_with_op2(
                    params["rfc_id"],
                    params.get("problem", ""),
                    params.get("perspectives")
                )
                return result

            return {"status": "error", "message": f"Unknown committee action: {parsed.action}"}
        except Exception as exc:  # noqa: BLE001
            _log.error(f"[D-Governance URI] committee_handler error: {exc}")
            return {"status": "error", "message": str(exc)}

    # Register routes
    router.register("governance", "committee", _committee_handler)
    router.register("governance", "committee/vote", _committee_handler)
    router.register("governance", "committee/status", _committee_handler)

    _log.info("[*] D-Governance domain resources registered")
