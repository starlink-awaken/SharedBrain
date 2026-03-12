"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Role Soul ≡ Test
# 内涵 ≝ {Test, Role, Soul}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestRoleSoul)}
# 功能 ⊢ {Test_Role, Role_Soul, Soul_Init}
# =============================================================================
from nucleus.interfaces.role import Role, SoulSchema


def test_soul_schema_validation():
    soul_data = {
        "identity": {
            "name": "Architect",
            "role_id": "role_arch_001",
            "version": "1.0.0"
        },
        "characteristics": {
            "personality": "Logical and precise",
            "constraints": ["Strict protocol adherence"],
            "dynamic_traits": {"evolution_rate": 0.5}
        },
        "capabilities": ["architecture_design", "code_review"]
    }
    soul = SoulSchema(**soul_data)
    assert soul.identity["name"] == "Architect"
    assert soul.characteristics["dynamic_traits"]["evolution_rate"] == 0.5

def test_role_possession():
    soul_data = {
        "identity": {"name": "Developer", "role_id": "role_dev_001", "version": "1.0.0"},
        "characteristics": {"personality": "Creative", "constraints": [], "dynamic_traits": {}},
        "capabilities": ["coding"]
    }
    role = Role(soul_data)
    assert role.role_id == "role_dev_001"
    assert "coding" in role.capabilities

    # Test dynamic feature update
    role.update_trait("efficiency", 0.9)
    assert role.soul.characteristics["dynamic_traits"]["efficiency"] == 0.9

def test_role_defaults():
    role = Role({})
    assert role.role_id == "unknown"
    assert role.permissions == []
    assert role.capabilities == []
