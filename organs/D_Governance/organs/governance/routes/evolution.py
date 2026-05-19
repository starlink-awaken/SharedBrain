from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Layer: L3
Domain: D-Governance
Summary: "Evolution router - handles governance/evolution/* routes."
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Evolution ≡ Module
# 内涵 ≝ {Evolution}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Evolution)}
# 功能 ⊢ {Init_Evolution, Execute_Evolution, Validate_Evolution}
# =============================================================================


import logging
from typing import Any

from .base import BaseGovernanceRouter

_log = logging.getLogger(__name__)


class EvolutionRouter(BaseGovernanceRouter):
    """Router for governance/evolution/* endpoints."""

    async def _handler(self, uri: str, params: dict | None = None) -> dict[str, Any]:
        """Handle evolution optimization requests via op6 Self-Evolution."""
        try:
            from nucleus.Z_Microkernel.organs.meta_protocol.operations.op6_self_evolution import (
                SelfEvolutionOperation,
            )

            params = params or {}

            historical_data = params.get("historical_data", {})
            if not historical_data:
                try:
                    from organs.D_Governance.organs.retrospective.retrospective import (
                        RetrospectiveEngine,
                    )
                    retro_engine = RetrospectiveEngine()
                    recent_entries = retro_engine.list_recent(limit=20)
                    errors = []
                    execution_times = []
                    for entry in recent_entries:
                        if entry.what_failed:
                            errors.extend(entry.what_failed)
                    historical_data = {
                        "errors": errors,
                        "execution_times": execution_times,
                        "total_entries": len(recent_entries),
                    }
                except (ImportError, OSError, ValueError):
                    _log.debug(
                        "[D-Governance URI] RetrospectiveEngine not available"
                    )

            optimization_goals = params.get("optimization_goals")
            context = params.get("context", {})
            op6 = SelfEvolutionOperation(config={})
            result = op6.execute(
                historical_data=historical_data,
                optimization_goals=optimization_goals,
                context=context,
            )

            if result.success:
                return {
                    "status": "success",
                    "optimization_suggestions": result.output_data.get(
                        "optimization_suggestions", []
                    ),
                    "pattern_analysis": result.output_data.get("pattern_analysis", {}),
                    "priority_ranking": result.output_data.get("priority_ranking", []),
                    "evolution_summary": result.output_data.get("evolution_summary", {}),
                    "transparency": {
                        "confidence_level": result.transparency.confidence_level,
                        "assumptions": [
                            a.description for a in result.transparency.assumptions_made
                        ],
                    },
                }
            else:
                return {"status": "error", "message": "Self-evolution analysis failed"}

        except Exception as exc:  # noqa: BLE001
            _log.error(f"[D-Governance URI] evolution_optimize_handler error: {exc}")
            return {"status": "error", "message": str(exc)}

    def register_routes(self, register: object) -> None:
        register("governance", "evolution/optimize", self._handler)
