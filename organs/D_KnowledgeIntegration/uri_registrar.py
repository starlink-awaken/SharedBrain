# ---
# domain: D-KnowledgeIntegration
# layer: organ
# status: active
# ---
"""
D-KnowledgeIntegration URI Registrar — bos://docs/knowledge/* route registration.
"""

from __future__ import annotations

import importlib
import logging
from typing import Any

from nucleus.Z_Spore.interfaces.bos_uri import BOSUri

_log = logging.getLogger(__name__)


def register_knowledge_routes(router: Any) -> None:
    """Register D-KnowledgeIntegration endpoints in URIRouter."""
    # [TRK-034] 初始化服务注册表，解耦循环依赖
    from nucleus.Z_Microkernel.infrastructure.organ_service_registry import get_service_registry

    from .services.freshness.freshness_manager import FreshnessManager
    from .services.knowledge_query_service import KnowledgeQueryService
    from .services.optimize.behavior_optimizer import BehaviorOptimizer
    from .services.pattern.pattern_extractor import PatternExtractor

    reg = get_service_registry()
    reg.register_factory("IKnowledgeQueryService", lambda fg: KnowledgeQueryService(fg))
    reg.register_factory("IFreshnessManager", lambda fg: FreshnessManager(fg))
    reg.register_factory("IPatternExtractor", lambda fg: PatternExtractor(fg))
    reg.register_factory("IBehaviorOptimizer", lambda fg: BehaviorOptimizer(fg))

    async def _query_handler(uri: str, params: dict | None = None) -> Any:
        """Handle bos://docs/knowledge/query/* actions."""
        try:
            mod = importlib.import_module("organs.D_KnowledgeIntegration.core.interfaces")
            fg_mod = importlib.import_module("organs.D_Memory.organs.fact_graph")
            fg = fg_mod.FactGraph()
            service = mod.get_knowledge_query_service(fg)
            parsed = BOSUri.parse(uri)
            p = params or {}

            if parsed.action in ("search", "semantic"):
                results = await service.query_knowledge(
                    query=p.get("query", ""),
                    query_type="semantic",
                    limit=p.get("limit", 50),
                    time_window_hours=p.get("time_window_hours"),
                )
                return {
                    "status": "success",
                    "results": [
                        {"subject": t[0], "predicate": t[1], "object": t[2]}
                        if isinstance(t, (tuple, list))
                        else {"subject": t.subject, "predicate": t.predicate, "object": t.obj}
                        for t in results
                    ],
                    "count": len(results),
                }
            if parsed.action == "triple":
                results = await service.query_knowledge(
                    query=p.get("query", ""),
                    query_type="triple",
                    limit=p.get("limit", 50),
                )
                return {"status": "success", "results": results, "count": len(results)}
            return {"status": "error", "detail": f"Unknown action: {parsed.action}"}
        except (ImportError, AttributeError, TypeError, ValueError, OSError) as exc:
            _log.exception("Knowledge query handler error")
            return {"status": "error", "detail": str(exc)}

    async def _freshness_handler(uri: str, params: dict | None = None) -> Any:
        """Handle bos://docs/knowledge/freshness/* actions."""
        try:
            mod = importlib.import_module("organs.D_KnowledgeIntegration.core.interfaces")
            fg_mod = importlib.import_module("organs.D_Memory.organs.fact_graph")
            fg = fg_mod.FactGraph()
            manager = mod.get_freshness_manager(fg)
            parsed = BOSUri.parse(uri)
            p = params or {}

            if parsed.action == "check":
                is_fresh = manager.is_fresh(p.get("subject", ""), p.get("category", "default"))
                return {"status": "success", "is_fresh": is_fresh}
            if parsed.action == "stats":
                stats = manager.get_freshness_stats()
                return {"status": "success", **stats}
            return {"status": "error", "detail": f"Unknown action: {parsed.action}"}
        except (ImportError, AttributeError, TypeError, ValueError, OSError) as exc:
            _log.exception("Knowledge freshness handler error")
            return {"status": "error", "detail": str(exc)}

    async def _context_handler(uri: str, params: dict | None = None) -> Any:
        """Handle bos://docs/knowledge/context/* actions — inject knowledge into prompts."""
        try:
            mod = importlib.import_module("organs.D_KnowledgeIntegration.services.context_injector")
            injector = mod.get_context_injector()
            parsed = BOSUri.parse(uri)
            p = params or {}

            if parsed.action == "inject":
                prompt = await injector.inject_harvest_context(
                    persona=p.get("persona", ""),
                    task_msg=p.get("task_msg", {}),
                    workspace_path=p.get("workspace_path", ""),
                    knowledge_query=p.get("knowledge_query"),
                )
                return {"status": "success", "prompt": prompt}
            return {"status": "error", "detail": f"Unknown action: {parsed.action}"}
        except (ImportError, AttributeError, TypeError, ValueError, OSError) as exc:
            _log.exception("Knowledge context handler error")
            return {"status": "error", "detail": str(exc)}

    # Register routes
    router.register("bos://docs/knowledge/query", _query_handler)
    router.register("bos://docs/knowledge/freshness", _freshness_handler)
    router.register("bos://docs/knowledge/context", _context_handler)
    _log.debug("[URIRegistrar] D-KnowledgeIntegration: 3 routes registered")
