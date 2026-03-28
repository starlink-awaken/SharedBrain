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
import inspect
import logging
from typing import Any

from nucleus.Z_Spore.interfaces.bos_uri import BOSUri

_log = logging.getLogger(__name__)


def register_governance_routes(router: Any) -> None:
    """Register all governance endpoints locally."""
    xai_framework: Any = None

    def _serialize_iteration(iteration: Any) -> dict[str, Any]:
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

    def _get_xai_framework() -> Any:
        nonlocal xai_framework
        if xai_framework is None:
            mod = importlib.import_module("organs.D_Governance.organs.xai_framework")
            xai_framework = mod.XAIFramework()
        return xai_framework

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

    async def _cognitive_loop_handler(uri: str, params: dict | None = None) -> Any:
        try:
            mod = importlib.import_module("organs.D_Governance.organs.cognitive_loop")
            loop = mod.CognitiveLoop()
            parsed = BOSUri.parse(uri)
            params = params or {}

            if parsed.action != "run_iteration":
                return {
                    "status": "error",
                    "message": f"Unknown cognitive loop action: {parsed.action}",
                }

            observation = params.get("observation", {})
            if not isinstance(observation, dict):
                raise TypeError("cognitive loop observation must be a dict")

            iteration = loop.run_iteration(dict(observation))
            return {"status": "success", "iteration": _serialize_iteration(iteration)}
        except Exception as exc:  # noqa: BLE001
            _log.error(f"[D-Governance URI] cognitive_loop_handler error: {exc}")
            return {"status": "error", "message": str(exc)}

    async def _xai_initialize_handler(uri: str, params: dict | None = None) -> Any:
        try:
            framework = _get_xai_framework()
            initialized = framework.initialize()
            if inspect.isawaitable(initialized):
                initialized = await initialized
            return {"status": "success" if initialized else "error", "initialized": initialized}
        except Exception as exc:  # noqa: BLE001
            _log.error(f"[D-Governance URI] xai_initialize_handler error: {exc}")
            return {"status": "error", "message": str(exc)}

    def _xai_handler(uri: str, params: dict | None = None) -> Any:
        try:
            framework = _get_xai_framework()
            parsed = BOSUri.parse(uri)
            params = params or {}

            if parsed.action == "start_decision":
                decision_id = framework.start_decision(
                    params["decision_type"], params.get("input_data", {})
                )
                return {"status": "success", "decision_id": decision_id}
            if parsed.action == "record_step":
                framework.record_step(
                    params["decision_id"],
                    params["component"],
                    params.get("input_data"),
                    params.get("output_data"),
                    params.get("metadata"),
                )
                return {"status": "success"}
            if parsed.action == "explain_decision":
                explanation = framework.explain_decision(
                    params["decision_id"],
                    params.get("output_data"),
                    params["confidence"],
                )
                return {"status": "success", "explanation": explanation.to_dict()}

            return {"status": "error", "message": f"Unknown XAI action: {parsed.action}"}
        except Exception as exc:  # noqa: BLE001
            _log.error(f"[D-Governance URI] xai_handler error: {exc}")
            return {"status": "error", "message": str(exc)}

    # Register routes
    router.register("governance", "committee", _committee_handler)
    router.register("governance", "committee/vote", _committee_handler)
    router.register("governance", "committee/status", _committee_handler)

    # Register evolution routes
    router.register("governance", "evolution/optimize", _evolution_optimize_handler)
    router.register("governance", "cognitive_loop/run_iteration", _cognitive_loop_handler)
    router.register("governance", "xai/initialize", _xai_initialize_handler)
    router.register("governance", "xai/start_decision", _xai_handler)
    router.register("governance", "xai/record_step", _xai_handler)
    router.register("governance", "xai/explain_decision", _xai_handler)

    # ------------------------------------------------------------------
    # User Control routes (embodies S5: loyalty > autonomy)
    # ------------------------------------------------------------------

    async def _approval_queue_handler(uri: str, params: dict | None = None) -> Any:
        try:
            from organs.D_Governance.organs.approval_queue import ApprovalQueue, RiskLevel
            queue = ApprovalQueue.get_instance()
            parsed = BOSUri.parse(uri)
            params = params or {}

            if parsed.action == "request":
                item = queue.request_approval(
                    action=params.get("action", {}),
                    context=params.get("context", {}),
                    requester=params.get("requester", "user"),
                )
                return {"status": "success", "item": item.to_dict()}
            elif parsed.action == "approve":
                result = queue.approve(
                    action_id=params["action_id"],
                    approver=params.get("approver", "@Prime"),
                    reason=params.get("reason"),
                )
                return {"status": "success" if result.success else "error", "result": {
                    "success": result.success,
                    "item_id": result.item_id,
                    "action": result.action,
                    "reason": result.reason,
                    "approver": result.approver,
                }}
            elif parsed.action == "reject":
                result = queue.reject(
                    action_id=params["action_id"],
                    reason=params.get("reason", "Rejected by user"),
                    approver=params.get("approver", "@Prime"),
                )
                return {"status": "success" if result.success else "error", "result": {
                    "success": result.success,
                    "item_id": result.item_id,
                    "action": result.action,
                    "reason": result.reason,
                    "approver": result.approver,
                }}
            elif parsed.action == "pending":
                items = queue.get_pending(
                    risk_level=RiskLevel(params["risk_level"]) if params.get("risk_level") else None,
                    requester=params.get("requester"),
                )
                return {"status": "success", "pending": [i.to_dict() for i in items]}
            elif parsed.action == "history":
                items = queue.get_history(
                    limit=params.get("limit", 100),
                    status=params.get("status"),
                )
                return {"status": "success", "history": [i.to_dict() for i in items]}
            elif parsed.action == "stats":
                stats = queue.get_queue_stats()
                return {"status": "success", "stats": stats}
            return {"status": "error", "message": f"Unknown approval action: {parsed.action}"}
        except Exception as exc:  # noqa: BLE001
            _log.error(f"[D-Governance URI] approval_queue_handler error: {exc}")
            return {"status": "error", "message": str(exc)}

    async def _user_veto_handler(uri: str, params: dict | None = None) -> Any:
        try:
            from organs.D_Governance.organs.user_veto import UserVeto
            veto = UserVeto()
            parsed = BOSUri.parse(uri)
            params = params or {}

            if parsed.action == "veto":
                entry = veto.veto(
                    action_id=params["action_id"],
                    reason=params.get("reason", "User vetoed"),
                    vetoer=params.get("vetoer", "@Prime"),
                    metadata=params.get("metadata"),
                )
                return {"status": "success", "veto": entry.to_dict()}
            elif parsed.action == "pending":
                entries = veto.get_pending_veto()
                return {"status": "success", "pending": [e.to_dict() for e in entries]}
            elif parsed.action == "history":
                entries = veto.get_veto_history(
                    action_id=params.get("action_id"),
                    vetoer=params.get("vetoer"),
                    limit=params.get("limit", 100),
                )
                return {"status": "success", "history": [e.to_dict() for e in entries]}
            elif parsed.action == "register":
                action = veto.register_vetoable_action(
                    action_id=params["action_id"],
                    action_type=params.get("action_type", "generic"),
                    description=params.get("description", ""),
                    risk_level=params.get("risk_level", "medium"),
                )
                return {"status": "success", "action": {
                    "action_id": action.action_id,
                    "action_type": action.action_type,
                    "risk_level": action.risk_level,
                    "can_be_vetoed": action.can_be_vetoed,
                }}
            elif parsed.action == "stats":
                stats = veto.get_veto_stats()
                return {"status": "success", "stats": stats}
            elif parsed.action == "is_vetoed":
                is_vetoed = veto.is_action_vetoed(params["action_id"])
                return {"status": "success", "is_vetoed": is_vetoed}
            return {"status": "error", "message": f"Unknown veto action: {parsed.action}"}
        except Exception as exc:  # noqa: BLE001
            _log.error(f"[D-Governance URI] user_veto_handler error: {exc}")
            return {"status": "error", "message": str(exc)}

    async def _emergency_stop_handler(uri: str, params: dict | None = None) -> Any:
        try:
            from organs.D_Governance.organs.emergency_stop import EmergencyStop
            stop = EmergencyStop.get_instance()
            parsed = BOSUri.parse(uri)
            params = params or {}

            if parsed.action == "stop":
                event = stop.emergency_stop(
                    reason=params.get("reason", "User initiated"),
                    actor=params.get("actor", "@Prime"),
                )
                return {"status": "success", "event": event.to_dict()}
            elif parsed.action == "resume":
                event = stop.resume(
                    actor=params.get("actor", "@Prime"),
                    reason=params.get("reason", "User initiated resume"),
                )
                return {"status": "success", "event": event.to_dict()}
            elif parsed.action == "status":
                status = stop.get_status()
                return {"status": "success", "status": status}
            elif parsed.action == "history":
                events = stop.get_stop_history(limit=params.get("limit", 50))
                return {"status": "success", "history": [e.to_dict() for e in events]}
            elif parsed.action == "is_stopped":
                is_stopped = stop.is_stopped()
                return {"status": "success", "is_stopped": is_stopped}
            return {"status": "error", "message": f"Unknown emergency action: {parsed.action}"}
        except Exception as exc:  # noqa: BLE001
            _log.error(f"[D-Governance URI] emergency_stop_handler error: {exc}")
            return {"status": "error", "message": str(exc)}

    def _xai_with_veto_handler(uri: str, params: dict | None = None) -> Any:
        """XAI explain with user action buttons (veto/approve/reject)."""
        try:
            framework = _get_xai_framework()
            parsed = BOSUri.parse(uri)
            params = params or {}

            if parsed.action == "explain":
                # Get the explanation
                explanation = framework.get_explanation(params.get("decision_id", ""))
                if explanation is None:
                    return {"status": "error", "message": "Decision explanation not found"}
                exp_dict = explanation.to_dict()
                # Add user action buttons
                exp_dict["user_actions"] = {
                    "veto": {
                        "available": True,
                        "action": "bos governance user veto",
                        "params": {
                            "action_id": params.get("decision_id"),
                            "reason": "<user reason here>",
                        },
                        "description": "Veto this AI decision immediately",
                        "severity": "critical",
                    },
                    "request_review": {
                        "available": True,
                        "action": "bos governance approval request",
                        "params": {
                            "action": {"type": "ai_decision_review", "decision_id": params.get("decision_id")},
                            "context": {"risk_level": "HIGH"},
                        },
                        "description": "Submit for human review",
                    },
                }
                return {"status": "success", "explanation": exp_dict}

            return {"status": "error", "message": f"Unknown xai explain action: {parsed.action}"}
        except Exception as exc:  # noqa: BLE001
            _log.error(f"[D-Governance URI] xai_with_veto_handler error: {exc}")
            return {"status": "error", "message": str(exc)}

    # Register user control routes
    router.register("governance", "approval/request", _approval_queue_handler)
    router.register("governance", "approval/approve", _approval_queue_handler)
    router.register("governance", "approval/reject", _approval_queue_handler)
    router.register("governance", "approval/pending", _approval_queue_handler)
    router.register("governance", "approval/history", _approval_queue_handler)
    router.register("governance", "approval/stats", _approval_queue_handler)

    router.register("governance", "user/veto", _user_veto_handler)
    router.register("governance", "user/veto/pending", _user_veto_handler)
    router.register("governance", "user/veto/history", _user_veto_handler)
    router.register("governance", "user/veto/register", _user_veto_handler)
    router.register("governance", "user/veto/stats", _user_veto_handler)
    router.register("governance", "user/veto/is_vetoed", _user_veto_handler)

    router.register("governance", "emergency/stop", _emergency_stop_handler)
    router.register("governance", "emergency/resume", _emergency_stop_handler)
    router.register("governance", "emergency/status", _emergency_stop_handler)
    router.register("governance", "emergency/history", _emergency_stop_handler)
    router.register("governance", "emergency/is_stopped", _emergency_stop_handler)

    # XAI explain with veto buttons
    router.register("governance", "xai/explain", _xai_with_veto_handler)

    _log.info("[*] D-Governance domain resources registered")
