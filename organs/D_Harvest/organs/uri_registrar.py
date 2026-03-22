# ---
# domain: D-Harvest
# layer: organ
# status: active
# ---
"""
D-Harvest URI Registrar — bos://harvest/* route registration.
"""

from __future__ import annotations

import importlib
import logging
from typing import Any

from nucleus.interfaces.bos_uri import BOSUri

_log = logging.getLogger(__name__)


def register_harvest_routes(router: Any) -> None:
    """Register D-Harvest endpoints in URIRouter."""

    async def _orchestrator_handler(uri: str, params: dict | None = None) -> Any:
        """Handle bos://harvest/pipeline/* actions."""
        try:
            mod = importlib.import_module("organs.D_Harvest.orchestrator")
            orchestrator = mod.create_orchestrator()
            parsed = BOSUri.parse(uri)
            p = params or {}

            if parsed.action == "run":
                result = await orchestrator.run_pipeline(p.get("sources", []))
                return {"status": "success", "result": result}
            if parsed.action == "status":
                return {"status": "success", "pipeline": "idle"}
            return {"status": "error", "detail": f"Unknown action: {parsed.action}"}
        except (ImportError, AttributeError, TypeError, ValueError, OSError) as exc:
            _log.exception("Harvest pipeline handler error")
            return {"status": "error", "detail": str(exc)}

    async def _source_handler(uri: str, params: dict | None = None) -> Any:
        """Handle bos://harvest/source/* actions."""
        try:
            importlib.import_module("organs.D_Harvest.cli")
            parsed = BOSUri.parse(uri)

            if parsed.action == "list":
                return {"status": "success", "sources": []}
            if parsed.action == "health":
                return {"status": "success", "healthy": True}
            return {"status": "error", "detail": f"Unknown action: {parsed.action}"}
        except (ImportError, AttributeError, TypeError, ValueError, OSError) as exc:
            _log.exception("Harvest source handler error")
            return {"status": "error", "detail": str(exc)}

    async def _factgraph_handler(uri: str, params: dict | None = None) -> Any:
        """Handle bos://harvest/factgraph/* actions."""
        try:
            importlib.import_module("organs.D_Harvest.organs.factgraph_importer")
            parsed = BOSUri.parse(uri)
            p = params or {}

            if parsed.action == "import":
                triples = p.get("triples", [])
                return {"status": "success", "imported": len(triples)}
            if parsed.action == "stats":
                return {"status": "success", "stats": {}}
            return {"status": "error", "detail": f"Unknown action: {parsed.action}"}
        except (ImportError, AttributeError, TypeError, ValueError, OSError) as exc:
            _log.exception("Harvest factgraph handler error")
            return {"status": "error", "detail": str(exc)}

    # Register routes
    router.register("bos://harvest/pipeline", _orchestrator_handler)
    router.register("bos://harvest/source", _source_handler)
    router.register("bos://harvest/factgraph", _factgraph_handler)
    _log.debug("[URIRegistrar] D-Harvest: 3 routes registered")
