from __future__ import annotations

"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Kiro'
Layer: L3
Summary: D-Economy owned BOS-URI registration seam.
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
import logging
from typing import Any, Protocol

from nucleus.Z_Spore.interfaces.bos_uri import BOSUri

_log = logging.getLogger(__name__)


class _SupportsAdjustWorkerLeverage(Protocol):
    def adjust_worker_leverage(self, worker_id: str, delta: float) -> bool: ...


class _SupportsRouterRegister(Protocol):
    def register(self, domain: str, resource: str, handler: object) -> None: ...


def register_economy_routes(router: _SupportsRouterRegister) -> None:
    """Attach D-Economy-owned BOS-URI handlers to a router-like object."""

    # ── [RFC-007/014] Economy Extensions (Market & Reputation) ──────────
    async def _economy_extension_handler(uri: str, params: dict | None = None) -> object:
        """Routes to D-Economy market/reputation functions."""
        payload: dict[str, Any] = params or {}
        try:
            parsed = BOSUri.parse(uri)
            if parsed.resource == "market":
                mod = importlib.import_module("organs.D_Economy.organs.energy_ledger")
                get_ledger = mod.get_ledger
                ledger = get_ledger()
                action = f"market_{parsed.action}" if parsed.action else "market_status"
                return ledger.call(action, payload)
            elif parsed.resource == "reputation":
                mod = importlib.import_module("organs.D_Economy.organs.reputation_ledger")
                ledger_cls = mod.ReputationLedger
                ledger = ledger_cls()
                if parsed.action == "report":
                    return ledger.report_outcome(
                        payload.get("node_id"),
                        payload.get("success", True),
                        payload.get("quality", 0.5),
                    )
                elif parsed.action == "get":
                    return ledger.get_reputation(payload.get("node_id"))
                elif parsed.action == "top":
                    return ledger.list_top_nodes(payload.get("limit", 10))
            return {
                "status": "error",
                "message": f"Unknown economy extension: {parsed.resource}/{parsed.action}",
            }
        except Exception as exc:  # noqa: BLE001 - BOS-URI stub must fold arbitrary organ failures into error payloads
            return {"status": "error", "message": f"Economy extension handler error: {exc}"}

    router.register("economy", "market", _economy_extension_handler)
    router.register("economy", "reputation", _economy_extension_handler)

    # ── [Evolution V4] AMM (Automated Market Maker) ──────────────────────────
    async def _amm_handler(uri: str, params: dict | None = None) -> object:
        """Routes to D-Economy AMM functions."""
        try:
            mod = importlib.import_module("organs.D_Economy.organs.amm_controller")
            # We use a singleton-like pattern or create a new one (BaseMembrane handles registration)
            controller = mod.AMMController()
            parsed = BOSUri.parse(uri)
            action = parsed.action or "status"
            return controller.call(action, params or {})
        except Exception as exc:  # noqa: BLE001
            return {"status": "error", "message": f"AMM handler error: {exc}"}

    router.register("economy", "amm", _amm_handler)
    router.register("economy", "amm/swap", _amm_handler)
    router.register("economy", "amm/status", _amm_handler)
    router.register("economy", "amm/add_liquidity", _amm_handler)

    # ── economy ledger domain ─────────────────────────────────────────────
    async def _economy_ledger_handler(uri: str, params: dict | None = None) -> object:
        """Lazy handler — routes to D-Economy/EnergyLedger."""
        def _ledger_error(code: str, message: str, *, action: str | None = None, reason: str | None = None) -> dict:
            detail = {}
            if action is not None:
                detail["action"] = action
            if reason is not None:
                detail["reason"] = reason
            return {
                "status": "error",
                "code": code,
                "message": message,
                "detail": detail,
            }

        payload: dict[str, Any] = params or {}

        try:
            mod = importlib.import_module("organs.D_Economy.organs.energy_ledger")
            parsed = BOSUri.parse(uri)
            action = parsed.action or "default"
            ledger_cls = getattr(mod, "EnergyLedger", None) or getattr(mod, "Ledger", None)
            if ledger_cls is None:
                return _ledger_error(
                    "ledger_unavailable",
                    "D-Economy ledger unavailable",
                    action=action,
                    reason="missing_ledger_class",
                )
            ledger = ledger_cls()
            if action == "deduct" and payload:
                ledger.deduct_eu(
                    payload.get("agent_id", "unknown"),
                    payload.get("operation", ""),
                    ref_id=payload.get("ref_id", ""),
                )
                return {"status": "ok", "action": "deduct"}
            if action == "adjust_leverage" and payload:
                adjust_fn = getattr(ledger, "adjust_worker_leverage", None)
                if callable(adjust_fn):
                    adjust_target: _SupportsAdjustWorkerLeverage = ledger
                    adjust_target.adjust_worker_leverage(
                        payload.get("worker_id", ""),
                        payload.get("delta", 0),
                    )
                    return {"status": "ok", "action": "adjust_leverage"}
                return _ledger_error(
                    "ledger_action_unavailable",
                    "D-Economy ledger cannot service requested action",
                    action=action,
                    reason="missing_adjust_worker_leverage",
                )

            # 兼容 EnergyLedger._handle_* 模式
            call_fn = getattr(ledger, "call", None)
            if callable(call_fn):
                return ledger.call(action, payload)

            return _ledger_error(
                "ledger_action_unavailable",
                "D-Economy ledger cannot service requested action",
                action=action,
                reason="no_callable_backend",
            )
        except (ImportError, AttributeError, RuntimeError) as exc:  # optional D-Economy organ
            return _ledger_error(
                "ledger_runtime_error",
                f"D-Economy stub error: {exc}",
                reason=exc.__class__.__name__,
            )

    router.register("economy", "ledger", _economy_ledger_handler)

    # ── [Evolution V4] Shortcuts ──
    for res in ("consume", "balance", "query_by_ref"):
        router.register("economy", res, _economy_ledger_handler)

    # ── [Omega] Federated AMM ──────────────────────────────────────────────
    async def _federated_amm_handler(uri: str, params: dict | None = None) -> object:
        """Routes to FederatedAMM via BaseMembrane.call()."""
        try:
            mod = importlib.import_module(
                "organs.D_Economy.organs.federated_amm",
            )
            amm = mod.FederatedAMM()
            parsed = BOSUri.parse(uri)
            action = parsed.action or "federation_status"
            return amm.call(action, params or {})
        except Exception as exc:  # noqa: BLE001
            return {"status": "error", "message": f"Federated AMM handler error: {exc}"}

    router.register("economy", "federated_amm", _federated_amm_handler)
    router.register("economy", "federated_amm/report_price", _federated_amm_handler)
    router.register("economy", "federated_amm/receive_report", _federated_amm_handler)
    router.register("economy", "federated_amm/consensus_price", _federated_amm_handler)
    router.register("economy", "federated_amm/congestion", _federated_amm_handler)
    router.register("economy", "federated_amm/arbitrage", _federated_amm_handler)

    _log.info("[*] D-Economy domain resources registered")
