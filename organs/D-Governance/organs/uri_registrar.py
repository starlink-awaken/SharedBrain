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
import uuid
from typing import Any

from nucleus.Z_Spore.interfaces.bos_uri import BOSUri

_log = logging.getLogger(__name__)


def register_governance_routes(router: Any) -> None:
    """Register all governance endpoints locally."""
    xai_framework: Any = None
    family_hive_network: Any = None
    cross_twin_memory: Any = None
    delegation_manager: Any = None
    deliberation: Any = None
    federated_learning: Any = None
    emergent_intelligence: Any = None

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

    def _serialize_hive_member(member: Any) -> dict[str, Any] | None:
        if member is None:
            return None

        trust_level = getattr(member, "trust_level", None)
        if hasattr(trust_level, "value"):
            trust_level = trust_level.value

        registered_at = getattr(member, "registered_at", None)
        if hasattr(registered_at, "isoformat"):
            registered_at = registered_at.isoformat()

        return {
            "node_id": getattr(member, "node_id", ""),
            "twin_id": getattr(member, "twin_id", ""),
            "member_name": getattr(member, "member_name", ""),
            "role": getattr(member, "role", ""),
            "permissions": list(getattr(member, "permissions", [])),
            "trust_level": trust_level,
            "registered_at": registered_at,
        }

    def _serialize_proposal(proposal: Any) -> dict[str, Any]:
        return {
            "proposal_id": getattr(proposal, "proposal_id", ""),
            "twin_id": getattr(proposal, "twin_id", ""),
            "content": getattr(proposal, "content", ""),
            "submitted_at": getattr(proposal, "submitted_at", None),
        }

    def _serialize_vote(vote: Any) -> dict[str, Any]:
        vote_type = getattr(vote, "vote_type", None)
        if hasattr(vote_type, "value"):
            vote_type = vote_type.value

        return {
            "twin_id": getattr(vote, "twin_id", ""),
            "proposal_id": getattr(vote, "proposal_id", ""),
            "vote_type": vote_type,
            "weight": getattr(vote, "weight", 1.0),
            "voted_at": getattr(vote, "voted_at", None),
        }

    def _serialize_deliberation_session(session: Any) -> dict[str, Any] | None:
        if session is None:
            return None

        status = getattr(session, "status", None)
        if hasattr(status, "value"):
            status = status.value

        consensus_mode = getattr(session, "consensus_mode", None)
        if hasattr(consensus_mode, "value"):
            consensus_mode = consensus_mode.value

        proposals = [
            _serialize_proposal(proposal)
            for proposal in getattr(session, "proposals", [])
        ]
        votes = [_serialize_vote(vote) for vote in getattr(session, "votes", [])]

        return {
            "session_id": getattr(session, "session_id", ""),
            "topic": getattr(session, "topic", ""),
            "participants": list(getattr(session, "participants", [])),
            "participant_count": len(getattr(session, "participants", [])),
            "proposals": proposals,
            "proposal_count": len(proposals),
            "votes": votes,
            "vote_count": len(votes),
            "status": status,
            "consensus_mode": consensus_mode,
            "anonymous": getattr(session, "anonymous", False),
            "created_at": getattr(session, "created_at", None),
        }

    def _serialize_deliberation_outcome(outcome: Any) -> dict[str, Any] | None:
        if outcome is None:
            return None

        return {
            "outcome_id": getattr(outcome, "outcome_id", ""),
            "session_id": getattr(outcome, "session_id", ""),
            "decision": getattr(outcome, "decision", ""),
            "consensus_level": getattr(outcome, "consensus_level", 0.0),
            "minority_position": getattr(outcome, "minority_position", ""),
        }

    def _serialize_federated_round(round_state: Any) -> dict[str, Any] | None:
        if round_state is None:
            return None

        return {
            "round_id": getattr(round_state, "round_id", ""),
            "participants": list(getattr(round_state, "participants", [])),
            "gradients_received": len(getattr(round_state, "gradients", {})),
            "aggregated_at": getattr(round_state, "aggregated_at", None),
            "loss": getattr(round_state, "loss", 0.0),
        }

    def _serialize_emergent_insight(insight: Any) -> dict[str, Any]:
        return {
            "insight_id": getattr(insight, "insight_id", ""),
            "description": getattr(insight, "description", ""),
            "supporting_evidence": list(getattr(insight, "supporting_evidence", [])),
            "confidence": getattr(insight, "confidence", 0.0),
            "emerged_at": getattr(insight, "emerged_at", None),
        }

    def _serialize_delegation_chain(chain: Any) -> dict[str, Any]:
        return {
            "chain_id": getattr(chain, "chain_id", ""),
            "delegator": getattr(chain, "delegator", ""),
            "delegate": getattr(chain, "delegate", ""),
            "scope": getattr(chain, "scope", ""),
            "permissions": list(getattr(chain, "permissions", [])),
            "expires_at": getattr(chain, "expires_at", None),
            "chain_depth": getattr(chain, "chain_depth", 1),
            "created_at": getattr(chain, "created_at", None),
        }

    def _cluster_approval_required_response(params: dict[str, Any]) -> dict[str, Any] | None:
        governance_scope = params.get("governance_scope", "family")
        if governance_scope != "cluster":
            return None

        explicit_approval = bool(params.get("explicit_approval", False))
        consent_acknowledged = params.get("consent_acknowledged", False)
        approval_receipt = params.get("approval_receipt")
        has_receipt = isinstance(approval_receipt, str) and bool(approval_receipt)

        if explicit_approval or (consent_acknowledged is True and has_receipt):
            return None

        return {
            "status": "approval_required",
            "proposal_id": f"hive-federate-{uuid.uuid4().hex[:12]}",
            "approval_type": "governance",
            "governance_scope": "cluster",
            "required_fields": ["consent_acknowledged", "approval_receipt"],
        }

    def _get_family_hive_network() -> Any:
        nonlocal family_hive_network
        if family_hive_network is None:
            mod = importlib.import_module("organs.D_Governance.organs.family_hive")
            family_hive_network = mod.FamilyHiveNetwork()
        return family_hive_network

    def _get_cross_twin_memory() -> Any:
        nonlocal cross_twin_memory
        if cross_twin_memory is None:
            mod = importlib.import_module("organs.D_Governance.organs.family_hive")
            cross_twin_memory = mod.CrossTwinMemory()
        return cross_twin_memory

    def _get_delegation_manager() -> Any:
        nonlocal delegation_manager
        if delegation_manager is None:
            mod = importlib.import_module("organs.D_Governance.organs.family_hive")
            delegation_manager = mod.DelegationChainManager(
                _hive_network=_get_family_hive_network()
            )
        return delegation_manager

    def _get_deliberation() -> Any:
        nonlocal deliberation
        if deliberation is None:
            mod = importlib.import_module("organs.D_Governance.organs.collective_mind")
            deliberation = mod.MultiTwinDeliberation()
        return deliberation

    def _get_federated_learning() -> Any:
        nonlocal federated_learning
        if federated_learning is None:
            mod = importlib.import_module("organs.D_Governance.organs.collective_mind")
            federated_learning = mod.FederatedLearning()
        return federated_learning

    def _get_emergent_intelligence() -> Any:
        nonlocal emergent_intelligence
        if emergent_intelligence is None:
            mod = importlib.import_module("organs.D_Governance.organs.collective_mind")
            emergent_intelligence = mod.EmergentIntelligence()
        return emergent_intelligence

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

    async def _hive_members_handler(uri: str, params: dict | None = None) -> Any:
        try:
            mod = importlib.import_module("organs.D_Governance.organs.family_hive")
            network = _get_family_hive_network()
            parsed = BOSUri.parse(uri)
            params = params or {}

            if parsed.action == "register":
                member = network.register_member(
                    twin_id=params["twin_id"],
                    member_name=params["member_name"],
                    role=params.get("role", "member"),
                    permissions=params.get("permissions", []),
                )
                return {"status": "success", "member": _serialize_hive_member(member)}
            if parsed.action == "remove":
                removed = network.remove_member(params["twin_id"])
                return {"status": "success", "removed": removed, "twin_id": params["twin_id"]}
            if parsed.action == "trust":
                updated = network.update_trust_level(
                    params["twin_id"],
                    mod.TrustLevel(params["trust_level"]),
                )
                if not updated:
                    return {"status": "error", "message": "Hive member not found"}
                member = network.get_member(params["twin_id"])
                return {"status": "success", "member": _serialize_hive_member(member)}
            if parsed.action == "get":
                member = network.get_member(params["twin_id"])
                return {"status": "success", "member": _serialize_hive_member(member)}
            if parsed.action == "list":
                members = [_serialize_hive_member(member) for member in network.get_all_members()]
                return {"status": "success", "members": members}

            return {"status": "error", "message": f"Unknown hive member action: {parsed.action}"}
        except (ImportError, KeyError, OSError, RuntimeError, TypeError, ValueError) as exc:
            _log.error(f"[D-Governance URI] hive_members_handler error: {exc}")
            return {"status": "error", "message": str(exc)}

    async def _hive_share_handler(uri: str, params: dict | None = None) -> Any:
        try:
            mod = importlib.import_module("organs.D_Governance.organs.family_hive")
            memory = _get_cross_twin_memory()
            parsed = BOSUri.parse(uri)
            params = params or {}

            if parsed.action == "share":
                shared = memory.share_memory(
                    source_twin_id=params["source_twin_id"],
                    target_twin_id=params["target_twin_id"],
                    memory_id=params["memory_id"],
                    access_level=mod.AccessLevel(params.get("access_level", "read")),
                )
                return {"status": "success" if shared else "error", "shared": shared}
            if parsed.action == "revoke":
                revoked = memory.revoke_access(
                    twin_id=params["source_twin_id"],
                    memory_id=params["memory_id"],
                )
                return {"status": "success" if revoked else "error", "revoked": revoked}
            if parsed.action == "shared_with":
                return {
                    "status": "success",
                    "shares": memory.get_shared_with(params["twin_id"]),
                }
            if parsed.action == "accessible":
                return {
                    "status": "success",
                    "shares": memory.get_accessible_memories(params["twin_id"]),
                }

            return {"status": "error", "message": f"Unknown hive share action: {parsed.action}"}
        except (ImportError, KeyError, OSError, RuntimeError, TypeError, ValueError) as exc:
            _log.error(f"[D-Governance URI] hive_share_handler error: {exc}")
            return {"status": "error", "message": str(exc)}

    async def _hive_delegate_handler(uri: str, params: dict | None = None) -> Any:
        try:
            manager = _get_delegation_manager()
            parsed = BOSUri.parse(uri)
            params = params or {}

            if parsed.action == "delegate":
                chain = manager.delegate(
                    from_twin_id=params["from_twin_id"],
                    to_twin_id=params["to_twin_id"],
                    scope=params["scope"],
                    permissions=params.get("permissions", []),
                    expires_at=params.get("expires_at"),
                )
                return {"status": "success", "chain": _serialize_delegation_chain(chain)}
            if parsed.action == "list":
                chains = [
                    _serialize_delegation_chain(chain)
                    for chain in manager.get_delegation_chain(params["twin_id"])
                ]
                return {"status": "success", "chains": chains}
            if parsed.action == "validate":
                allowed = manager.validate_chain(
                    params["twin_id"],
                    params["action_scope"],
                )
                return {"status": "success", "allowed": allowed}

            return {"status": "error", "message": f"Unknown hive delegate action: {parsed.action}"}
        except (
            ImportError,
            KeyError,
            OSError,
            PermissionError,
            RuntimeError,
            TypeError,
            ValueError,
        ) as exc:
            _log.error(f"[D-Governance URI] hive_delegate_handler error: {exc}")
            return {"status": "error", "message": str(exc)}

    async def _hive_revoke_handler(uri: str, params: dict | None = None) -> Any:
        try:
            manager = _get_delegation_manager()
            parsed = BOSUri.parse(uri)
            params = params or {}

            if parsed.action == "delegation":
                revoked = manager.revoke_delegation(params["chain_id"])
                return {"status": "success" if revoked else "error", "revoked": revoked}

            return {"status": "error", "message": f"Unknown hive revoke action: {parsed.action}"}
        except (ImportError, KeyError, OSError, RuntimeError, TypeError, ValueError) as exc:
            _log.error(f"[D-Governance URI] hive_revoke_handler error: {exc}")
            return {"status": "error", "message": str(exc)}

    async def _hive_deliberate_handler(uri: str, params: dict | None = None) -> Any:
        try:
            mod = importlib.import_module("organs.D_Governance.organs.collective_mind")
            collective = _get_deliberation()
            parsed = BOSUri.parse(uri)
            params = params or {}

            if parsed.action == "create_session":
                session = collective.create_session(
                    topic=params["topic"],
                    participant_twin_ids=params["participant_twin_ids"],
                    consensus_mode=mod.ConsensusMode(params.get("consensus_mode", "majority")),
                    anonymous=params.get("anonymous", False),
                )
                return {"status": "success", "session": _serialize_deliberation_session(session)}
            if parsed.action == "submit_proposal":
                submitted = collective.submit_proposal(
                    params["session_id"],
                    params["twin_id"],
                    params["content"],
                )
                if not submitted:
                    return {"status": "error", "message": "Unable to submit proposal"}
                session = collective.get_session(params["session_id"])
                proposal = session.proposals[-1] if session and session.proposals else None
                return {"status": "success", "proposal": _serialize_proposal(proposal)}
            if parsed.action == "vote":
                voted = collective.vote(
                    params["session_id"],
                    params["twin_id"],
                    params["proposal_id"],
                    mod.VoteType(params["vote_type"]),
                    weight=float(params.get("weight", 1.0)),
                )
                return {"status": "success" if voted else "error"}
            if parsed.action == "resolve":
                outcome = collective.resolve_session(params["session_id"])
                return {"status": "success", "outcome": _serialize_deliberation_outcome(outcome)}
            if parsed.action == "active":
                sessions = [
                    _serialize_deliberation_session(session)
                    for session in collective.get_active_sessions()
                ]
                return {"status": "success", "sessions": sessions}

            return {
                "status": "error",
                "message": f"Unknown hive deliberate action: {parsed.action}",
            }
        except (ImportError, KeyError, OSError, RuntimeError, TypeError, ValueError) as exc:
            _log.error(f"[D-Governance URI] hive_deliberate_handler error: {exc}")
            return {"status": "error", "message": str(exc)}

    async def _hive_federate_handler(uri: str, params: dict | None = None) -> Any:
        try:
            federated = _get_federated_learning()
            parsed = BOSUri.parse(uri)
            params = params or {}
            governance_scope = params.get("governance_scope", "family")
            if governance_scope not in {"family", "cluster"}:
                return {"status": "error", "message": "governance_scope must be one of: family, cluster"}

            approval_required = _cluster_approval_required_response(params)
            if approval_required is not None:
                return approval_required

            if parsed.action == "init_round":
                round_state = federated.init_round(params["participant_twin_ids"])
                return {
                    "status": "success",
                    "round": _serialize_federated_round(round_state),
                    "governance_scope": governance_scope,
                }
            if parsed.action == "submit_gradient":
                accepted = federated.submit_gradient(
                    params["round_id"],
                    params["twin_id"],
                    params.get("gradient"),
                )
                if not accepted:
                    return {"status": "error", "accepted": False, "governance_scope": governance_scope}
                return {"status": "success", "accepted": True, "governance_scope": governance_scope}
            if parsed.action == "status":
                round_status = federated.get_round_status(params["round_id"])
                if not round_status:
                    return {"status": "error", "message": "Federated round not found"}
                return {
                    "status": "success",
                    "round": round_status,
                    "governance_scope": governance_scope,
                }
            if parsed.action == "aggregate":
                aggregation = federated.aggregate_gradients(params["round_id"])
                if not aggregation:
                    return {"status": "error", "message": "Federated round has no gradients to aggregate"}
                return {
                    "status": "success",
                    "aggregation": aggregation,
                    "governance_scope": governance_scope,
                }
            if parsed.action == "apply":
                result = federated.apply_aggregation(
                    params["round_id"],
                    params["global_model"],
                )
                return {
                    "status": "success",
                    "result": result,
                    "governance_scope": governance_scope,
                }

            return {"status": "error", "message": f"Unknown hive federate action: {parsed.action}"}
        except (ImportError, KeyError, OSError, RuntimeError, TypeError, ValueError) as exc:
            _log.error(f"[D-Governance URI] hive_federate_handler error: {exc}")
            return {"status": "error", "message": str(exc)}

    async def _hive_insights_handler(uri: str, params: dict | None = None) -> Any:
        try:
            insights = _get_emergent_intelligence()
            parsed = BOSUri.parse(uri)
            params = params or {}

            if parsed.action == "detect":
                detected = insights.detect_insights(params.get("pattern_cluster", []))
                return {
                    "status": "success",
                    "insights": [_serialize_emergent_insight(insight) for insight in detected],
                }
            if parsed.action == "list":
                all_insights = insights.get_all_insights()
                return {
                    "status": "success",
                    "insights": [_serialize_emergent_insight(insight) for insight in all_insights],
                }
            if parsed.action == "recommend":
                recommendation = insights.generate_recommendation(insights.get_all_insights())
                return {"status": "success", "recommendation": recommendation}
            if parsed.action == "wisdom":
                score = insights.evaluate_collective_wisdom(params["deliberation_id"])
                return {"status": "success", "score": score}

            return {"status": "error", "message": f"Unknown hive insights action: {parsed.action}"}
        except (ImportError, KeyError, OSError, RuntimeError, TypeError, ValueError) as exc:
            _log.error(f"[D-Governance URI] hive_insights_handler error: {exc}")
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
                return {"status": "success", "emergency_status": status}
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
    router.register("hive", "members", _hive_members_handler)
    router.register("hive", "share", _hive_share_handler)
    router.register("hive", "delegate", _hive_delegate_handler)
    router.register("hive", "revoke", _hive_revoke_handler)
    router.register("hive", "deliberate", _hive_deliberate_handler)
    router.register("hive", "federate", _hive_federate_handler)
    router.register("hive", "insights", _hive_insights_handler)

    _log.info("[*] D-Governance domain resources registered")
