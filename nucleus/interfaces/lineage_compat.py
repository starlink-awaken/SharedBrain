from __future__ import annotations

"""
---
Type: Interface
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: nucleus/interfaces
Summary: "Compatibility adapters that project current runtime carriers into lineage governance records."
Authority: docs/20-architecture/protocols/lineage-governance-contract.md
Tags:
  - lineage
  - compatibility
  - adapters
  - governance
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Lineage Compat ≡ Module
# 内涵 ≝ {Lineage, Compat}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, LineageCompat)}
# 功能 ⊢ {Lineage_Compat, Init_Lineage, Validate_Compat}
# =============================================================================



from typing import Any

from nucleus.interfaces.lineage_governance import (
    GovernanceAction,
    GovernanceStatus,
    InvalidGovernanceTransition,
    LineageRecord,
)
from nucleus.interfaces.node_identity import NodeIdentity
from nucleus.interfaces.possession import PossessionSession
from nucleus.interfaces.worker_context import WorkerContext


def _coalesce_hive_id(explicit_hive_id: str, governance_scope: str) -> str:
    """Prefer explicit hive IDs but fall back to governance scope."""
    return explicit_hive_id or governance_scope


def lineage_from_worker_context(
    ctx: WorkerContext,
    *,
    template_id: str,
    created_by: str,
    template_version: str = "1.0.0",
    hive_id: str = "",
) -> LineageRecord:
    """Project a WorkerContext into a normalized lineage record."""
    identity = ctx.to_node_identity()
    lineage = LineageRecord.from_node_identity(
        identity,
        template_id=template_id,
        template_version=template_version,
        created_by=created_by,
        hive_id=_coalesce_hive_id(hive_id, ctx.governance_scope),
    )
    for item in list(ctx.governance_history):
        if not isinstance(item, dict):
            continue
        action_name = item.get("action")
        if not action_name:
            continue
        try:
            lineage.record_action(
                GovernanceAction(str(action_name)),
                actor_id=str(item.get("actor_id", created_by or "worker-context")),
                reason=str(item.get("reason", "projected governance history")),
                occurred_at=str(item.get("occurred_at")) if item.get("occurred_at") else None,
            )
        except (InvalidGovernanceTransition, ValueError):
            continue

    status_hint = str(ctx.governance_status).strip().upper()
    if status_hint and lineage.governance.status.value != status_hint:
        action_map = {
            GovernanceStatus.FROZEN.value: GovernanceAction.FREEZE,
            GovernanceStatus.DEGRADED.value: GovernanceAction.DOWNGRADE,
            GovernanceStatus.RECLAIMED.value: GovernanceAction.RECLAIM,
            GovernanceStatus.ACTIVE.value: GovernanceAction.RESTORE,
        }
        action = action_map.get(status_hint)
        if action:
            try:
                lineage.record_action(
                    action,
                    actor_id=created_by or "worker-context",
                    reason="projected governance status",
                )
            except InvalidGovernanceTransition:
                pass

    return lineage


def lineage_from_possession_session(
    session: PossessionSession,
    *,
    template_id: str,
    created_by: str,
    template_version: str = "1.0.0",
    hive_id: str = "",
) -> LineageRecord:
    """Project a PossessionSession into a normalized lineage record."""
    identity = session.to_node_identity()
    return LineageRecord.from_node_identity(
        identity,
        template_id=template_id,
        template_version=template_version,
        created_by=created_by,
        hive_id=_coalesce_hive_id(hive_id, identity.governance_scope),
    )


def lineage_from_extension_manifest(
    manifest: Any,
    *,
    role_id: str,
    created_by: str,
    template_id: str = "",
    hive_id: str = "",
) -> LineageRecord:
    """Project an extension manifest-like object into lineage governance."""
    identity = NodeIdentity(
        node_id=str(manifest.extension_id),
        role_id=role_id,
        owner_id=str(getattr(manifest, "owner_id", "")),
        parent_node_id=str(getattr(manifest, "parent_node_id", "")),
        run_mode=str(getattr(manifest, "run_mode", "collective")),
        risk_tier=str(getattr(manifest, "risk_tier", "standard")),
        governance_scope=str(getattr(manifest, "governance_scope", "")),
        source_type="extension_manifest",
    )
    return LineageRecord.from_node_identity(
        identity,
        template_id=template_id or str(manifest.extension_id),
        template_version=str(getattr(manifest, "version", "1.0.0")),
        created_by=created_by,
        hive_id=_coalesce_hive_id(hive_id, identity.governance_scope),
    )


def lineage_from_result_record(
    record: dict[str, Any],
    *,
    template_id: str = "runtime_result",
    created_by: str = "",
    template_version: str = "1.0.0",
    hive_id: str = "",
) -> LineageRecord:
    """Project a result/audit record into a lightweight lineage snapshot."""
    identity = NodeIdentity(
        node_id=str(record.get("worker_id", "")),
        role_id=str(
            record.get("role_id") or record.get("orchestration_target") or "collective-worker"
        ),
        owner_id=str(record.get("owner_id", "")),
        parent_node_id=str(record.get("parent_node_id") or record.get("controller_node_id", "")),
        session_id=str(record.get("controller_session_id", "")),
        run_mode="collective",
        risk_tier=str(record.get("risk_tier", "standard")),
        governance_scope=str(record.get("governance_scope") or record.get("control_plane", "")),
        source_type="task_result",
    )
    lineage = LineageRecord.from_node_identity(
        identity,
        template_id=template_id,
        template_version=template_version,
        created_by=created_by or str(record.get("controller_session_id", "") or "runtime-audit"),
        hive_id=_coalesce_hive_id(hive_id, identity.governance_scope),
    )

    history = record.get("governance_history", [])
    if isinstance(history, list):
        for item in history:
            if not isinstance(item, dict):
                continue
            action_name = item.get("action")
            if not action_name:
                continue
            try:
                lineage.record_action(
                    GovernanceAction(str(action_name)),
                    actor_id=str(item.get("actor_id", "runtime-audit")),
                    reason=str(item.get("reason", "projected governance history")),
                    occurred_at=str(item.get("occurred_at")) if item.get("occurred_at") else None,
                )
            except (InvalidGovernanceTransition, ValueError):
                continue

    status_hint = str(record.get("governance_status", "")).strip().upper()
    if status_hint and lineage.governance.status.value != status_hint:
        action_map = {
            GovernanceStatus.FROZEN.value: GovernanceAction.FREEZE,
            GovernanceStatus.DEGRADED.value: GovernanceAction.DOWNGRADE,
            GovernanceStatus.RECLAIMED.value: GovernanceAction.RECLAIM,
            GovernanceStatus.ACTIVE.value: GovernanceAction.RESTORE,
        }
        action = action_map.get(status_hint)
        if action:
            try:
                lineage.record_action(
                    action,
                    actor_id=created_by
                    or str(record.get("controller_session_id", "") or "runtime-audit"),
                    reason="projected governance status",
                )
            except InvalidGovernanceTransition:
                pass

    return lineage
