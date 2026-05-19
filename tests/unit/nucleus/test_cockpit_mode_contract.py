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
# Test Cockpit Mode Contract ≡ Test
# 内涵 ≝ {Test, Cockpit, Mode, Contract}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestCockpitModeContract)}
# 功能 ⊢ {Test_Cockpit, Cockpit_Mode, Mode_Init}
# =============================================================================


from nucleus.Z_Spore.interfaces.cockpit_mode import (
    CockpitBinding,
    apply_cockpit_binding,
    cockpit_binding_from_session,
    cockpit_surface_contract,
)
from nucleus.Z_Spore.interfaces.possession import PossessionSession
from nucleus.Z_Spore.interfaces.worker_context import WorkerContext


def test_cockpit_binding_from_session_uses_possession_identity_surface():
    """Cockpit binding should derive control-plane metadata from possession."""

    session = PossessionSession(
        session_id="sess-cockpit",
        role_id="digital-twin",
        soul_data={
            "identity": {
                "node_id": "laowang-cockpit",
                "owner": "@Prime",
                "hive_id": "personal-hive",
                "risk_tier": "high",
                "governance_scope": "cockpit",
                "sovereignty_level": "root-delegated",
                "cockpit_mode": True,
            }
        },
    )

    binding = cockpit_binding_from_session(session)

    assert binding.control_plane == "cockpit"
    assert binding.controller_session_id == "sess-cockpit"
    assert binding.controller_node_id == "laowang-cockpit"
    assert binding.owner_id == "@Prime"
    assert binding.hive_id == "personal-hive"
    assert binding.governance_scope == "cockpit"
    assert binding.sovereignty_level == "root-delegated"


def test_apply_cockpit_binding_projects_control_plane_onto_worker_context():
    """Applying cockpit binding should stamp a worker with controller metadata."""

    ctx = WorkerContext(
        worker_id="worker-cockpit",
        role_id="work-assistant",
        task_id="task-1",
        mcp_endpoint="http://localhost:7421/mcp",
        soul_md_path="/repo/docs/archive/root_cleanup_20260428/SOUL.md",
    )
    binding = CockpitBinding(
        controller_session_id="sess-cockpit",
        controller_node_id="laowang-cockpit",
        owner_id="@Prime",
        hive_id="personal-hive",
        governance_scope="cockpit",
        sovereignty_level="root-delegated",
        risk_tier="high",
    )

    projected = apply_cockpit_binding(ctx, binding)

    assert projected.owner_id == "@Prime"
    assert projected.parent_node_id == "laowang-cockpit"
    assert projected.hive_id == "personal-hive"
    assert projected.run_mode == "collective"
    assert projected.governance_scope == "cockpit"
    assert projected.sovereignty_level == "root-delegated"
    assert projected.control_plane == "cockpit"
    assert projected.controller_session_id == "sess-cockpit"
    assert projected.controller_node_id == "laowang-cockpit"


def test_cockpit_surface_contract_marks_control_surface_without_claiming_truth():
    """Cockpit surface should be explicit control ingress, not canonical truth."""

    binding = CockpitBinding(
        controller_session_id="sess-cockpit",
        controller_node_id="laowang-cockpit",
        owner_id="@Prime",
        hive_id="personal-hive",
        governance_scope="cockpit",
        sovereignty_level="root-delegated",
        risk_tier="high",
    )

    surface = cockpit_surface_contract(binding)

    assert surface.surface_role.value == "cockpit"
    assert surface.ingress_kind.value == "sovereign_control"
    assert surface.control_plane == "cockpit"
    assert surface.canonical_truth is False
    assert surface.allows_mutation() is True
