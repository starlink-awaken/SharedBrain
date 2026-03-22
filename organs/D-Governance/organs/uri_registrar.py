"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Architect'
Layer: L3
Summary: D-Governance owned BOS-URI registration seam.
---
"""

from __future__ import annotations

import importlib
import logging
from typing import Any

from nucleus.interfaces.bos_uri import BOSUri

_log = logging.getLogger(__name__)


def register_governance_routes(router: Any) -> None:
    """Register all governance endpoints locally."""

    async def _committee_handler(uri: str, params: dict | None = None) -> Any:
        try:
            mod = importlib.import_module("organs.D_Governance.organs.committee_hall")
            # In a real system, we might use a singleton pattern here
            hall = mod.CommitteeHall()
            parsed = BOSUri.parse(uri)

            # Ensure params is a dict
            if params is None:
                params = {}

            if parsed.action == "submit_rfc":
                from organs.D_Governance.organs.committee_hall import RFC

                rfc = RFC(**params)
                rfc_id = hall.submit_rfc(rfc)
                return {"status": "success", "rfc_id": rfc_id}
            elif parsed.action == "vote":
                # [RFC-024] Handle remote or local votes
                hall.cast_vote(
                    params["rfc_id"], params["role_name"], params["vote"], params["perspective"]
                )
                return {"status": "success"}
            elif parsed.action == "status":
                rfc = hall.get_rfc(params.get("rfc_id", ""))
                return {"status": "success", "rfc": rfc.__dict__ if rfc else None}
            elif parsed.action == "deliberate":
                # Integrate op2 multi-perspective analysis for RFC deliberation
                result = await hall.deliberate_with_op2(
                    params["rfc_id"], params.get("problem", ""), params.get("perspectives")
                )
                return result

            return {"status": "error", "message": f"Unknown committee action: {parsed.action}"}
        except Exception as exc:  # noqa: BLE001
            _log.error(f"[D-Governance URI] committee_handler error: {exc}")
            return {"status": "error", "message": str(exc)}

    async def _evolution_optimize_handler(uri: str, params: dict | None = None) -> Any:
        """Handle evolution optimization requests via op6 Self-Evolution."""
        try:
            from nucleus.Z_Microkernel.organs.meta_protocol.operations.op6_self_evolution import (
                SelfEvolutionOperation,
            )

            # Ensure params is a dict
            if params is None:
                params = {}

            # Prepare historical data from retrospective engine if available
            historical_data = params.get("historical_data", {})

            # If historical_data not provided, try to fetch from RetrospectiveEngine
            if not historical_data:
                try:
                    from organs.D_Governance.organs.retrospective import RetrospectiveEngine

                    retro_engine = RetrospectiveEngine()
                    recent_entries = retro_engine.list_recent(limit=20)

                    # Aggregate historical data
                    errors = []
                    execution_times = []
                    for entry in recent_entries:
                        if entry.what_failed:
                            errors.extend(entry.what_failed)
                        # Extract execution times from lessons if available
                        for lesson in entry.lessons:
                            if "ms" in lesson or "execution" in lesson.lower():
                                execution_times.append(1000)  # placeholder

                    historical_data = {
                        "errors": errors,
                        "execution_times": execution_times,
                        "total_entries": len(recent_entries),
                    }
                except (ImportError, OSError, ValueError):
                    _log.debug(
                        "[D-Governance URI] RetrospectiveEngine not available, using empty historical_data"
                    )

            optimization_goals = params.get("optimization_goals")
            context = params.get("context", {})

            # Execute op6 Self-Evolution (empty config for now)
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

    # Register routes
    router.register("governance", "committee", _committee_handler)
    router.register("governance", "committee/vote", _committee_handler)
    router.register("governance", "committee/status", _committee_handler)

    # Register evolution routes
    router.register("governance", "evolution/optimize", _evolution_optimize_handler)

    _log.info("[*] D-Governance domain resources registered")
