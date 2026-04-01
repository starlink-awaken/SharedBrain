"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Kiro'
Layer: L3
Summary: D-Economy owned BOS-URI registration seam.
---
"""

from __future__ import annotations

import importlib
import logging
from typing import Any

from nucleus.Z_Spore.interfaces.bos_uri import BOSUri

_log = logging.getLogger(__name__)


def register_economy_routes(router: Any) -> None:
    """Attach D-Economy-owned BOS-URI handlers to a router-like object."""

    # ── [RFC-007/014] Economy Extensions (Market & Reputation) ──────────
    async def _economy_extension_handler(uri: str, params: dict | None = None) -> Any:
        """Routes to D-Economy market/reputation functions."""
        try:
            parsed = BOSUri.parse(uri)
            if parsed.resource == "market":
                mod = importlib.import_module("organs.D_Economy.organs.energy_ledger")
                get_ledger = mod.get_ledger
                ledger = get_ledger()
                action = f"market_{parsed.action}" if parsed.action else "market_status"
                return ledger.call(action, params or {})
            elif parsed.resource == "reputation":
                mod = importlib.import_module("organs.D_Economy.organs.reputation_ledger")
                ledger_cls = mod.ReputationLedger
                ledger = ledger_cls()
                if parsed.action == "report":
                    return ledger.report_outcome(
                        params.get("node_id"),
                        params.get("success", True),
                        params.get("quality", 0.5),
                    )
                elif parsed.action == "get":
                    return ledger.get_reputation(params.get("node_id"))
                elif parsed.action == "top":
                    return ledger.list_top_nodes(params.get("limit", 10))
            return {
                "status": "error",
                "message": f"Unknown economy extension: {parsed.resource}/{parsed.action}",
            }
        except Exception as exc:  # noqa: BLE001 - BOS-URI stub must fold arbitrary organ failures into error payloads
            return {"status": "error", "message": f"Economy extension handler error: {exc}"}

    router.register("economy", "market", _economy_extension_handler)
    router.register("economy", "reputation", _economy_extension_handler)

    # ── [Evolution V4] AMM (Automated Market Maker) ──────────────────────────
    async def _amm_handler(uri: str, params: dict | None = None) -> Any:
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
    async def _economy_ledger_handler(uri: str, params: dict | None = None) -> Any:
        """Lazy handler — routes to D-Economy/EnergyLedger."""
        try:
            mod = importlib.import_module("organs.D_Economy.organs.energy_ledger")
            ledger_cls = getattr(mod, "EnergyLedger", None) or getattr(mod, "Ledger", None)
            if ledger_cls is None:
                return {"status": "error", "message": "D-Economy ledger unavailable"}
            ledger = ledger_cls()
            parsed = BOSUri.parse(uri)
            action = parsed.action or "default"
            if action == "deduct" and params:
                ledger.deduct_eu(
                    params.get("agent_id", "unknown"),
                    params.get("operation", ""),
                    ref_id=params.get("ref_id", ""),
                )
                return {"status": "ok", "action": "deduct"}
            if action == "adjust_leverage" and params:
                adjust_fn = (
                    getattr(ledger, "adjust_worker_leverage", None)
                    or getattr(
                        mod, "Ledger", type("X", (), {"adjust_worker_leverage": lambda *a: None})
                    ).adjust_worker_leverage
                )  # type: ignore[arg-type]
                if callable(adjust_fn):
                    adjust_fn(params.get("worker_id", ""), params.get("delta", 0))
                return {"status": "ok", "action": "adjust_leverage"}

            # 兼容 EnergyLedger._handle_* 模式
            if hasattr(ledger, "call"):
                return ledger.call(action, params or {})

            return {"status": "ok", "message": f"economy/ledger/{action} stub handled"}
        except (ImportError, AttributeError, RuntimeError) as exc:  # optional D-Economy organ
            return {"status": "error", "message": f"D-Economy stub error: {exc}"}

    router.register("economy", "ledger", _economy_ledger_handler)

    # ── [Evolution V4] Shortcuts ──
    for res in ("consume", "balance", "query_by_ref"):
        router.register("economy", res, _economy_ledger_handler)

    # ── [Omega] Federated AMM ──────────────────────────────────────────────
    async def _federated_amm_handler(uri: str, params: dict | None = None) -> Any:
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
