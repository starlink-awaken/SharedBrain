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
from typing import Protocol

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
        except Exception as exc:  # noqa: BLE001 - BOS-URI stub must fold arbitrary organ failures into error payloads
            return {"status": "error", "message": f"D-Immunity handler error: {exc}"}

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

    async def _process_audit_handler(uri: str, params: dict[str, object] | None = None) -> object:
        """Handler for process audit via op5 ProcessAuditOperation."""
        try:
            # Get Router instance
            router_mod = importlib.import_module("nucleus.Z_Microkernel.organs.uri_router")
            get_router = getattr(router_mod, "get_router", None)
            if get_router is None:
                return {"status": "error", "message": "Router not available"}

            router = get_router()
            p = params or {}

            # Call op5 via BOS-URI using router.call()
            result = await router.call(
                "bos://meta/op5",
                params={
                    "process_trace": p.get("process_trace", {}),
                    "quality_standards": p.get("quality_standards"),
                    "context": p.get("context", {}),
                },
            )

            # Check result status
            if not isinstance(result, dict):
                return {"status": "error", "message": f"Unexpected result type: {type(result)}"}

            if result.get("status") != "ok":
                return result

            # Extract quality assessment from result
            result_data = result.get("result", {})
            if not isinstance(result_data, dict):
                return {"status": "error", "message": "Invalid result data structure"}

            output_data = result_data.get("output_data", {})
            quality_assessment = output_data.get("quality_assessment", {})

            # Optionally log to AuditLedger if auto_log is True
            if p.get("auto_log", False):
                try:
                    audit_mod = importlib.import_module("organs.D_Immunity.organs.audit_ledger")
                    ledger = audit_mod.AuditLedger()
                    ledger.log_process_audit(
                        process_trace=p.get("process_trace", {}),
                        quality_assessment=quality_assessment,
                        lessons_extracted=output_data.get("lessons_extracted", []),
                        improvement_suggestions=output_data.get("improvement_suggestions", []),
                        audit_summary=output_data.get("audit_summary", {}),
                        transparency=result_data.get("transparency", {}),
                    )
                except (ImportError, AttributeError) as exc:
                    _log.warning("[ProcessAudit] Failed to log to AuditLedger: %s", exc)

            return {
                "status": "ok",
                "quality_assessment": quality_assessment,
                "lessons_extracted": output_data.get("lessons_extracted", []),
                "improvement_suggestions": output_data.get("improvement_suggestions", []),
                "audit_summary": output_data.get("audit_summary", {}),
                "transparency": result_data.get("transparency", {}),
            }

        except (ImportError, AttributeError, RuntimeError, ValueError, TypeError) as exc:
            _log.error("[ProcessAudit] Handler error: %s", exc)
            return {"status": "error", "message": f"Process audit error: {exc}"}

    for res in ("check_trace", "quarantine", "release", "status"):
        router.register("immunity", res, _immunity_handler)

    router.register("immunity", "audit_intent", _intent_audit_handler)
    router.register("immunity", "audit/process", _process_audit_handler)

    _log.info("[*] D-Immunity domain resources registered")
