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

import inspect
import sqlite3
import uuid
from datetime import UTC, datetime
from typing import Any, Literal

from fastapi import APIRouter
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from nucleus.interfaces.contracts import RoleBindingStateRecord, RolePolicyRecord
from nucleus.interfaces.contracts.control_plane_work_items import (
    DecisionProposalRecord,
    DecisionRecord,
)
from nucleus.Z_Microkernel.syscall import RolePolicyGate

from . import api as _api  # noqa: E402  # module ref — must be after stdlib/third-party

router = APIRouter()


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
        "control_plane.gate.approval_required"
        if requires_approval
        else "control_plane.gate.denied"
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

    control_plane = params.pop("_control_plane", None)
    if control_plane is None:
        return None
    if not isinstance(control_plane, dict):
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
        return _api._error_response(
            "control_plane_invalid",
            "_control_plane.role_state must be an object",
            component="bos_daemon.rpc",
            detail={"uri": uri},
        )
    if not isinstance(policies, list) or any(not isinstance(p, dict) for p in policies):
        return _api._error_response(
            "control_plane_invalid",
            "_control_plane.policies must be a list of policy objects",
            component="bos_daemon.rpc",
            detail={"uri": uri},
        )
    if not isinstance(action, str) or not action:
        return _api._error_response(
            "control_plane_invalid",
            "_control_plane.action must be a non-empty string",
            component="bos_daemon.rpc",
            detail={"uri": uri},
        )

    typed_role_state: RoleBindingStateRecord = role_state
    typed_policies: list[RolePolicyRecord] = policies

    gate = RolePolicyGate()
    decision = gate.evaluate(
        typed_role_state,
        typed_policies,
        resource=uri,
        action=action,
    )
    if decision.allowed:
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
            },
            "approval_required": True,
        }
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
            status_code=202,
            content={
                "status": "approval_required",
                "proposal_id": proposal_id,
                "approval_type": decision.approval_type,
            },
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
# Approval submission
# ---------------------------------------------------------------------------


def _retrieve_proposal(proposal_id: str) -> dict[str, Any] | None:
    """Look up a pending approval proposal by ID from the durable message bridge."""
    bridge = _api._get_control_plane_bridge()
    for record in bridge.list_outbox(source_id="control-plane:daemon-gate"):
        if (
            record.get("topic") == "control_plane.proposals"
            and record.get("payload", {}).get("proposal_id") == proposal_id
        ):
            return record["payload"]
    return None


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
    proposal_data = _retrieve_proposal(req.proposal_id)
    if proposal_data is None:
        return JSONResponse(
            status_code=404,
            content=_api._error_response(
                "proposal_not_found",
                f"No pending proposal with id '{req.proposal_id}'",
                component="bos_daemon.approval",
            ),
        )

    bridge = _api._get_control_plane_bridge()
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
        bridge.stage_delivery(
            source_id=f"approver:{req.approver}",
            target_id="control-plane:daemon-gate",
            topic="control_plane.decisions",
            payload=dict(decision_record),
        )
    except (OSError, RuntimeError, TypeError, ValueError, sqlite3.Error) as exc:
        _api._log.warning("Failed to record approval decision: %s", exc)

    if req.decision == "approve":
        original = proposal_data.get("payload", {})
        uri = original.get("uri", "")
        params = original.get("params", {})

        router_inst = _api._get_router()
        if router_inst is None:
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
            return JSONResponse(
                status_code=500,
                content=_api._error_response(
                    "approval_execution_error",
                    str(exc),
                    component="bos_daemon.approval",
                    detail={"uri": uri, "proposal_id": req.proposal_id},
                ),
            )

        return JSONResponse(
            status_code=200,
            content={
                "status": "approved",
                "proposal_id": req.proposal_id,
                "decision_id": decision_id,
                "result": result if isinstance(result, dict) else {"raw": str(result)},
            },
        )

    return JSONResponse(
        status_code=200,
        content={
            "status": "denied",
            "proposal_id": req.proposal_id,
            "decision_id": decision_id,
        },
    )
