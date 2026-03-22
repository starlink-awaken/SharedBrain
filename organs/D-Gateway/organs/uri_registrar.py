"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Copilot'
Layer: L3
Summary: D-Gateway owned BOS-URI registration seam for URIRouter gateway routes.
Authority: organs/D-Gateway/AGENTS.md
---
"""

from __future__ import annotations

import importlib
import logging
from typing import Any

from nucleus.interfaces.bos_uri import BOSUri

_log = logging.getLogger(__name__)


def register_gateway_routes(router: Any) -> None:
    """Register all gateway endpoints locally to avoid direct import coupling."""

    async def _p2p_handler(uri: str, params: dict | None = None) -> Any:
        try:
            p2p_module = importlib.import_module("organs.D_Gateway.organs.p2p_discovery")
            p2p = p2p_module.get_p2p()
            parsed = BOSUri.parse(uri)

            if parsed.action == "broadcast":
                facts = (params or {}).get("facts", [])
                await p2p.broadcast_facts(facts)
                return {"status": "success", "broadcasted": len(facts)}
            elif parsed.action == "query_facts":
                results = await p2p.query_facts(params or {})
                return {"status": "success", "results": results}
            elif parsed.action == "status":
                return await p2p._handle_status(params or {})

            return {"status": "error", "message": f"Unknown action: {parsed.action}"}
        except (
            ImportError,
            ModuleNotFoundError,
            AttributeError,
            TypeError,
            ValueError,
            OSError,
            RuntimeError,
        ) as exc:
            _log.error(f"[D-Gateway URI] p2p_handler error: {exc}")
            return {"status": "error", "message": str(exc)}

    async def _federation_handler(uri: str, params: dict | None = None) -> Any:
        try:
            federation_module = importlib.import_module("organs.D_Gateway.organs.federation_router")
            router_instance = federation_module.FederationRouter()
            request = params or {}
            node_id = request["node_id"]
            envelope = request["envelope"]
            return await router_instance.route_to_node(node_id, envelope)
        except (
            ImportError,
            ModuleNotFoundError,
            AttributeError,
            KeyError,
            TypeError,
            ValueError,
            OSError,
            RuntimeError,
        ) as exc:
            _log.error(f"[D-Gateway URI] federation_handler error: {exc}")
            return {"status": "error", "message": str(exc)}

    async def _swarm_handler(uri: str, params: dict | None = None) -> Any:
        try:
            p2p_module = importlib.import_module("organs.D_Gateway.organs.p2p_discovery")
            p2p = p2p_module.get_p2p()
            parsed = BOSUri.parse(uri)

            if parsed.action == "heal":
                return await p2p._handle_swarm_heal(params or {})

            return {"status": "error", "message": f"Unknown swarm action: {parsed.action}"}
        except Exception as exc:  # noqa: BLE001
            return {"status": "error", "message": str(exc)}

    # ── [Omega] Federated Healing Coordinator ─────────────────────────────
    async def _healing_handler(uri: str, params: dict | None = None) -> Any:
        """Routes to FederatedHealingCoordinator via BaseMembrane.call()."""
        try:
            mod = importlib.import_module(
                "organs.D_Gateway.organs.federated_healing_bridge",
            )
            coordinator = mod.FederatedHealingCoordinator()
            parsed = BOSUri.parse(uri)
            action = parsed.action or "pending"
            return coordinator.call(action, params or {})
        except (
            ImportError,
            ModuleNotFoundError,
            AttributeError,
            KeyError,
            TypeError,
            ValueError,
            OSError,
            RuntimeError,
        ) as exc:
            _log.error("[D-Gateway URI] healing_handler error: %s", exc)
            return {"status": "error", "message": str(exc)}

    # Register routes
    router.register("gateway", "p2p", _p2p_handler)
    router.register("gateway", "p2p/broadcast", _p2p_handler)
    router.register("gateway", "p2p/query_facts", _p2p_handler)
    router.register("gateway", "p2p/status", _p2p_handler)
    router.register("gateway", "swarm", _swarm_handler)
    router.register("gateway", "swarm/heal", _swarm_handler)
    router.register("gateway", "federation/route_to_node", _federation_handler)
    router.register("gateway", "healing/propose", _healing_handler)
    router.register("gateway", "healing/vote", _healing_handler)
    router.register("gateway", "healing/consensus", _healing_handler)
    router.register("gateway", "healing/apply", _healing_handler)
    router.register("gateway", "healing/pending", _healing_handler)
    router.register("gateway", "healing/history", _healing_handler)
    _log.info("[*] D-Gateway domain resources registered")
