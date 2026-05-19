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
# Test State Surgeon ≡ Test
# 内涵 ≝ {Test, State, Surgeon}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestStateSurgeon)}
# 功能 ⊢ {Test_State, State_Surgeon, Surgeon_Init}
# =============================================================================


from nucleus.Z_Microkernel.infrastructure.instance_surgeon import InstanceSurgeon


class MockAgent:
    def __init__(self, val=0):
        self.call_count = val
        self.internal_state = "stable"

class NewMockAgent:
    def post_patch_restore(self):
        self.internal_state = "evolved"

def test_capture_and_restore_state():
    """Verify that instance state can be captured and re-injected."""
    surgeon = InstanceSurgeon()
    agent = MockAgent(val=42)

    # 1. Capture
    state = surgeon.capture_state(agent)
    assert state["call_count"] == 42
    assert state["internal_state"] == "stable"

    # 2. Modify and Restore
    agent.call_count = 0
    surgeon.restore_state(agent, state)
    assert agent.call_count == 42

def test_post_patch_hook():
    """Verify that the post_patch_restore hook is called if present."""
    surgeon = InstanceSurgeon()
    agent = MockAgent(val=10)

    # Perform surgery to new class
    surgeon.apply_patch(agent, NewMockAgent)

    # Capture state from old (even though class changed, __dict__ is same)
    state = {"call_count": 10, "internal_state": "stable"}
    surgeon.restore_state(agent, state)

    # The hook should have changed internal_state to 'evolved'
    assert agent.internal_state == "evolved"
    assert agent.call_count == 10

def test_skip_busy_instance():
    """Verify that busy instances are not patched."""
    surgeon = InstanceSurgeon()
    agent = MockAgent()
    agent.is_executing = True

    success = surgeon.apply_patch(agent, NewMockAgent)
    assert success is False
    assert isinstance(agent, MockAgent)

def test_hook_failure_handling():
    """Verify that a failing hook doesn't crash the migration."""
    class FailingHookAgent:
        def post_patch_restore(self):
            raise RuntimeError("Boom")

    surgeon = InstanceSurgeon()
    agent = MockAgent(val=99)

    # This should log an error but return True because the class swap succeeded
    success = surgeon.apply_patch(agent, FailingHookAgent)
    assert success is True
    assert agent.call_count == 99

def test_verify_state_compatibility():
    """Verify state compatibility check."""
    surgeon = InstanceSurgeon()
    agent = MockAgent()

    class ReqAgent:
        def check(self):
            return self.new_required_field

    # MockAgent doesn't have 'new_required_field'
    assert surgeon.verify_state_compatibility(agent, ReqAgent) is False

    agent.new_required_field = True
    assert surgeon.verify_state_compatibility(agent, ReqAgent) is True

def test_run_shadow_test():
    """Verify shadow test logic."""
    surgeon = InstanceSurgeon()
    agent = MockAgent(val=5)

    assert surgeon.run_shadow_test(MockAgent, sample_instance=agent) is True
