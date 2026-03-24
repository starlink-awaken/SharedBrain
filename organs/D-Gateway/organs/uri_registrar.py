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

    async def _memory_handler(uri: str, params: dict | None = None) -> Any:
        """Handle bos://gateway/memory/* actions - memory sync operations."""
        try:
            from organs.D_Gateway.organs.memory_sync import MemorySyncManager
            from organs.D_Memory.organs.holo_memory import HoloMemory

            parsed = BOSUri.parse(uri)
            p = params or {}

            if parsed.action == "sync":
                # 同步本地 HoloMemory 到远端
                node_id = p.get("node_id", "local")
                storage_path = p.get("storage_path", "data/holo_memory_sync")

                sync_mgr = MemorySyncManager(local_node_id=node_id, storage_path=storage_path)

                # 从 HoloMemory 获取所有 WM 节点并同步
                holo = HoloMemory()
                wm_keys = list(holo._wm.keys()) if hasattr(holo, '_wm') else []

                synced = 0
                for key in wm_keys:
                    node = holo.get_node(key)
                    if node:
                        sync_mgr.push(key, node.value, node.importance)
                        synced += 1

                return {
                    "status": "success",
                    "synced_count": synced,
                    "node_id": node_id,
                }

            if parsed.action == "pull":
                # 从远端拉取记忆
                node_id = p.get("node_id", "local")
                storage_path = p.get("storage_path", "data/holo_memory_sync")

                sync_mgr = MemorySyncManager(local_node_id=node_id, storage_path=storage_path)
                entries = sync_mgr.pull()

                # 写入本地 HoloMemory
                holo = HoloMemory()
                imported = 0
                for entry in entries:
                    holo.wm_store(entry.key, entry.value, importance=0.5, auto_consolidate=False)
                    imported += 1

                return {
                    "status": "success",
                    "imported_count": imported,
                    "node_id": node_id,
                }

            if parsed.action == "status":
                # 获取同步状态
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
    async def _flow_handler(uri: str, params: dict | None = None) -> Any:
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
