# ---
# domain: Z-Microkernel
# layer: infrastructure
# status: active
# ---
from __future__ import annotations

"""Control-plane gate, RolePolicyGate integration, and approval routing.

Extracted from ``api.py`` to isolate the governance / control-plane concern.
Handles role-policy evaluation for execution URIs and the approval proposal /
decision lifecycle.
"""

import asyncio
import inspect
import os
import sqlite3
import uuid
from datetime import UTC, datetime
from typing import Any, Literal, cast

from fastapi import APIRouter
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from nucleus.Z_Microkernel.syscall import RolePolicyGate
from nucleus.Z_Spore.interfaces.contracts import RoleBindingStateRecord, RolePolicyRecord
from nucleus.Z_Spore.interfaces.contracts.control_plane_work_items import (
    DecisionProposalRecord,
    DecisionRecord,
)

from . import api as _api  # noqa: E402  # module ref — must be after stdlib/third-party

router = APIRouter()
_approval_submit_lock = asyncio.Lock()
_approval_truth_router: Any = None
_EXECUTION_SCOPE_ALIAS = "bos://execution/*"
_CONTROL_PLANE_GATE_MODE_ENV = "BOS_CONTROL_PLANE_GATE_MODE"
_CONTROL_PLANE_GATE_OPT_IN = "opt_in"
_CONTROL_PLANE_GATE_DEFAULT_DENY = "default_deny"
_CONTROL_PLANE_TRUTH_COMMITTEE_ID = "daemon-gate"
_TRUTH_STATUS_APPROVED = "approved"
_TRUTH_STATUS_REJECTED = "rejected"
_TRUTH_STATUS_ROUTED = "routed"
_HIGH_BLAST_RADII: frozenset[str] = frozenset({"cluster", "global", "system"})


def _default_approval_ownership(*, ingress_surface: str) -> dict[str, str]:
    """Return the frozen ownership split for operator-visible approval journeys."""
    return {
        "truth_owner": "organs/D-Governance/organs/voting/approval_router.py",
        "runtime_owner": "nucleus/Z-Microkernel/infrastructure/bos_daemon/control_plane.py",
        "ingress_surface": ingress_surface,
    }


def _default_router_approval_ingress_surface(uri: str) -> str:
    """Infer a stable ingress surface for router-originated approval proposals."""
    if uri.startswith("bos://hive/federate/"):
        return "organs/D-Governance/organs/governance/routes/hive.py"
    if uri.startswith("bos://governance/approval/"):
        return "organs/D-Governance/organs/governance/routes/approval.py"
    if uri.startswith("bos://memory/"):
        return "organs/D-Memory/organs/uri_registrar.py"
    return "nucleus/Z-Microkernel/infrastructure/bos_daemon/control_plane.py"


def _is_high_blast_operation(*, governance_scope: str, blast_radius: str) -> bool:
    normalized_scope = governance_scope.strip().lower()
    normalized_radius = blast_radius.strip().lower()
    return normalized_scope == "cluster" or normalized_radius in _HIGH_BLAST_RADII


def _normalize_required_fields(
    required_fields: Any,
    *,
    high_blast: bool,
    require_consent_ack: bool,
) -> list[str]:
    if isinstance(required_fields, list):
        normalized = [field for field in required_fields if isinstance(field, str) and field]
    else:
        normalized = []
    if high_blast and "approval_receipt" not in normalized:
        normalized.append("approval_receipt")
    if require_consent_ack and "consent_acknowledged" not in normalized:
        normalized.append("consent_acknowledged")
    return normalized


def _get_approval_truth_router() -> Any:
    global _approval_truth_router
    if _approval_truth_router is None:
        from nucleus.Z_Microkernel.facades.governance_organs_facade import ApprovalRouter

        _approval_truth_router = ApprovalRouter()
    return _approval_truth_router


def _normalize_truth_request_id(value: Any) -> str | None:
    if not isinstance(value, str):
        return None
    stripped = value.strip()
    return stripped or None


def _serialize_truth_payload(proposal: dict[str, Any]) -> dict[str, Any]:
    payload = proposal.get("payload", {})
    params = payload.get("params", {})
    required_fields = payload.get("required_fields", [])
    ownership = payload.get("ownership", {})
    return {
        "proposal_id": proposal.get("proposal_id", ""),
        "work_id": proposal.get("work_id", ""),
        "summary": proposal.get("summary", ""),
        "uri": payload.get("uri", ""),
        "params": dict(params) if isinstance(params, dict) else {},
        "approval_type": payload.get("approval_type", ""),
        "governance_scope": payload.get("governance_scope", ""),
        "blast_radius": payload.get("blast_radius", ""),
        "required_fields": list(required_fields) if isinstance(required_fields, list) else [],
        "ownership": dict(ownership) if isinstance(ownership, dict) else {},
    }


def _ensure_truth_request_id(proposal: DecisionProposalRecord | dict[str, Any]) -> str:
    proposal_data = cast(dict[str, Any], proposal)
    truth_router = _get_approval_truth_router()
    payload = proposal_data.setdefault("payload", {})
    existing_request_id = _normalize_truth_request_id(payload.get("truth_request_id"))
    if existing_request_id is not None:
        existing_request = truth_router.get_request(existing_request_id)
        if existing_request is not None:
            return existing_request_id

    requester = (
        str(proposal_data.get("requested_by", "") or "").strip() or "control-plane:daemon-gate"
    )
    approval_type = str(payload.get("approval_type", "") or "").strip() or "control_plane"
    request = truth_router.submit_request(
        request_type=approval_type,
        payload=_serialize_truth_payload(proposal_data),
        requester=requester,
    )
    request_id = str(request.id)
    routed = truth_router.route_to_committee(request_id, _CONTROL_PLANE_TRUTH_COMMITTEE_ID)
    if routed is not True:
        raise RuntimeError(f"Failed to route canonical approval request {request_id}")
    payload["truth_request_id"] = request_id
    return request_id


def _sync_truth_decision(
    *,
    proposal: dict[str, Any],
    decision: Literal["approve", "deny"],
    approver: str,
    reason: str,
) -> str:
    truth_router = _get_approval_truth_router()
    truth_request_id = _ensure_truth_request_id(proposal)
    request = truth_router.get_request(truth_request_id)
    desired_status = _TRUTH_STATUS_APPROVED if decision == "approve" else _TRUTH_STATUS_REJECTED

    if request is not None and request.status == desired_status:
        return truth_request_id

    if request is not None and request.status == "pending":
        routed = truth_router.route_to_committee(truth_request_id, _CONTROL_PLANE_TRUTH_COMMITTEE_ID)
        if routed is not True:
            raise RuntimeError(f"Failed to route canonical approval request {truth_request_id}")
        request = truth_router.get_request(truth_request_id)

    if request is not None and request.status not in {_TRUTH_STATUS_ROUTED, desired_status}:
        raise RuntimeError(
            f"Canonical approval request {truth_request_id} is already in terminal state {request.status}"
        )

    decision_recorded = truth_router.record_decision(
        request_id=truth_request_id,
        decision=desired_status,
        reason=reason,
        approver=approver,
    )
    if decision_recorded is not True:
        raise RuntimeError(f"Failed to record canonical approval decision for {truth_request_id}")
    return truth_request_id


def _normalize_control_plane_policies(
    policies: list[RolePolicyRecord], *, uri: str
) -> list[RolePolicyRecord]:
    """Expand canonical execution-scope aliases into the concrete runtime URI.

    The control plane documents and client surfaces use ``bos://execution/*`` as a
    coarse execution-domain scope marker. ``RolePolicyGate`` intentionally keeps
    BOS-URI wildcard matching strict and single-segment, so the daemon normalizes
    this alias before evaluation instead of widening the global matcher.
    """
    normalized: list[RolePolicyRecord] = []
    for policy in policies:
        if policy.get("resource") == _EXECUTION_SCOPE_ALIAS and uri.startswith("bos://execution/"):
            normalized.append(cast(RolePolicyRecord, {**policy, "resource": uri}))
        else:
            normalized.append(policy)
    return normalized


def _record_control_plane_gate_metrics(*, outcome: str, block_type: str | None = None) -> None:
    collector = _api.get_metrics_collector()
    collector.inc("bos_control_plane_gate_decisions_total", labels={"outcome": outcome})
    if block_type:
        collector.inc(
            "bos_control_plane_governance_blocks_total",
            labels={"block_type": block_type},
        )


def _record_continuity_signal(signal: str) -> None:
    _api.get_metrics_collector().inc(
        "bos_control_plane_continuity_signals_total",
        labels={"signal": signal},
    )


def _parse_iso_age_seconds(created_at: Any, *, now: datetime) -> float:
    if not isinstance(created_at, str) or not created_at:
        return 0.0
    try:
        created = datetime.fromisoformat(created_at)
    except ValueError:
        return 0.0
    if created.tzinfo is None:
        created = created.replace(tzinfo=UTC)
    return max(0.0, (now - created).total_seconds())


def _approval_latency_seconds(proposal: dict[str, Any], *, now: datetime) -> float:
    return _parse_iso_age_seconds(proposal.get("created_at"), now=now)


def _failure_class_from_reason(reason: Any) -> str:
    raw = str(reason or "").strip().lower()
    if not raw:
        return "unknown"
    token = raw.split(":", 1)[0].replace(" ", "_").replace("-", "_")
    normalized = "".join(ch for ch in token if ch.isalnum() or ch == "_")
    return normalized or "unknown"


def get_control_plane_observability() -> dict[str, Any]:
    """Return queue/retry/failure/block telemetry for operator status surfaces."""
    bridge = _api._get_control_plane_bridge()
    now = datetime.now(UTC)

    queued_proposals = [
        record
        for record in bridge.list_outbox(statuses={"queued"})
        if record.get("topic") == "control_plane.proposals"
    ]
    queue_ages = [_parse_iso_age_seconds(record.get("created_at"), now=now) for record in queued_proposals]
    oldest_queue_age = max(queue_ages, default=0.0)
    avg_queue_age = (sum(queue_ages) / len(queue_ages)) if queue_ages else 0.0

    retry_records = bridge.list_retries()
    max_retry_attempt = max(
        (int(record.get("attempt_count", 0)) for record in retry_records),
        default=0,
    )

    dead_letter_records = bridge.list_dead_letters()
    control_plane_dead_letters = [
        record
        for record in dead_letter_records
        if str(record.get("topic", "")).startswith("control_plane.")
    ]
    failure_classes: dict[str, int] = {}
    for record in control_plane_dead_letters:
        failure_class = _failure_class_from_reason(record.get("reason"))
        failure_classes[failure_class] = failure_classes.get(failure_class, 0) + 1

    collector = _api.get_metrics_collector()
    gate_total = collector.get_counter_sum("bos_control_plane_gate_decisions_total")
    blocked_total = collector.get_counter_sum("bos_control_plane_governance_blocks_total")
    block_rate = blocked_total / gate_total if gate_total else 0.0

    return {
        "queue": {
            "pending_proposals": len(queued_proposals),
            "oldest_pending_age_seconds": oldest_queue_age,
            "avg_pending_age_seconds": avg_queue_age,
        },
        "retries": {
            "total": len(retry_records),
            "max_attempt_count": max_retry_attempt,
        },
        "failures": {
            "total_dead_letters": len(control_plane_dead_letters),
            "classes": failure_classes,
        },
        "gate": {
            "decisions_total": gate_total,
            "blocked_total": blocked_total,
            "approval_required_total": collector.get_value(
                "bos_control_plane_governance_blocks_total",
                labels={"block_type": "approval_required"},
            ),
            "denied_total": collector.get_value(
                "bos_control_plane_governance_blocks_total",
                labels={"block_type": "denied"},
            ),
            "missing_envelope_total": collector.get_value(
                "bos_control_plane_governance_blocks_total",
                labels={"block_type": "missing_envelope"},
            ),
            "invalid_control_plane_total": collector.get_value(
                "bos_control_plane_governance_blocks_total",
                labels={"block_type": "invalid_control_plane"},
            ),
            "block_rate": block_rate,
        },
    }


def _get_control_plane_gate_mode() -> str:
    """Return the active daemon gate posture."""
    raw_value = os.environ.get(_CONTROL_PLANE_GATE_MODE_ENV, _CONTROL_PLANE_GATE_OPT_IN)
    gate_mode = str(raw_value).strip().lower()
    if gate_mode == _CONTROL_PLANE_GATE_DEFAULT_DENY:
        return _CONTROL_PLANE_GATE_DEFAULT_DENY
    return _CONTROL_PLANE_GATE_OPT_IN


# ---------------------------------------------------------------------------
# Request model
# ---------------------------------------------------------------------------


class ApprovalSubmitRequest(BaseModel):
    proposal_id: str
    decision: Literal["approve", "deny"]
    approver: str
    reason: str


# ---------------------------------------------------------------------------
# Gate helpers
# ---------------------------------------------------------------------------


def _record_control_plane_gate_decision(
    *,
    uri: str,
    action: str,
    role_state: RoleBindingStateRecord,
    decision_effect: str,
    decision_reason: str,
    requires_approval: bool,
    approval_type: str,
) -> None:
    target_id = (
        "governance:approval-router"
        if requires_approval
        else f"role:{role_state.get('role_id', 'unknown')}"
    )
    topic = (
        "control_plane.gate.approval_required" if requires_approval else "control_plane.gate.denied"
    )
    payload = {
        "uri": uri,
        "action": action,
        "role_state": dict(role_state),
        "decision": {
            "effect": decision_effect,
            "reason": decision_reason,
            "requires_approval": requires_approval,
            "approval_type": approval_type,
        },
    }
    _api._get_control_plane_bridge().stage_delivery(
        source_id="control-plane:daemon-gate",
        target_id=target_id,
        topic=topic,
        payload=payload,
        correlation_id=role_state.get("session_id") or "",
    )


def _maybe_gate_control_plane_execution(
    uri: str,
    params: dict[str, Any],
) -> JSONResponse | dict[str, Any] | None:
    """Apply an optional control-plane role gate for execution URIs.

    The gate is deliberately opt-in: only requests targeting ``bos://execution/*``
    that carry a ``_control_plane`` envelope are evaluated.
    """
    if not uri.startswith("bos://execution/"):
        return None

    gate_mode = _get_control_plane_gate_mode()
    control_plane = params.pop("_control_plane", None)
    if control_plane is None:
        if gate_mode == _CONTROL_PLANE_GATE_DEFAULT_DENY:
            _record_control_plane_gate_metrics(
                outcome="denied",
                block_type="missing_envelope",
            )
            return JSONResponse(
                status_code=403,
                content=_api._error_response(
                    "control_plane_required",
                    "Execution RPC requires _control_plane envelope when gate_mode=default_deny",
                    component="bos_daemon.rpc",
                    detail={
                        "uri": uri,
                        "gate_mode": gate_mode,
                        "default_behavior_without_envelope": "deny",
                    },
                ),
            )
        _record_control_plane_gate_metrics(outcome="allowed")
        return None
    if not isinstance(control_plane, dict):
        _record_control_plane_gate_metrics(
            outcome="denied",
            block_type="invalid_control_plane",
        )
        return _api._error_response(
            "control_plane_invalid",
            "_control_plane must be an object",
            component="bos_daemon.rpc",
            detail={"uri": uri},
        )

    role_state = control_plane.get("role_state")
    policies = control_plane.get("policies", [])
    action = control_plane.get("action", "call")

    if not isinstance(role_state, dict):
        _record_control_plane_gate_metrics(
            outcome="denied",
            block_type="invalid_control_plane",
        )
        return _api._error_response(
            "control_plane_invalid",
            "_control_plane.role_state must be an object",
            component="bos_daemon.rpc",
            detail={"uri": uri},
        )
    if not isinstance(policies, list) or any(not isinstance(p, dict) for p in policies):
        _record_control_plane_gate_metrics(
            outcome="denied",
            block_type="invalid_control_plane",
        )
        return _api._error_response(
            "control_plane_invalid",
            "_control_plane.policies must be a list of policy objects",
            component="bos_daemon.rpc",
            detail={"uri": uri},
        )
    if not isinstance(action, str) or not action:
        _record_control_plane_gate_metrics(
            outcome="denied",
            block_type="invalid_control_plane",
        )
        return _api._error_response(
            "control_plane_invalid",
            "_control_plane.action must be a non-empty string",
            component="bos_daemon.rpc",
            detail={"uri": uri},
        )

    typed_role_state = cast(RoleBindingStateRecord, role_state)
    typed_policies = _normalize_control_plane_policies(cast(list[RolePolicyRecord], policies), uri=uri)

    gate = RolePolicyGate()
    decision = gate.evaluate(
        typed_role_state,
        typed_policies,
        resource=uri,
        action=action,
    )
    if decision.allowed:
        _record_control_plane_gate_metrics(outcome="allowed")
        return None

    try:
        _record_control_plane_gate_decision(
            uri=uri,
            action=action,
            role_state=typed_role_state,
            decision_effect=decision.effect,
            decision_reason=decision.reason,
            requires_approval=decision.requires_approval,
            approval_type=decision.approval_type,
        )
    except (OSError, RuntimeError, TypeError, ValueError, sqlite3.Error) as exc:
        _api._log.warning("Failed to record control-plane gate decision for %s: %s", uri, exc)

    if decision.requires_approval:
        _record_control_plane_gate_metrics(
            outcome="approval_required",
            block_type="approval_required",
        )
        required_fields = ["approval_receipt"]
        proposal_id = str(uuid.uuid4())
        now = datetime.now(UTC).isoformat()
        proposal: DecisionProposalRecord = {
            "proposal_id": proposal_id,
            "work_id": f"gate:{uri}",
            "requested_by": role_state.get("current_worker", "unknown"),
            "summary": f"Approval required for {action} on {uri}",
            "created_at": now,
            "payload": {
                "uri": uri,
                "params": dict(params),
                "action": action,
                "role_state": dict(role_state),
                "required_fields": required_fields,
                "ownership": _default_approval_ownership(
                    ingress_surface="nucleus/Z-Microkernel/infrastructure/bos_daemon/control_plane.py"
                ),
            },
            "approval_required": True,
        }
        try:
            _ensure_truth_request_id(proposal)
        except RuntimeError as exc:
            return JSONResponse(
                status_code=503,
                content=_api._error_response(
                    "approval_truth_sync_error",
                    "Failed to synchronize canonical approval request",
                    component="bos_daemon.approval",
                    detail={"uri": uri, "error": str(exc)},
                ),
            )
        try:
            _api._get_control_plane_bridge().stage_delivery(
                source_id="control-plane:daemon-gate",
                target_id="governance:approval-router",
                topic="control_plane.proposals",
                payload=dict(proposal),
                correlation_id=role_state.get("session_id") or "",
            )
        except (OSError, RuntimeError, TypeError, ValueError, sqlite3.Error) as exc:
            _api._log.warning("Failed to stage approval proposal for %s: %s", uri, exc)
            return JSONResponse(
                status_code=503,
                content=_api._error_response(
                    "approval_persistence_error",
                    "Failed to persist approval proposal",
                    component="bos_daemon.approval",
                    detail={"uri": uri, "action": action},
                ),
            )

        return JSONResponse(
            status_code=202,
            content={
                "status": "approval_required",
                "proposal_id": proposal_id,
                "approval_type": decision.approval_type,
                "required_fields": required_fields,
                "ownership": proposal["payload"]["ownership"],
            },
        )

    _record_control_plane_gate_metrics(
        outcome="denied",
        block_type="denied",
    )
    return JSONResponse(
        status_code=403,
        content=_api._error_response(
            "role_policy_denied",
            decision.reason,
            component="bos_daemon.rpc",
            detail={
                "uri": uri,
                "action": action,
                "effect": decision.effect,
                "role_id": role_state.get("role_id"),
            },
        ),
    )


# ---------------------------------------------------------------------------
# Approval submission / router-level resume proposals
# ---------------------------------------------------------------------------


def get_control_plane_posture() -> dict[str, Any]:
    """Return the frozen daemon control-plane posture for docs and health surfaces."""
    gate_mode = _get_control_plane_gate_mode()
    default_behavior_without_envelope = (
        "deny" if gate_mode == _CONTROL_PLANE_GATE_DEFAULT_DENY else "pass_through"
    )
    return {
        "status": "healthy",
        "gate_mode": gate_mode,
        "governance_gate_mode": gate_mode,
        "gate_enabled": True,
        "scope": "bos://execution/*",
        "default_behavior_without_envelope": default_behavior_without_envelope,
        "execution_fallback_mode": "explicit_only",
        "allowed_fallback_uris": ["bos://execution/swarm/governance_action"],
        "observability": get_control_plane_observability(),
    }


def stage_router_approval_proposal(
    *,
    uri: str,
    params: dict[str, Any],
    approval_result: dict[str, Any],
) -> None:
    """Persist a router-originated approval request for later `/approval/submit` replay."""
    proposal_id = approval_result.get("proposal_id")
    if not isinstance(proposal_id, str) or not proposal_id:
        return

    approval_type = str(approval_result.get("approval_type", ""))
    governance_scope = str(approval_result.get("governance_scope", ""))
    blast_radius = str(approval_result.get("blast_radius", ""))
    is_high_blast = _is_high_blast_operation(
        governance_scope=governance_scope,
        blast_radius=blast_radius,
    )
    required_fields = _normalize_required_fields(
        approval_result.get("required_fields", []),
        high_blast=is_high_blast,
        require_consent_ack=uri.startswith("bos://hive/federate/") and governance_scope == "cluster",
    )
    ownership = approval_result.get("ownership")
    ownership_payload = (
        dict(ownership)
        if isinstance(ownership, dict)
        else _default_approval_ownership(ingress_surface=_default_router_approval_ingress_surface(uri))
    )
    requested_by = str(approval_result.get("requested_by", "") or "").strip()
    if not requested_by:
        if uri.startswith("bos://hive/federate/"):
            requested_by = "governance:hive-federation"
        elif uri.startswith("bos://memory/"):
            requested_by = "memory:legacy-continuity"
        else:
            requested_by = "router"
    summary = str(approval_result.get("summary", "") or "").strip()
    summary_scope = f" ({governance_scope})" if governance_scope else ""
    is_continuity_requested = requested_by == "memory:legacy-continuity"
    proposal: DecisionProposalRecord = {
        "proposal_id": proposal_id,
        "work_id": f"gate:{uri}",
        "requested_by": requested_by,
        "summary": summary or f"Approval required for {uri}{summary_scope}",
        "created_at": datetime.now(UTC).isoformat(),
        "payload": {
            "uri": uri,
            "params": dict(params),
            "approval_type": approval_type,
            "governance_scope": governance_scope,
            "blast_radius": blast_radius,
            "required_fields": required_fields,
            "ownership": ownership_payload,
        },
        "approval_required": True,
    }
    _ensure_truth_request_id(proposal)
    _api._get_control_plane_bridge().stage_delivery(
        source_id=requested_by,
        target_id="governance:approval-router",
        topic="control_plane.proposals",
        payload=dict(proposal),
    )
    if is_continuity_requested:
        _record_continuity_signal("proposal_staged")


def _retrieve_proposal_record(proposal_id: str) -> dict[str, Any] | None:
    """Look up a queued approval proposal record by ID from the durable message bridge."""
    bridge = _api._get_control_plane_bridge()
    for record in bridge.list_outbox(statuses={"queued"}):
        if (
            record.get("topic") == "control_plane.proposals"
            and record.get("payload", {}).get("proposal_id") == proposal_id
        ):
            return cast(dict[str, Any], record)
    return None


def _retrieve_proposal(proposal_id: str) -> dict[str, Any] | None:
    record = _retrieve_proposal_record(proposal_id)
    if record is None:
        return None
    payload = record.get("payload")
    if isinstance(payload, dict):
        return payload
    return None


def _serialize_pending_proposal(proposal: dict[str, Any]) -> dict[str, Any]:
    payload = proposal.get("payload", {})
    ownership = payload.get("ownership")
    return {
        "proposal_id": proposal.get("proposal_id", ""),
        "work_id": proposal.get("work_id", ""),
        "requested_by": proposal.get("requested_by", ""),
        "summary": proposal.get("summary", ""),
        "created_at": proposal.get("created_at", ""),
        "uri": payload.get("uri", ""),
        "approval_type": payload.get("approval_type", ""),
        "governance_scope": payload.get("governance_scope", ""),
        "blast_radius": payload.get("blast_radius", ""),
        "required_fields": list(payload.get("required_fields", []))
        if isinstance(payload.get("required_fields"), list)
        else [],
        "ownership": dict(ownership) if isinstance(ownership, dict) else {},
    }


def _list_pending_proposals(*, limit: int = 20) -> list[dict[str, Any]]:
    bridge = _api._get_control_plane_bridge()
    proposals: list[dict[str, Any]] = []
    for record in bridge.list_outbox(statuses={"queued"}):
        if record.get("topic") != "control_plane.proposals":
            continue
        proposal = record.get("payload", {})
        if isinstance(proposal, dict):
            proposals.append(_serialize_pending_proposal(proposal))
    return proposals[: max(limit, 0)]


def _proposal_has_decision(proposal_id: str) -> bool:
    bridge = _api._get_control_plane_bridge()
    return any(
        record.get("topic") == "control_plane.decisions"
        and record.get("payload", {}).get("proposal_id") == proposal_id
        for record in bridge.list_outbox()
    )


@router.get(
    "/approval/pending",
    summary="List pending approval proposals",
    description="Return currently queued approval proposals from the control-plane bridge.",
    tags=["Governance"],
)
async def approval_pending(limit: int = 20) -> JSONResponse:
    approvals = _list_pending_proposals(limit=limit)
    return JSONResponse(
        status_code=200,
        content={"status": "success", "approvals": approvals, "count": len(approvals)},
    )


@router.get(
    "/approval/pending/{proposal_id}",
    summary="Show a pending approval proposal",
    description="Return the details of a single queued approval proposal by id.",
    tags=["Governance"],
)
async def approval_pending_show(proposal_id: str) -> JSONResponse:
    proposal = _retrieve_proposal(proposal_id)
    if proposal is None:
        return JSONResponse(
            status_code=404,
            content=_api._error_response(
                "proposal_not_found",
                f"No pending proposal with id '{proposal_id}'",
                component="bos_daemon.approval",
            ),
        )
    return JSONResponse(
        status_code=200,
        content={"status": "success", "proposal": _serialize_pending_proposal(proposal)},
    )


@router.post(
    "/approval/submit",
    summary="Submit an approval or denial for a pending proposal",
    description=(
        "Resolve a pending control-plane proposal created when an RPC request "
        "triggered a ``require_approval`` gate decision (HTTP 202). "
        "On approval the original request is executed and its result returned. "
        "On denial a rejection record is persisted and the caller receives a "
        "denial acknowledgement."
    ),
    tags=["Governance"],
)
async def approval_submit(req: ApprovalSubmitRequest) -> JSONResponse:
    """Accept or reject a pending approval proposal."""
    async with _approval_submit_lock:
        if _proposal_has_decision(req.proposal_id):
            return JSONResponse(
                status_code=409,
                content=_api._error_response(
                    "proposal_already_decided",
                    f"Proposal '{req.proposal_id}' has already been decided",
                    component="bos_daemon.approval",
                ),
            )

        proposal_record = _retrieve_proposal_record(req.proposal_id)
        if proposal_record is None:
            return JSONResponse(
                status_code=404,
                content=_api._error_response(
                    "proposal_not_found",
                    f"No pending proposal with id '{req.proposal_id}'",
                    component="bos_daemon.approval",
                ),
            )

        bridge = _api._get_control_plane_bridge()
        proposal_data = proposal_record["payload"]
        continuity_requested = (
            str(proposal_data.get("requested_by", "") or "").strip() == "memory:legacy-continuity"
        )
        now = datetime.now(UTC).isoformat()
        decision_id = str(uuid.uuid4())

        decision_record: DecisionRecord = {
            "decision_id": decision_id,
            "proposal_id": req.proposal_id,
            "work_id": proposal_data.get("work_id", ""),
            "outcome": "approved" if req.decision == "approve" else "rejected",
            "approver": req.approver,
            "reason": req.reason,
            "decided_at": now,
        }

        try:
            truth_request_id = _sync_truth_decision(
                proposal=proposal_data,
                decision=req.decision,
                approver=req.approver,
                reason=req.reason,
            )
        except (RuntimeError, TypeError, ValueError) as exc:
            _api._log.warning("Failed to synchronize canonical approval truth: %s", exc)
            return JSONResponse(
                status_code=503,
                content=_api._error_response(
                    "approval_truth_sync_error",
                    "Failed to synchronize canonical approval truth",
                    component="bos_daemon.approval",
                    detail={"proposal_id": req.proposal_id, "error": str(exc)},
                ),
            )
        decision_record["work_id"] = truth_request_id

        try:
            bridge.stage_delivery(
                source_id=f"approver:{req.approver}",
                target_id="control-plane:daemon-gate",
                topic="control_plane.decisions",
                payload=dict(decision_record),
            )
        except (OSError, RuntimeError, TypeError, ValueError, sqlite3.Error) as exc:
            _api._log.warning("Failed to record approval decision: %s", exc)
            return JSONResponse(
                status_code=503,
                content=_api._error_response(
                    "approval_persistence_error",
                    "Failed to persist approval decision",
                    component="bos_daemon.approval",
                    detail={"proposal_id": req.proposal_id, "truth_request_id": truth_request_id},
                ),
            )

        try:
            bridge.ack_delivery(
                message_id=proposal_record["message_id"],
                target_id="governance:approval-router",
            )
        except (KeyError, OSError, RuntimeError, TypeError, ValueError, sqlite3.Error) as exc:
            _api._log.warning(
                "Failed to acknowledge approval proposal %s: %s", req.proposal_id, exc
            )

    collector = _api.get_metrics_collector()
    submission_outcome = "approved" if req.decision == "approve" else "denied"
    collector.inc(
        "bos_control_plane_approval_submissions_total",
        labels={"outcome": submission_outcome},
    )
    collector.observe(
        "bos_control_plane_approval_latency_seconds",
        _approval_latency_seconds(proposal_data, now=datetime.now(UTC)),
        labels={"outcome": submission_outcome},
    )

    if req.decision == "approve":
        original = proposal_data.get("payload", {})
        uri = original.get("uri", "")
        params = dict(original.get("params", {}))
        required_fields = original.get("required_fields", [])
        normalized_required_fields = (
            [field for field in required_fields if isinstance(field, str) and field]
            if isinstance(required_fields, list)
            else []
        )
        if "consent_acknowledged" in normalized_required_fields:
            params["consent_acknowledged"] = True
        if "approval_receipt" in normalized_required_fields:
            params["approval_receipt"] = decision_id

        router_inst = _api._get_router()
        if router_inst is None:
            if continuity_requested:
                _record_continuity_signal("dispatch_failed")
            return JSONResponse(
                status_code=503,
                content=_api._error_response(
                    "router_unavailable",
                    "Router subsystem unavailable",
                    component="bos_daemon.approval",
                    hint="Verify ProjectPaths and core nucleus availability.",
                ),
            )

        try:
            result = router_inst.call(uri, params)
            if inspect.isawaitable(result):
                result = await result
        except Exception as exc:  # noqa: BLE001
            if continuity_requested:
                _record_continuity_signal("dispatch_failed")
            return JSONResponse(
                status_code=500,
                content=_api._error_response(
                    "approval_execution_error",
                    str(exc),
                    component="bos_daemon.approval",
                    detail={"uri": uri, "proposal_id": req.proposal_id},
                ),
            )

        if isinstance(result, dict) and result.get("status") == "approval_required":
            stage_router_approval_proposal(uri=uri, params=params, approval_result=result)
            return JSONResponse(
                status_code=202,
                content=result,
            )

        if continuity_requested:
            _record_continuity_signal("dispatch_succeeded")

        return JSONResponse(
            status_code=200,
            content={
                "status": "approved",
                "proposal_id": req.proposal_id,
                "decision_id": decision_id,
                "result": result if isinstance(result, dict) else {"raw": str(result)},
            },
        )

    if continuity_requested:
        _record_continuity_signal("denied")
    return JSONResponse(
        status_code=200,
        content={
            "status": "denied",
            "proposal_id": req.proposal_id,
            "decision_id": decision_id,
            "approver": req.approver,
            "reason": req.reason,
        },
    )
