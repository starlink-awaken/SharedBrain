"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Copilot'
Layer: L3
Summary: D-Memory owned BOS-URI registration seam for URIRouter memory routes.
Authority: organs/D-Memory/AGENTS.md
---
"""

from __future__ import annotations

import importlib
import inspect
import logging
from typing import Any

from nucleus.Z_Spore.interfaces.bos_uri import BOSUri

_log = logging.getLogger(__name__)


def register_memory_routes(router: Any) -> None:
    """Attach D-Memory-owned BOS-URI handlers to a router-like object."""

    async def _memory_gateway_handler(uri: str, params: dict | None = None) -> Any:
        try:
            mod = importlib.import_module("organs.D_Memory.organs.memory_gateway")
            gw = getattr(mod, "global_memory_gateway", None)
            if gw is None:
                return {"status": "error", "message": "D-Memory gateway unavailable"}

            parsed = BOSUri.parse(uri)
            action = parsed.action or "default"
            if action == "read" and params:
                return {
                    "status": "ok",
                    "data": gw.read_memory(
                        params.get("uri", uri),
                        params.get("token", ""),
                    ),
                }
            if action in ("write", "default") and params:
                mem_id = gw.write_memory(
                    params.get("uri", uri),
                    params.get("token", ""),
                    params.get("content", ""),
                )
                return {"status": "ok", "id": mem_id}
            return {
                "status": "error",
                "message": f"memory/{action}: unrecognized action",
                "code": "UNKNOWN_ACTION",
            }
        except (ImportError, AttributeError, RuntimeError) as exc:
            return {"status": "error", "message": f"D-Memory stub error: {exc}"}

    async def _memory_workspace_handler(uri: str, params: dict | None = None) -> Any:
        try:
            hm_mod = importlib.import_module("organs.D_Memory.organs.holo_memory")
            memory = hm_mod.HoloMemory()
            action = (params or {}).get("action") or BOSUri.parse(uri).action or "write"
            if action == "write" and params:
                memory.write(
                    key=params.get("key", uri),
                    value=params.get("value", ""),
                    sacred=params.get("sacred", False),
                )
                if params.get("consolidate"):
                    memory.consolidate(params.get("key", uri))
                return {"status": "ok", "key": params.get("key", uri)}
            return {
                "status": "error",
                "message": f"memory/workspace/{action}: unrecognized action",
                "code": "UNKNOWN_ACTION",
            }
        except (ImportError, AttributeError, RuntimeError) as exc:
            return {"status": "error", "message": f"D-Memory workspace stub error: {exc}"}

    async def _fact_graph_handler(uri: str, params: dict | None = None) -> Any:
        try:
            fact_graph = importlib.import_module("organs.D_Memory.organs.fact_graph")
            graph = fact_graph.get_fact_graph()
            parsed = BOSUri.parse(uri)
            if parsed.action == "query":
                return await graph.federated_query(params or {})
            if parsed.action == "digest":
                return graph.get_knowledge_digest()
            if parsed.action == "diff":
                return graph.get_diff(params or {})
            if parsed.action == "sync":
                return graph.apply_sync(params or {})
            if parsed.action == "sync_trigger":
                mod = importlib.import_module("organs.D_Memory.organs.knowledge_sync")
                return await mod.global_sync.perform_lazy_sync()
            if parsed.action == "write" and params:
                # Handle stimulated sync or direct write
                sub = params.get("sub")
                pred = params.get("pred")
                obj = params.get("obj")
                if sub and pred and obj:
                    return graph.add_fact(sub, pred, obj, params.get("metadata"))
            return {"status": "error", "message": f"Unknown fact action: {parsed.action}"}
        except Exception as exc:  # noqa: BLE001 - BOS-URI stub must fold arbitrary organ failures into error payloads
            return {"status": "error", "message": f"D-Memory fact stub error: {exc}"}

    async def _memory_unified_handler(uri: str, params: dict | None = None) -> Any:
        try:
            controller = importlib.import_module("organs.D_Memory.organs.main_controller")
            memory_ctrl = controller.ctrl
            parsed = BOSUri.parse(uri)
            action = parsed.resource
            result = memory_ctrl.call(action, params or {})
            return await result if inspect.isawaitable(result) else result
        except Exception as exc:  # noqa: BLE001 - BOS-URI stub must fold arbitrary organ failures into error payloads
            return {"status": "error", "message": f"D-Memory unified handler error: {exc}"}

    router.register("memory", "gateway", _memory_gateway_handler)
    router.register("memory", "workspace", _memory_workspace_handler)
    router.register("memory", "fact", _fact_graph_handler)
    for resource in ("write", "query", "forget", "resolve"):
        router.register("memory", resource, _memory_unified_handler)

    _log.info("[*] D-Memory domain resources registered")
