from __future__ import annotations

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
from typing import Protocol

from nucleus.Z_Spore.interfaces.bos_uri import BOSUri

_log = logging.getLogger(__name__)


class _GatewayRouter(Protocol):
    def register(self, domain: str, route: str, handler: object) -> None: ...


def register_gateway_routes(router: _GatewayRouter) -> None:
    """Register all gateway endpoints locally to avoid direct import coupling."""

    async def _p2p_handler(uri: str, params: dict | None = None) -> object:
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

    async def _federation_handler(uri: str, params: dict | None = None) -> object:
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

    async def _swarm_handler(uri: str, params: dict | None = None) -> object:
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
    async def _healing_handler(uri: str, params: dict | None = None) -> object:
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

    async def _memory_handler(uri: str, params: dict | None = None) -> object:
        """Handle bos://gateway/memory/* actions - memory sync operations.

        通过 EventBus 解耦，直接发布事件而非直接导入 D-Memory。
        """
        try:
            from nucleus.Z_Microkernel.organs.event_bus import (
                BosEvent,
                EventType,
                get_event_bus,
            )
            from organs.D_Gateway.organs.memory_sync import MemorySyncManager

            parsed = BOSUri.parse(uri)
            p = params or {}
            event_bus = get_event_bus()

            if parsed.action == "sync":
                # 发布同步请求事件，由 D-Memory 订阅处理
                node_id = p.get("node_id", "local")
                storage_path = p.get("storage_path", "data/holo_memory_sync")

                event = BosEvent(
                    event_type=EventType.MEMORY_SYNC_REQUESTED,
                    source="gateway",
                    target="memory",
                    payload={
                        "action": "sync",
                        "node_id": node_id,
                        "storage_path": storage_path,
                    },
                )
                await event_bus.publish(event)

                return {
                    "status": "published",
                    "event": "memory.sync.requested",
                    "node_id": node_id,
                }

            if parsed.action == "pull":
                # 发布拉取请求事件
                node_id = p.get("node_id", "local")
                storage_path = p.get("storage_path", "data/holo_memory_sync")

                event = BosEvent(
                    event_type=EventType.MEMORY_SYNC_REQUESTED,
                    source="gateway",
                    target="memory",
                    payload={
                        "action": "pull",
                        "node_id": node_id,
                        "storage_path": storage_path,
                    },
                )
                await event_bus.publish(event)

                return {
                    "status": "published",
                    "event": "memory.pull.requested",
                    "node_id": node_id,
                }

            if parsed.action == "status":
                # 同步状态查询仍然直接处理（只读操作）
                node_id = p.get("node_id", "local")
                storage_path = p.get("storage_path", "data/holo_memory_sync")

                sync_mgr = MemorySyncManager(local_node_id=node_id, storage_path=storage_path)

                return {
                    "status": "success",
                    "node_id": node_id,
                    "entries_count": len(sync_mgr._store),
                    "last_sync": sync_mgr._last_sync,
                }

            return {"status": "error", "message": f"Unknown action: {parsed.action}"}
        except (ImportError, AttributeError, TypeError, ValueError, OSError) as exc:
            _log.error("[D-Gateway URI] memory_handler error: %s", exc)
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
    router.register("gateway", "memory", _memory_handler)
    router.register("gateway", "memory/sync", _memory_handler)
    router.register("gateway", "memory/pull", _memory_handler)
    router.register("gateway", "memory/status", _memory_handler)

    # ── [v1.4] Memory Flow Tracker ─────────────────────────────────────────────
    async def _flow_handler(uri: str, params: dict | None = None) -> object:
        """Handle bos://gateway/memory/flow/* actions - memory flow monitoring."""
        try:
            from organs.D_Memory.organs.holo_memory import HoloMemory

            parsed = BOSUri.parse(uri)
            p = params or {}
            holo = HoloMemory()

            if parsed.action == "stats":
                # 获取流动统计
                stats = holo.get_flow_stats()
                return {
                    "status": "success",
                    "stats": stats,
                }

            if parsed.action == "events":
                # 获取最近的流动事件
                limit = p.get("limit", 100)
                events = holo.get_flow_events(limit=limit)
                return {
                    "status": "success",
                    "events": events,
                    "count": len(events),
                }

            if parsed.action == "clear":
                # 清空流动事件
                holo._flow_tracker.clear()
                return {
                    "status": "success",
                    "message": "Flow events cleared",
                }

            return {"status": "error", "message": f"Unknown action: {parsed.action}"}
        except (ImportError, AttributeError, TypeError, ValueError, OSError) as exc:
            _log.error("[D-Gateway URI] flow_handler error: %s", exc)
            return {"status": "error", "message": str(exc)}

    router.register("gateway", "memory/flow", _flow_handler)
    router.register("gateway", "memory/flow/stats", _flow_handler)
    router.register("gateway", "memory/flow/events", _flow_handler)
    router.register("gateway", "memory/flow/clear", _flow_handler)

    _log.info("[*] D-Gateway domain resources registered")
