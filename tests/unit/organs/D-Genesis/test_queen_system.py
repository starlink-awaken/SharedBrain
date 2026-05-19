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
# Test Queen System ≡ Test
# 内涵 ≝ {Test, Queen, System}
# 外延 ≝ {e | e ∈ D-Genesis ∧ implements(e, TestQueenSystem)}
# 功能 ⊢ {Test_Queen, Queen_System, System_Init}
# =============================================================================



from organs.D_Genesis.organs.queen_system import QueenSystem


def test_spawn_role_materializes_assembly_and_lineage() -> None:
    """QueenSystem should materialize a role template into an auditable node."""

    queen = QueenSystem()
    result = queen.spawn_role(
        "queen_system_v1",
        created_by="queen-governor",
        hive_template_id="family_hive_v1",
        hive_id="family-hive-001",
        parent_node_id="family-root",
        node_id="queen-node-001",
    )

    assert result.node_id == "queen-node-001"
    assert result.role_template_id == "queen_system_v1"
    assert result.hive_template_id == "family_hive_v1"
    assert result.assembly.template_id == "queen_system_v1"
    assert result.assembly.sovereignty_level == "queen"
    assert result.assembly.hive_id == "family-hive-001"
    assert result.lineage.template_id == "queen_system_v1"
    assert result.lineage.hive_id == "family-hive-001"
    assert result.lineage.created_by == "queen-governor"
    assert result.role_template.governance["control_plane"] == "queen"


def test_spawn_hive_materializes_default_roles() -> None:
    """QueenSystem should spawn all default roles from a hive template."""

    queen = QueenSystem()
    results = queen.spawn_hive(
        "family_hive_v1",
        created_by="queen-governor",
        hive_id="family-hive-001",
        parent_node_id="family-root",
    )

    assert {result.role_template_id for result in results} == {
        "digital_steward_v1",
        "family_health_assistant_v1",
        "queen_system_v1",
    }
    assert all(result.assembly.hive_id == "family-hive-001" for result in results)
    assert all(result.lineage.hive_id == "family-hive-001" for result in results)
    assert any(result.role_template_id == "queen_system_v1" for result in results)


def test_describe_hive_template_exposes_defaults() -> None:
    """QueenSystem should expose hive template metadata for orchestration."""

    queen = QueenSystem()
    description = queen.describe_hive_template("work_hive_v1")

    assert description["template_id"] == "work_hive_v1"
    assert description["default_role_templates"] == [
        "work_assistant_v1",
        "digital_twin_v1",
        "queen_system_v1",
    ]


def test_describe_hive_linkage_exposes_personal_family_bridge() -> None:
    """QueenSystem should expose a linkage read model between personal and family hives."""

    queen = QueenSystem()
    linkage = queen.describe_hive_linkage()

    assert linkage["summary"]["personal_hive_template_id"] == "personal_hive_v1"
    assert linkage["summary"]["family_hive_template_id"] == "family_hive_v1"
    assert linkage["summary"]["shared_default_roles"] == []
    assert linkage["summary"]["shared_memory_mounts"] == []
    assert linkage["summary"]["bridge_role_template_ids"] == [
        "digital_twin_v1",
        "reserved_historian_v1",
        "digital_steward_v1",
        "family_health_assistant_v1",
        "queen_system_v1",
    ]
    assert linkage["linkage"]["control_path"][0]["to_role_template_id"] == "digital_steward_v1"
    assert linkage["linkage"]["control_path"][1]["to_role_template_id"] == "queen_system_v1"
