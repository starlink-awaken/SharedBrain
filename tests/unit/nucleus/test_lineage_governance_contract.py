from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Lineage Governance Contract ≡ Test
# 内涵 ≝ {Test, Lineage, Governance, Contract}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestLineageGovernanceContract)}
# 功能 ⊢ {Test_Lineage, Lineage_Governance, Governance_Init}
# =============================================================================


from nucleus.Z_Spore.interfaces.lineage_governance import (
    GovernanceAction,
    GovernanceStatus,
    InvalidGovernanceTransition,
    LineageRecord,
)
from nucleus.Z_Spore.interfaces.node_identity import NodeIdentity


def test_lineage_record_projects_node_identity_into_governed_lineage():
    """Lineage records should preserve shared identity and template metadata."""

    identity = NodeIdentity(
        node_id="worker-alpha",
        role_id="coder",
        owner_id="@Prime",
        parent_node_id="cockpit-root",
        run_mode="collective",
        risk_tier="high",
        governance_scope="work-hive",
        source_type="worker_context",
    )

    record = LineageRecord.from_node_identity(
        identity,
        template_id="work_assistant_v1",
        template_version="1.2.0",
        created_by="queen-governor",
        hive_id="work-hive",
    )

    assert record.node_id == "worker-alpha"
    assert record.owner_id == "@Prime"
    assert record.parent_node_id == "cockpit-root"
    assert record.template_id == "work_assistant_v1"
    assert record.template_version == "1.2.0"
    assert record.lineage_path == ["cockpit-root", "worker-alpha"]
    assert record.governance.status is GovernanceStatus.ACTIVE


def test_lineage_record_records_freeze_and_downgrade_history():
    """Governance actions should update state and append an auditable event history."""

    record = LineageRecord(
        node_id="steward-node",
        role_id="household-steward",
        owner_id="@Prime",
        parent_node_id="family-root",
        created_by="queen-governor",
        template_id="household_steward_v1",
    )

    freeze_event = record.record_action(
        GovernanceAction.FREEZE,
        actor_id="governance-core",
        reason="suspicious tool escalation",
    )
    downgrade_event = record.record_action(
        GovernanceAction.DOWNGRADE,
        actor_id="governance-core",
        reason="switch to safe advisory mode",
    )

    assert freeze_event.previous_status is GovernanceStatus.ACTIVE
    assert freeze_event.current_status is GovernanceStatus.FROZEN
    assert downgrade_event.previous_status is GovernanceStatus.FROZEN
    assert downgrade_event.current_status is GovernanceStatus.DEGRADED
    assert record.governance.status is GovernanceStatus.DEGRADED
    assert [event.action for event in record.governance.history] == [
        GovernanceAction.FREEZE,
        GovernanceAction.DOWNGRADE,
    ]


def test_reclaim_marks_record_terminal_and_blocks_further_actions():
    """Reclaimed lineage records should become terminal for later governance actions."""

    record = LineageRecord(
        node_id="assistant-node",
        role_id="digital-twin",
        owner_id="@Prime",
        created_by="queen-governor",
        template_id="digital_twin_v1",
    )

    reclaim_event = record.record_action(
        GovernanceAction.RECLAIM,
        actor_id="governance-core",
        reason="owner requested retirement",
    )

    assert reclaim_event.current_status is GovernanceStatus.RECLAIMED
    assert record.governance.is_terminal is True

    try:
        record.record_action(
            GovernanceAction.FREEZE,
            actor_id="governance-core",
            reason="should fail",
        )
    except InvalidGovernanceTransition as exc:
        assert "RECLAIMED" in str(exc)
    else:
        raise AssertionError("expected InvalidGovernanceTransition")
