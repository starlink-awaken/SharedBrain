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
# Test Lineage Compatibility Adapters ≡ Test
# 内涵 ≝ {Test, Lineage, Compatibility, Adapters}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestLineageCompatibilityAdapters)}
# 功能 ⊢ {Test_Lineage, Lineage_Compatibility, Compatibility_Init}
# =============================================================================


from nucleus.Z_Spore.interfaces.lineage_compat import (
    lineage_from_extension_manifest,
    lineage_from_possession_session,
    lineage_from_result_record,
    lineage_from_worker_context,
)
from nucleus.Z_Spore.interfaces.possession import PossessionSession
from nucleus.Z_Spore.interfaces.worker_context import WorkerContext

# D-Extension Phase 3: extension_interface depends on missing plugin_base
# extension_interface was moved to D-Extension but its dependency chain is incomplete
# This test requires ExtensionManifest which is blocked by D-Extension Phase 3
pytest = __import__('pytest')
pytest.skip("ExtensionManifest not available (D-Extension Phase 3 incomplete)", allow_module_level=True)

from organs.D_Execution.organs.extension_interface import ExtensionManifest


def test_lineage_from_worker_context_uses_collective_governance_surface():
    """WorkerContext adapter should map collective runtime state into lineage."""

    ctx = WorkerContext(
        worker_id="worker-42",
        role_id="work-assistant",
        task_id="task-42",
        mcp_endpoint="http://localhost:7421/mcp",
        soul_md_path="/repo/docs/archive/root_cleanup_20260428/SOUL.md",
        owner_id="@Prime",
        parent_node_id="cockpit-root",
        run_mode="collective",
        risk_tier="high",
        governance_scope="work-hive",
    )

    record = lineage_from_worker_context(
        ctx,
        template_id="work_assistant_v1",
        created_by="queen-governor",
    )

    assert record.node_id == "worker-42"
    assert record.role_id == "work-assistant"
    assert record.hive_id == "work-hive"
    assert record.lineage_path == ["cockpit-root", "worker-42"]


def test_lineage_from_worker_context_replays_governance_history_and_status():
    """WorkerContext adapter should project governance history into lineage state."""

    ctx = WorkerContext(
        worker_id="worker-77",
        role_id="work-assistant",
        task_id="task-77",
        mcp_endpoint="http://localhost:7421/mcp",
        soul_md_path="/repo/docs/archive/root_cleanup_20260428/SOUL.md",
        owner_id="@Prime",
        parent_node_id="cockpit-root",
        run_mode="collective",
        risk_tier="high",
        governance_scope="cockpit",
        governance_history=[
            {
                "action": "FREEZE",
                "actor_id": "governance-core",
                "reason": "manual freeze",
            },
            {
                "action": "DOWNGRADE",
                "actor_id": "governance-core",
                "reason": "safe mode",
            },
        ],
        governance_status="DEGRADED",
    )

    record = lineage_from_worker_context(
        ctx,
        template_id="work_assistant_v1",
        created_by="queen-governor",
    )

    assert record.governance.status.value == "DEGRADED"
    assert [event.action.value for event in record.governance.history] == ["FREEZE", "DOWNGRADE"]
    assert record.governance.history[-1].reason == "safe mode"


def test_lineage_from_possession_session_uses_possession_identity_defaults():
    """Possession adapter should preserve the possessed node's sovereignty chain."""

    session = PossessionSession(
        session_id="sess-99",
        role_id="digital-twin",
        soul_data={
            "identity": {
                "node_id": "laowang-twin",
                "owner": "@Prime",
                "parent_node_id": "prime-root",
                "risk_tier": "high",
                "governance_scope": "cockpit",
            }
        },
    )

    record = lineage_from_possession_session(
        session,
        template_id="digital_twin_v1",
        created_by="cockpit-operator",
    )

    assert record.node_id == "laowang-twin"
    assert record.role_id == "digital-twin"
    assert record.owner_id == "@Prime"
    assert record.hive_id == "cockpit"
    assert record.source_type == "possession_session"


def test_lineage_from_extension_manifest_normalizes_extension_runtime_identity():
    """Extension manifest adapter should expose governance-aware lineage records."""

    manifest = ExtensionManifest(
        extension_id="collective-ext",
        version="1.2.0",
        name="Collective Extension",
        description="Collective runtime aware extension",
        author="Test",
        capabilities=["analyze"],
        owner_id="@Prime",
        parent_node_id="work-root",
        run_mode="collective",
        risk_tier="medium",
        governance_scope="work-hive",
    )

    record = lineage_from_extension_manifest(
        manifest,
        role_id="collective-extension",
        created_by="extension-loader",
    )

    assert record.node_id == "collective-ext"
    assert record.role_id == "collective-extension"
    assert record.template_id == "collective-ext"
    assert record.template_version == "1.2.0"
    assert record.hive_id == "work-hive"
    assert record.source_type == "extension_manifest"


def test_lineage_from_result_record_uses_controller_node_as_parent() -> None:
    """Result-record adapter should project orchestration metadata into lineage."""

    record = lineage_from_result_record(
        {
            "worker_id": "worker-99",
            "orchestration_target": "agent_cli:review",
            "controller_node_id": "cockpit-root",
            "controller_session_id": "sess-99",
            "control_plane": "cockpit",
            "risk_tier": "high",
        }
    )

    assert record.node_id == "worker-99"
    assert record.role_id == "agent_cli:review"
    assert record.parent_node_id == "cockpit-root"
    assert record.governance_scope == "cockpit"
    assert record.hive_id == "cockpit"
    assert record.created_by == "sess-99"
    assert record.lineage_path == ["cockpit-root", "worker-99"]


def test_lineage_from_result_record_replays_governance_history() -> None:
    """Result-record adapter should project governance history and final status."""

    record = lineage_from_result_record(
        {
            "worker_id": "worker-100",
            "orchestration_target": "agent_cli:review",
            "governance_history": [
                {
                    "action": "FREEZE",
                    "actor_id": "governance-core",
                    "reason": "freeze first",
                },
                {
                    "action": "DOWNGRADE",
                    "actor_id": "governance-core",
                    "reason": "safe mode",
                },
            ],
            "governance_status": "DEGRADED",
        }
    )

    assert record.governance.status.value == "DEGRADED"
    assert [event.action.value for event in record.governance.history] == ["FREEZE", "DOWNGRADE"]
    assert record.governance.history[-1].reason == "safe mode"
