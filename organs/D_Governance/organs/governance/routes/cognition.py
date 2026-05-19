from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Layer: L3
Domain: D-Governance
Summary: "Cognition router - handles governance/cognitive_loop/* routes."
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Cognition ≡ Module
# 内涵 ≝ {Cognition}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Cognition)}
# 功能 ⊢ {Init_Cognition, Execute_Cognition, Validate_Cognition}
# =============================================================================


import importlib
import logging

from .base import BaseGovernanceRouter

_log = logging.getLogger(__name__)


class CognitionRouter(BaseGovernanceRouter):
    """Router for governance/cognitive_loop/* endpoints."""

    def _serialize_iteration(self, iteration: object) -> dict[str, object]:
        phase = getattr(iteration, "phase", None)
        if hasattr(phase, "value"):
            phase = phase.value
        return {
            "id": getattr(iteration, "id", ""),
            "phase": phase,
            "inputs": getattr(iteration, "inputs", {}),
            "outputs": getattr(iteration, "outputs", {}),
            "started_at": getattr(iteration, "started_at", None),
            "completed_at": getattr(iteration, "completed_at", None),
            "duration_ms": getattr(iteration, "duration_ms", None),
        }

    async def _handler(self, uri: str, params: dict | None = None) -> dict[str, object]:
        try:
            mod = importlib.import_module("organs.D_Governance.organs.cognitive.cognitive_loop")
            loop = mod.CognitiveLoop()
            params = params or {}

            if params.get("action") != "run_iteration":
                return {
                    "status": "error",
                    "message": f"Unknown cognitive loop action: {params.get('action')}",
                }

            observation = params.get("observation", {})
            if not isinstance(observation, dict):
                raise TypeError("cognitive loop observation must be a dict")

            iteration = loop.run_iteration(dict(observation))
            return {"status": "success", "iteration": self._serialize_iteration(iteration)}
        except Exception as exc:  # noqa: BLE001
            _log.error(f"[D-Governance URI] cognitive_loop_handler error: {exc}")
            return {"status": "error", "message": str(exc)}

    def register_routes(self, register: object) -> None:
        register("governance", "cognitive_loop/run_iteration", self._handler)
