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
# Test Instance Registry ≡ Test
# 内涵 ≝ {Test, Instance, Registry}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestInstanceRegistry)}
# 功能 ⊢ {Test_Instance, Instance_Registry, Registry_Init}
# =============================================================================

import gc

import pytest

from nucleus.Z_Microkernel.infrastructure.instance_registry import InstanceRegistry


class DummyClass:
    pass

class OtherClass:
    pass

@pytest.fixture
def registry():
    return InstanceRegistry()

def test_register_and_get_instances(registry):
    """Verify that instances are registered and retrieved by class name."""
    obj1 = DummyClass()
    obj2 = DummyClass()
    obj3 = OtherClass()

    registry.register(obj1)
    registry.register(obj2)
    registry.register(obj3)

    dummy_instances = registry.get_instances_by_class("DummyClass")
    assert len(dummy_instances) == 2
    assert obj1 in dummy_instances
    assert obj2 in dummy_instances

    other_instances = registry.get_instances_by_class("OtherClass")
    assert len(other_instances) == 1
    assert obj3 in other_instances

def test_weakref_cleanup(registry):
    """Verify that instances are removed from the registry when garbage collected."""
    obj = DummyClass()
    registry.register(obj)

    assert len(registry.get_instances_by_class("DummyClass")) == 1

    # Delete reference and trigger GC
    del obj
    gc.collect()

    # Registry should now be empty for this class
    assert len(registry.get_instances_by_class("DummyClass")) == 0

def test_singleton_behavior():
    """Verify that get_instance_registry returns a singleton."""
    from nucleus.Z_Microkernel.infrastructure.instance_registry import get_instance_registry
    reg1 = get_instance_registry()
    reg2 = get_instance_registry()
    assert reg1 is reg2

def test_basemembrane_auto_registration(registry):
    """Verify that BaseMembrane subclasses are auto-registered."""
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

    class TestOrgan(BaseMembrane):
        def __init__(self):
            super().__init__(metadata_path="organs/D-Test/organs/test_organ.py")

    organ = TestOrgan()
    instances = registry.get_instances_by_class("TestOrgan")
    assert organ in instances
