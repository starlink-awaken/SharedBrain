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
# Test Role Skill Tool Assembly Contract ≡ Test
# 内涵 ≝ {Test, Role, Skill, Tool, Assembly, Contract}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestRoleSkillToolAssemblyContract)}
# 功能 ⊢ {Test_Role, Role_Skill, Skill_Init}
# =============================================================================


from nucleus.Z_Spore.interfaces.template_contracts import (
    assemble_node_from_templates,
    get_default_template_library,
)


def test_default_template_library_exposes_hive_templates() -> None:
    """The default library should seed the first hive and role templates."""

    library = get_default_template_library()

    role_template = library.get_role("queen_system_v1")
    hive_template = library.get_hive("family_hive_v1")

    assert role_template is not None
    assert hive_template is not None
    assert role_template.prototype_id == "evolver_v1"
    assert "queen_system_v1" in hive_template.default_role_templates
    assert "family_health_assistant_v1" in hive_template.default_role_templates


def test_template_assembly_merges_prototype_role_and_hive_defaults() -> None:
    """Template assembly should merge the three template layers in order."""

    library = get_default_template_library()
    role_template = library.get_role("digital_twin_v1")
    prototype_template = library.get_prototype("proxy_v1")
    hive_template = library.get_hive("personal_hive_v1")

    assert role_template is not None
    assert prototype_template is not None
    assert hive_template is not None

    spec = assemble_node_from_templates(
        role_template,
        prototype_template=prototype_template,
        hive_template=hive_template,
        created_by="queen-governor",
        parent_node_id="root-node",
        hive_id="personal-hive-001",
        governance_overrides={"runtime_permissions": {"copy": True}},
    )

    assert spec.role_id == "digital_twin"
    assert spec.template_id == "digital_twin_v1"
    assert spec.hive_id == "personal-hive-001"
    assert spec.owner_id == ""
    assert spec.skill_bundle == [
        "plan",
        "execute",
        "report",
        "decision_synthesis",
        "delegated_action",
    ]
    assert set(spec.tool_bundle) == {"calendar", "mail", "tasks", "calendar_events", "mail_inbox", "tasks_list"}
    assert spec.memory_mounts == [
        "shared/proxy",
        "personal/root",
        "personal/history",
        "personal/shared",
    ]
    assert spec.governance["scope"] == "personal"
    assert spec.governance["runtime_permissions"]["copy"] is True
    assert spec.identity_profile["prototype_id"] == "proxy_v1"
    assert spec.identity_profile["hive_template_id"] == "personal_hive_v1"
    assert spec.persona_profile["strategy"] == "risk-aware"


def test_template_assembly_projects_to_runtime_and_lineage_views() -> None:
    """Template assembly should still project into runtime and lineage carriers."""

    library = get_default_template_library()
    spec = library.build_node_assembly(
        "queen_system_v1",
        created_by="queen-governor",
        hive_template_id="family_hive_v1",
        hive_id="family-hive-001",
        parent_node_id="family-root",
    )

    ctx = spec.to_worker_context(
        worker_id="queen-worker",
        task_id="task-queen",
        mcp_endpoint="http://localhost:7421/mcp",
        soul_md_path="/repo/docs/archive/root_cleanup_20260428/SOUL.md",
        task_payload={"goal": "Spawn a family assistant", "target": "family"},
    )
    hive_node = spec.to_hive_node(node_id="queen-worker")
    lineage = spec.instantiate_lineage("queen-worker")

    assert ctx.template_id == "queen_system_v1"
    assert ctx.sovereignty_level == "queen"
    assert ctx.governance_scope == "family"
    assert hive_node.lineage["template_id"] == "queen_system_v1"
    assert hive_node.lineage["template_version"] == "1.0.0"
    assert lineage.template_id == "queen_system_v1"
    assert lineage.hive_id == "family-hive-001"
