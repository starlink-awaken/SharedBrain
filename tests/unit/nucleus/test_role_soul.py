import pytest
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
    # In a real implementation, we might use pydantic or dataclasses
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
