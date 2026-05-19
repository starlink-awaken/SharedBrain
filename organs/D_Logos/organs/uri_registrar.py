from __future__ import annotations

# ---
# domain: D-Logos
# layer: organ
# status: active
# ---
"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Copilot'
Layer: L3
Summary: D-Logos owned BOS-URI registration seam.
Authority: organs/D-Logos/AGENTS.md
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


def register_logos_routes(router: object) -> None:
    """Attach D-Logos-owned BOS-URI handlers to a router-like object."""

    # ── [Omega] Fault Tolerance Policy ───────────────────────────────────
    async def _fault_tolerance_handler(uri: str, params: dict | None = None) -> object:
        """Routes to FaultTolerancePolicy via BaseMembrane.call()."""
        try:
            mod = importlib.import_module(
                "organs.D_Logos.organs.fault_tolerance_policy",
            )
            policy = mod.FaultTolerancePolicy()
            parsed = BOSUri.parse(uri)
            action = parsed.action or "status"
            return policy.call(action, params or {})
        except Exception as exc:  # noqa: BLE001
            _log.error("[D-Logos URI] fault_tolerance_handler error: %s", exc)
            return {"status": "error", "message": f"Fault tolerance handler error: {exc}"}

    router.register("logos", "fault_tolerance", _fault_tolerance_handler)
    router.register("logos", "fault_tolerance/evaluate", _fault_tolerance_handler)
    router.register("logos", "fault_tolerance/configure", _fault_tolerance_handler)
    router.register("logos", "fault_tolerance/status", _fault_tolerance_handler)
    router.register("logos", "fault_tolerance/stats", _fault_tolerance_handler)

    _log.info("[*] D-Logos domain resources registered")
