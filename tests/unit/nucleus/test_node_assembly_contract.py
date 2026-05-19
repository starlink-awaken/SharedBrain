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
# Test Node Assembly Contract ≡ Test
# 内涵 ≝ {Test, Node, Assembly, Contract}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestNodeAssemblyContract)}
# 功能 ⊢ {Test_Node, Node_Assembly, Assembly_Init}
# =============================================================================


from datetime import UTC, datetime

from nucleus.Z_Spore.interfaces.memory_mount import MemoryMount
from nucleus.Z_Spore.interfaces.node_assembly import (
    assemble_node_from_agent_role,
    assemble_node_from_profile,
)
from nucleus.Z_Spore.interfaces.role_registry import AgentRole
from organs.D_Memory.organs.role_profile import (
    Permissions,
    Personality,
    RoleProfile,
    RoleState,
    RoleType,
)


def test_assemble_node_from_agent_role_builds_runtime_ready_spec():
    """AgentRole assembly should normalize mounts, governance, and runtime defaults."""

    role = AgentRole(
        role_id="digital-twin",
        version="1.2.0",
        persona="Prime digital twin",
        capabilities=["plan", "delegate"],
        constraints=["stay-aligned"],
        owner_id="@Prime",
        assembly_contract={
            "identity_profile": {
                "role_id": "digital-twin",
                "name": "Laowang Twin",
                "owner_id": "@Prime",
            },
            "persona_profile": {"tone": "calm"},
            "skill_bundle": ["plan", "delegate"],
            "tool_bundle": ["search", "write"],
            "governance": {
                "constraints": ["stay-aligned"],
                "risk_tier": "high",
                "scope": "work-governance",
                "sovereignty_level": "root-delegated",
                "status": "ACTIVE",
                "history": [
                    {
                        "action": "RESTORE",
                        "actor_id": "queen-governor",
                        "reason": "assembly bootstrap",
                    }
                ],
            },
        },
    )
    mounts = [
        MemoryMount(mount_type="shared", mount_id="shared:org", source="shared"),
        MemoryMount(mount_type="domain", mount_id="domain:work", source="work"),
    ]

    spec = assemble_node_from_agent_role(
        role,
        memory_mounts=mounts,
        parent_node_id="cockpit-root",
        hive_id="work-hive",
        created_by="queen-governor",
    )
    ctx = spec.to_worker_context(
        worker_id="worker-assembly",
        task_id="task-assembly",
        mcp_endpoint="http://localhost:7421/mcp",
        soul_md_path="/repo/docs/archive/root_cleanup_20260428/SOUL.md",
        task_payload={"goal": "Draft governance plan", "target": "work-assistant"},
    )
    lineage = spec.instantiate_lineage("worker-assembly")
    hive_node = spec.to_hive_node(node_id="worker-assembly")

    assert spec.role_id == "digital-twin"
    assert spec.template_id == "digital-twin"
    assert spec.owner_id == "@Prime"
    assert spec.parent_node_id == "cockpit-root"
    assert spec.sovereignty_level == "root-delegated"
    assert ctx.tool_permissions == ["search", "write"]
    assert ctx.memory_mounts == ["shared:org", "domain:work"]
    assert ctx.governance_scope == "work-governance"
    assert ctx.sovereignty_level == "root-delegated"
    assert ctx.governance_status == "ACTIVE"
    assert ctx.skill_bundle == ["plan", "delegate"]
    assert ctx.persona_profile == {"tone": "calm"}
    assert ctx.template_id == "digital-twin"
    assert ctx.governance_history == [
        {
            "action": "RESTORE",
            "actor_id": "queen-governor",
            "reason": "assembly bootstrap",
        }
    ]
    assert ctx.orchestration_goal == "Draft governance plan"
    assert ctx.orchestration_target == "work-assistant"
    assert lineage.template_version == "1.2.0"
    assert lineage.parent_node_id == "cockpit-root"
    assert hive_node.memory_mounts == ["shared:org", "domain:work"]
    assert hive_node.governance_scope == "work-governance"
    assert hive_node.lineage["template_id"] == "digital-twin"


def test_assemble_node_from_profile_uses_profile_assembly_contract():
    """RoleProfile assembly should reuse its exported assembly view."""

    profile = RoleProfile(
        role_id="household-steward",
        name="Household Steward",
        type=RoleType.OPERATOR,
        version="2.0.0",
        created_at=datetime.now(UTC),
        updated_at=datetime.now(UTC),
        personality=Personality(
            traits=["careful"],
            communication_style="gentle",
            decision_making="conservative",
            expertise_areas=["household"],
            work_style="steady",
        ),
        permissions=Permissions(
            access_level=6,
            allowed_operations=["notify", "summarize"],
            resource_quota={"eu_budget": 50},
            domain_access=["family"],
        ),
        state=RoleState(
            current_task=None,
            active_worker=None,
            last_active=datetime.now(UTC),
            session_count=0,
            status="idle",
        ),
        capabilities=["organize", "track"],
        mounts={"memory": ["shared:family", "domain:health"]},
        governance={"risk_tier": "medium", "constraints": ["family-only"]},
    )

    spec = assemble_node_from_profile(
        profile,
        parent_node_id="family-root",
        hive_id="family-hive",
        created_by="queen-governor",
    )

    assert spec.role_id == "household-steward"
    assert spec.template_version == "2.0.0"
    assert spec.tool_bundle == ["notify", "summarize"]
    assert spec.memory_mounts == ["shared:family", "domain:health"]
    assert spec.governance["risk_tier"] == "medium"


def test_assemble_node_from_agent_role_uses_role_assembly_accessor():
    """Node assembly should consume AgentRole through the normalized assembly accessor."""
    role = AgentRole(
        role_id="laowang",
        version="2.0.0",
        persona="老王",
        capabilities=["plan", "execute"],
        owner_id="@Prime",
        assembly_contract={
            "identity_profile": {
                "role_id": "laowang",
                "ttl": 7200,
                "owner_id": "@Prime",
            },
            "persona_profile": {
                "work_style": "高效务实，KISS原则，代码就是脸面",
            },
            "skill_bundle": ["plan", "execute"],
            "tool_bundle": ["read", "write"],
            "memory_mounts": ["root:laowang", "shared:default", "runtime:laowang"],
            "governance": {
                "resource_quota": {"memory_gb": 8},
            },
        },
    )

    spec = assemble_node_from_agent_role(
        role,
        parent_node_id="cockpit-root",
        hive_id="work-hive",
        created_by="queen-governor",
    )

    assert spec.identity_profile["ttl"] == 7200
    assert spec.persona_profile["work_style"] == "高效务实，KISS原则，代码就是脸面"
    assert spec.governance["resource_quota"]["memory_gb"] == 8
    assert spec.memory_mounts == ["root:laowang", "shared:default", "runtime:laowang"]
