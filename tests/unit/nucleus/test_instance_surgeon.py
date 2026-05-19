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
# Test Instance Surgeon ≡ Test
# 内涵 ≝ {Test, Instance, Surgeon}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestInstanceSurgeon)}
# 功能 ⊢ {Test_Instance, Instance_Surgeon, Surgeon_Init}
# =============================================================================

import pytest

from nucleus.Z_Microkernel.infrastructure.instance_surgeon import InstanceSurgeon


class OldLogic:
    def __init__(self):
        self.state = "initial"
        self.counter = 1
    def greet(self):
        return "Old Greeting"

class NewLogic:
    def greet(self):
        return "New Greeting"
    def get_count(self):
        return self.counter * 10

@pytest.fixture
def surgeon():
    return InstanceSurgeon()

def test_pointer_swap_basic(surgeon):
    """Verify that an instance can change its class and behavior while keeping state."""
    obj = OldLogic()
    assert obj.greet() == "Old Greeting"
    assert obj.state == "initial"

    # Perform surgery
    success = surgeon.apply_patch(obj, NewLogic)

    assert success is True
    # Behavior changed
    assert obj.greet() == "New Greeting"
    # State preserved
    assert obj.state == "initial"
    # New methods work with old state
    assert obj.get_count() == 10
    # Class identity updated
    assert isinstance(obj, NewLogic)
    assert not isinstance(obj, OldLogic)

def test_state_compatibility_check(surgeon):
    """Verify state compatibility detection."""
    class IncompatibleLogic:
        def __init__(self):
            self.new_required_field = True
        def check(self):
            return self.new_required_field

    obj = OldLogic()
    # Should warn or fail because IncompatibleLogic expects new_required_field
    is_compatible = surgeon.verify_state_compatibility(obj, IncompatibleLogic)
    # Heuristic: if new methods use fields not in __dict__, it's incompatible
    assert is_compatible is False

def test_shadow_test_logic(surgeon):
    """Verify shadow instance dry-run."""
    class ValidShadow:
        def run(self): return True

    assert surgeon.run_shadow_test(ValidShadow) is True

    obj = OldLogic()
    assert surgeon.run_shadow_test(ValidShadow, sample_instance=obj) is True

def test_apply_patch_failure(surgeon):
    """Verify failure handling in apply_patch."""
    # Some objects (like built-ins) don't allow __class__ assignment
    obj = 42 # int is immutable/built-in
    success = surgeon.apply_patch(obj, NewLogic)
    assert success is False
