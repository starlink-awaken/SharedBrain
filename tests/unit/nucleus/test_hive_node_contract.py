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
# Test Hive Node Contract ≡ Test
# 内涵 ≝ {Test, Hive, Node, Contract}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestHiveNodeContract)}
# 功能 ⊢ {Test_Hive, Hive_Node, Node_Init}
# =============================================================================


from nucleus.Z_Spore.interfaces.hive_node import HiveNode


def test_hive_node_to_dict_exposes_canonical_schema():
    """HiveNode should expose the canonical sovereign hive node schema."""

    node = HiveNode(
        node_id="node-twin",
        role_id="digital-twin",
        owner_id="@Prime",
        parent_node_id="cockpit-root",
        hive_id="work-hive",
        run_mode="collective",
        risk_tier="high",
        governance_scope="work-hive",
        sovereignty_level="root-delegated",
        identity_profile={"name": "Laowang Twin"},
        persona_profile={"tone": "calm"},
        skill_bundle=["plan", "delegate"],
        tool_bundle=["search", "write"],
        memory_mounts=["domain:work", "shared:org"],
        governance={"status": "ACTIVE"},
        lineage={"template_id": "digital-twin"},
        runtime_state={"task_id": "task-42"},
    )

    payload = node.to_dict()

    assert payload["node_id"] == "node-twin"
    assert payload["role_id"] == "digital-twin"
    assert payload["sovereignty_level"] == "root-delegated"
    assert payload["memory_mounts"] == ["domain:work", "shared:org"]
    assert payload["lineage"]["template_id"] == "digital-twin"
