from __future__ import annotations

# ---
# domain: D-Monitoring
# layer: organ
# status: active
# ---
"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Copilot'
Layer: L4
Summary: D-Monitoring owned BOS-URI registration seam.
Authority: organs/D-Monitoring/AGENTS.md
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

from nucleus.Z_Spore.interfaces.bos_uri import BOSUri

_log = logging.getLogger(__name__)


def register_monitoring_routes(router: object) -> None:
    """Attach D-Monitoring-owned BOS-URI handlers to a router-like object."""

    # ── [Omega] Topology Graph ───────────────────────────────────────────
    async def _topology_handler(uri: str, params: dict | None = None) -> object:
        """Routes to TopologyGraph via BaseMembrane.call()."""
        try:
            mod = importlib.import_module(
                "organs.D_Monitoring.organs.topology_graph",
            )
            graph = mod.TopologyGraph()
            parsed = BOSUri.parse(uri)
            action = parsed.action or "get_snapshot"
            return graph.call(action, params or {})
        except Exception as exc:  # noqa: BLE001
            _log.error("[D-Monitoring URI] topology_handler error: %s", exc)
            return {"status": "error", "message": f"Topology handler error: {exc}"}

    router.register("monitoring", "topology", _topology_handler)
    router.register("monitoring", "topology/snapshot", _topology_handler)
    router.register("monitoring", "topology/register_node", _topology_handler)
    router.register("monitoring", "topology/add_edge", _topology_handler)
    router.register("monitoring", "topology/pulse", _topology_handler)
    router.register("monitoring", "topology/remove_node", _topology_handler)

    _log.info("[*] D-Monitoring domain resources registered")
