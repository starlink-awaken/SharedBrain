from __future__ import annotations

"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.1.0
Owner: '@Kiro'
Layer: L3
Summary: D-Immunity owned BOS-URI registration seam.
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Uri Registrar ≡ Module
# 内涵 ≝ {Uri, Registrar}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, UriRegistrar)}
# 功能 ⊢ {Uri_Registrar, Init_Uri, Validate_Registrar}
# =============================================================================



import importlib
import inspect
import logging
import sqlite3
from typing import Protocol

from nucleus.Z_Microkernel.facades.path_resolver_facade import get_path_resolver
from nucleus.Z_Spore.interfaces.bos_uri import BOSUri

_log = logging.getLogger(__name__)


class _RouterLike(Protocol):
    def register(self, domain: str, resource: str, handler: object) -> None: ...


def register_immunity_routes(router: _RouterLike) -> None:
    """Attach D-Immunity-owned BOS-URI handlers to a router-like object."""

    async def _immunity_handler(uri: str, params: dict[str, object] | None = None) -> object:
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
        except Exception as exc:  # noqa: BLE001
            return {"status": "error", "message": f"D-Immunity handler error: {exc}"}

    async def _audit_status_handler(uri: str, params: dict[str, object] | None = None) -> object:
        """[TRK-042] Check for active Emergency Audit Requests (EAR) in message bus."""
        try:
            db_path = get_path_resolver().resolve_db("core", "messages.db")
            with sqlite3.connect(db_path) as conn:
                conn.row_factory = sqlite3.Row
                # Check for pending messages with 'EAR' identifier in payload or specialized type
                # For MVP, we check for messages targeting experts or with action='audit'
                row = conn.execute(
                    "SELECT COUNT(*) as active FROM messages WHERE status = 'pending' AND payload LIKE '%\"action\": \"audit\"%'"
                ).fetchone()
                active_ear = row["active"] > 0

            return {
                "status": "success",
                "active_ear": active_ear,
                "count": row["active"]
            }
        except Exception as e:  # noqa: BLE001
            return {"status": "error", "message": str(e)}

    async def _intent_audit_handler(uri: str, params: dict[str, object] | None = None) -> object:
        try:
            mod = importlib.import_module("organs.D_Immunity.organs.intent_auditor")
            auditor = mod.IntentAuditor()
            p = params or {}
            return auditor.audit_agent(
                agent_id=p.get("agent_id", "unknown"),
                declared_intent=p.get("declared_intent", ""),
                action_ledger=p.get("action_ledger", []),
            )
        except Exception:  # noqa: BLE001
            return {"status": "error", "message": "IntentAuditor error"}

    async def _process_audit_handler(uri: str, params: dict[str, object] | None = None) -> object:
        """Handler for process audit via op5 ProcessAuditOperation."""
        try:
            router_mod = importlib.import_module("nucleus.Z_Microkernel.organs.uri_router")
            get_router = getattr(router_mod, "get_router", None)
            if get_router is None: return {"status": "error", "message": "Router not available"}
            router = get_router()
            p = params or {}
            result = await router.call(
                "bos://meta/op5",
                params={
                    "process_trace": p.get("process_trace", {}),
                    "quality_standards": p.get("quality_standards"),
                    "context": p.get("context", {}),
                },
            )
            if not isinstance(result, dict): return {"status": "error", "message": "Invalid type"}
            if result.get("status") != "ok": return result
            result_data = result.get("result", {})
            output_data = result_data.get("output_data", {})
            return {"status": "ok", "quality_assessment": output_data.get("quality_assessment", {})}
        except Exception as exc:  # noqa: BLE001
            return {"status": "error", "message": str(exc)}

    for res in ("check_trace", "quarantine", "release", "status"):
        router.register("immunity", res, _immunity_handler)

    router.register("immunity", "audit/status", _audit_status_handler)
    router.register("immunity", "audit_intent", _intent_audit_handler)
    router.register("immunity", "audit/process", _process_audit_handler)

    _log.info("[*] D-Immunity domain resources registered")
