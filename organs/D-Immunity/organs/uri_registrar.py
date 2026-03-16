"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Kiro'
Layer: L3
Summary: D-Immunity owned BOS-URI registration seam.
---
"""
from __future__ import annotations

import importlib
import inspect
import logging
from typing import Any

from nucleus.interfaces.bos_uri import BOSUri

_log = logging.getLogger(__name__)

def register_immunity_routes(router: Any) -> None:
    """Attach D-Immunity-owned BOS-URI handlers to a router-like object."""

    async def _immunity_handler(uri: str, params: dict | None = None) -> Any:
        """Routes to D-Immunity/ImmunityGuard."""
        try:
            mod = importlib.import_module("organs.D_Immunity.organs.immunity_guard")
            guard_cls = mod.ImmunityGuard
            guard = guard_cls()
            parsed = BOSUri.parse(uri)
            action = parsed.resource

            # 兼容处理同步/异步调用
            res = guard.call(action, params or {})
            return await res if inspect.isawaitable(res) else res
        except Exception as exc:  # noqa: BLE001 - BOS-URI stub must fold arbitrary organ failures into error payloads
            return {"status": "error", "message": f"D-Immunity handler error: {exc}"}

    async def _intent_audit_handler(uri: str, params: dict | None = None) -> Any:
        try:
            mod = importlib.import_module("organs.D_Immunity.organs.intent_auditor")
            auditor = mod.IntentAuditor()
            p = params or {}
            return auditor.audit_agent(
                agent_id=p.get("agent_id", "unknown"),
                declared_intent=p.get("declared_intent", ""),
                action_ledger=p.get("action_ledger", [])
            )
        except (
            ImportError,
            ModuleNotFoundError,
            AttributeError,
            TypeError,
            ValueError,
            OSError,
            RuntimeError,
        ):
            return {"status": "error", "message": "IntentAuditor error"}

    for res in ("check_trace", "quarantine", "release", "status"):
        router.register("immunity", res, _immunity_handler)

    router.register("immunity", "audit_intent", _intent_audit_handler)

    _log.info("[*] D-Immunity domain resources registered")
