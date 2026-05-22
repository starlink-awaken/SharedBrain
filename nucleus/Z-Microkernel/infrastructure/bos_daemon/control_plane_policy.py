from __future__ import annotations

"""
# ---
# Type: Module
# Status: ACTIVE
# Version: 1.0.0
# Authority: nucleus/Z-Microkernel/infrastructure/bos_daemon/AGENTS.md
# Layer: L3
# ---
"""

from typing import Any, cast

from nucleus.Z_Spore.interfaces.contracts import RolePolicyRecord
from nucleus.Z_Spore.interfaces.contracts.control_plane_work_items import (
    DecisionProposalRecord,
    DecisionRecord,
)

_EXECUTION_SCOPE_ALIAS = "bos://execution/*"
_HIGH_BLAST_RADII: frozenset[str] = frozenset({"cluster", "global", "system"})


def is_high_blast_operation(*, governance_scope: str, blast_radius: str) -> bool:
    normalized_scope = governance_scope.strip().lower()
    normalized_radius = blast_radius.strip().lower()
    return normalized_scope == "cluster" or normalized_radius in _HIGH_BLAST_RADII


def normalize_required_fields(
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


def normalize_control_plane_policies(
    policies: list[RolePolicyRecord],
    *,
    uri: str,
) -> list[RolePolicyRecord]:
    """Expand the execution-domain alias into the concrete runtime URI."""
    normalized: list[RolePolicyRecord] = []
    for policy in policies:
        if policy.get("resource") == _EXECUTION_SCOPE_ALIAS and uri.startswith("bos://execution/"):
            normalized.append(cast(RolePolicyRecord, {**policy, "resource": uri}))
        else:
            normalized.append(policy)
    return normalized


def _default_approval_ownership(*, ingress_surface: str) -> dict[str, str]:
    return {
        "truth_owner": "organs/D-Governance/organs/voting/approval_router.py",
        "runtime_owner": "nucleus/Z-Microkernel/infrastructure/bos_daemon/control_plane.py",
        "ingress_surface": ingress_surface,
    }


def _default_router_approval_ingress_surface(uri: str) -> str:
    if uri.startswith("bos://hive/federate/"):
        return "organs/D-Governance/organs/governance/routes/hive.py"
    if uri.startswith("bos://governance/approval/"):
        return "organs/D-Governance/organs/governance/routes/approval.py"
    if uri.startswith("bos://memory/"):
        return "organs/D-Memory/organs/uri_registrar.py"
    return "nucleus/Z-Microkernel/infrastructure/bos_daemon/control_plane.py"


def build_runtime_approval_proposal(
    *,
    uri: str,
    params: dict[str, Any],
    action: str,
    role_state: dict[str, Any],
    proposal_id: str,
    created_at: str,
) -> DecisionProposalRecord:
    return {
        "proposal_id": proposal_id,
        "work_id": f"gate:{uri}",
        "requested_by": str(role_state.get("current_worker", "unknown")),
        "summary": f"Approval required for {action} on {uri}",
        "created_at": created_at,
        "payload": {
            "uri": uri,
            "params": dict(params),
            "action": action,
            "role_state": dict(role_state),
            "required_fields": ["approval_receipt"],
            "ownership": _default_approval_ownership(
                ingress_surface="nucleus/Z-Microkernel/infrastructure/bos_daemon/control_plane.py"
            ),
        },
        "approval_required": True,
    }


def build_router_approval_proposal(
    *,
    uri: str,
    params: dict[str, Any],
    approval_result: dict[str, Any],
    created_at: str,
) -> DecisionProposalRecord:
    approval_type = str(approval_result.get("approval_type", ""))
    governance_scope = str(approval_result.get("governance_scope", ""))
    blast_radius = str(approval_result.get("blast_radius", ""))
    is_high_blast = is_high_blast_operation(
        governance_scope=governance_scope,
        blast_radius=blast_radius,
    )
    required_fields = normalize_required_fields(
        approval_result.get("required_fields", []),
        high_blast=is_high_blast,
        require_consent_ack=uri.startswith("bos://hive/federate/") and governance_scope == "cluster",
    )
    ownership = approval_result.get("ownership")
    ownership_payload = (
        dict(ownership)
        if isinstance(ownership, dict)
        else _default_approval_ownership(
            ingress_surface=_default_router_approval_ingress_surface(uri)
        )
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
    return {
        "proposal_id": str(approval_result.get("proposal_id", "")),
        "work_id": f"gate:{uri}",
        "requested_by": requested_by,
        "summary": summary or f"Approval required for {uri}{summary_scope}",
        "created_at": created_at,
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


def apply_approval_decision_params(
    *,
    params: dict[str, Any],
    required_fields: Any,
    decision_id: str,
) -> dict[str, Any]:
    resumed_params = dict(params)
    normalized_required_fields = (
        [field for field in required_fields if isinstance(field, str) and field]
        if isinstance(required_fields, list)
        else []
    )
    if "consent_acknowledged" in normalized_required_fields:
        resumed_params["consent_acknowledged"] = True
    if "approval_receipt" in normalized_required_fields:
        resumed_params["approval_receipt"] = decision_id
    return resumed_params


def build_approval_decision_record(
    *,
    proposal_id: str,
    work_id: str,
    decision: str,
    approver: str,
    reason: str,
    decided_at: str,
    decision_id: str,
    truth_request_id: str,
) -> DecisionRecord:
    return {
        "decision_id": decision_id,
        "proposal_id": proposal_id,
        "work_id": truth_request_id or work_id,
        "outcome": "approved" if decision == "approve" else "rejected",
        "approver": approver,
        "reason": reason,
        "decided_at": decided_at,
    }


def build_approval_resolution_payload(
    *,
    decision: str,
    proposal_id: str,
    decision_id: str,
    approver: str,
    reason: str,
    result: Any | None = None,
) -> dict[str, Any]:
    if decision == "approve":
        return {
            "status": "approved",
            "proposal_id": proposal_id,
            "decision_id": decision_id,
            "result": result if isinstance(result, dict) else {"raw": str(result)},
        }
    return {
        "status": "denied",
        "proposal_id": proposal_id,
        "decision_id": decision_id,
        "approver": approver,
        "reason": reason,
    }


__all__ = [
    "apply_approval_decision_params",
    "build_approval_decision_record",
    "build_approval_resolution_payload",
    "build_router_approval_proposal",
    "build_runtime_approval_proposal",
    "is_high_blast_operation",
    "normalize_control_plane_policies",
    "normalize_required_fields",
]
