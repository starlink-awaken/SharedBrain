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
# Test Organ Service Registry ≡ Test
# 内涵 ≝ {Test, Organ, Service, Registry}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestOrganServiceRegistry)}
# 功能 ⊢ {Test_Organ, Organ_Service, Service_Init}
# =============================================================================

import pytest

from nucleus.Z_Microkernel.infrastructure.organ_service_registry import OrganServiceRegistry


class DummyInterface:
    pass

class DummyService(DummyInterface):
    def __init__(self, value=None):
        self.value = value

@pytest.fixture
def registry():
    reg = OrganServiceRegistry()
    reg.clear()
    return reg

def test_register_and_resolve_instance(registry):
    """Verify that an instance can be registered and resolved."""
    service = DummyService()
    registry.register_instance("IDummy", service)

    resolved = registry.resolve("IDummy")
    assert resolved is service

def test_register_and_resolve_factory(registry):
    """Verify that a factory can be registered and resolved."""
    def factory(val):
        return DummyService(value=val)

    registry.register_factory("IFactory", factory)

    resolved = registry.resolve("IFactory", val=100)
    assert isinstance(resolved, DummyService)
    assert resolved.value == 100

    # Second resolve should return the same instance (cached)
    resolved2 = registry.resolve("IFactory")
    assert resolved2 is resolved

def test_resolve_not_found(registry):
    """Verify that resolving a non-existent interface raises ValueError."""
    with pytest.raises(ValueError):
        registry.resolve("Unknown")
