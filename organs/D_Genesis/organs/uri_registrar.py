"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Kiro'
Layer: L3
Summary: D-Genesis owned BOS-URI registration seam.
---
"""

from __future__ import annotations

import importlib
import logging
from typing import Any

from nucleus.Z_Spore.interfaces.bos_uri import BOSUri

_log = logging.getLogger(__name__)


def register_genesis_routes(router: Any) -> None:
    """Attach D-Genesis-owned BOS-URI handlers to a router-like object."""

    async def _genesis_archetype_handler(uri: str, params: dict | None = None) -> Any:
        """Lazy handler — routes to D-Genesis/EvolutionForge & EgoEngine."""
        try:
            parsed = BOSUri.parse(uri)
            if parsed.resource == "ego":
                mod = importlib.import_module("organs.D_Genesis.organs.ego_engine")
                ego_engine = mod.ego_engine
                if parsed.action == "spark":
                    return await ego_engine.spark(
                        force=params.get("force", False), injected_state=params.get("state")
                    )
            elif parsed.resource == "archetype":
                mod = importlib.import_module("organs.D_Genesis.organs.evolution_forge")
                forge = getattr(mod, "global_forge", None)
                if forge is None:
                    return {"status": "error", "message": "D-Genesis forge unavailable"}
                action = parsed.action or "distill"
                if action == "distill":
                    result = forge._handle_archetype_distill(params or {})
                    return (
                        result if isinstance(result, dict) else {"status": "ok", "result": result}
                    )
            elif parsed.resource == "spore":
                mod = importlib.import_module("organs.D_Genesis.organs.spore_distiller")
                distiller = mod.SporeDistiller()
                if parsed.action == "distill":
                    return await distiller.metabolic_trigger(
                        eu_threshold=params.get("eu_threshold", 1000.0)
                    )
            return {
                "status": "ok",
                "message": f"genesis/{parsed.resource}/{parsed.action} stub handled",
            }
        except (ImportError, AttributeError, RuntimeError) as exc:
            return {"status": "error", "message": f"D-Genesis stub error: {exc}"}

    router.register("genesis", "archetype", _genesis_archetype_handler)
    router.register("genesis", "ego", _genesis_archetype_handler)
    router.register("genesis", "spore", _genesis_archetype_handler)
    for action in ("spark", "evaluate", "sense"):
        router.register("genesis", f"ego/{action}", _genesis_archetype_handler)
    _log.info("[*] D-Genesis domain resources registered")
