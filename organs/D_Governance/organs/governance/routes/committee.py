from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Layer: L3
Domain: D-Governance
Summary: "Committee router - handles governance/committee/* routes."
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Committee ≡ Module
# 内涵 ≝ {Committee}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Committee)}
# 功能 ⊢ {Init_Committee, Execute_Committee, Validate_Committee}
# =============================================================================


import importlib
import logging

from nucleus.Z_Spore.interfaces.bos_uri import BOSUri

from .base import BaseGovernanceRouter

_log = logging.getLogger(__name__)


class CommitteeRouter(BaseGovernanceRouter):
    """Router for governance/committee/* endpoints."""

    def __init__(self) -> None:
        super().__init__()
        self._hall = None

    def _get_hall(self) -> object:
        if self._hall is None:
            mod = importlib.import_module("organs.D_Governance.organs.governance.consensus.committee_hall")
            self._hall = mod.CommitteeHall()
        return self._hall

    def _serialize_rfc(self, rfc: object) -> dict[str, object] | None:
        if rfc is None:
            return None
        return {
            "rfc_id": getattr(rfc, "rfc_id", ""),
            "title": getattr(rfc, "title", ""),
            "content": getattr(rfc, "content", ""),
            "status": getattr(rfc, "status", ""),
            "submitted_at": getattr(rfc, "submitted_at", None),
        }

    async def _handler(self, uri: str, params: dict | None = None) -> dict[str, object]:
        """Handle committee routes."""
        try:
            hall = self._get_hall()
            parsed = BOSUri.parse(uri)
            params = params or {}

            if parsed.action == "submit_rfc":
                from organs.D_Governance.organs.governance.consensus.committee_hall import RFC
                rfc = RFC(**params)
                rfc_id = hall.submit_rfc(rfc)
                return {"status": "success", "rfc_id": rfc_id}
            elif parsed.action == "vote":
                hall.cast_vote(
                    params["rfc_id"], params["role_name"], params["vote"], params["perspective"]
                )
                return {"status": "success"}
            elif parsed.action == "status":
                rfc = hall.get_rfc(params.get("rfc_id", ""))
                return {"status": "success", "rfc": rfc.__dict__ if rfc else None}
            elif parsed.action == "deliberate":
                result = await hall.deliberate_with_op2(
                    params["rfc_id"], params.get("problem", ""), params.get("perspectives")
                )
                return result

            return {"status": "error", "message": f"Unknown committee action: {parsed.action}"}
        except Exception as exc:  # noqa: BLE001
            _log.error(f"[D-Governance URI] committee_handler error: {exc}")
            return {"status": "error", "message": str(exc)}

    def register_routes(self, register: object) -> None:
        register("governance", "committee", self._handler)
        register("governance", "committee/vote", self._handler)
        register("governance", "committee/status", self._handler)
