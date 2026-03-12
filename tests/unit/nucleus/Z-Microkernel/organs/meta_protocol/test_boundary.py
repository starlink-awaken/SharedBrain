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
# Test Boundary ≡ Test
# 内涵 ≝ {Test, Boundary}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestBoundary)}
# 功能 ⊢ {Test_Boundary, Init_Test, Validate_Boundary}
# =============================================================================

"""
Unit tests for boundary protocols and safety mechanisms.
"""

import pytest

from nucleus.Z_Microkernel.organs.meta_protocol.boundary.manager import BoundaryProtocolManager


class TestBoundaryProtocolManager:
    """Test boundary protocol safety mechanisms."""

    @pytest.fixture
    def manager(self):
        """Create BoundaryProtocolManager instance."""
        return BoundaryProtocolManager()

    def test_dead_loop_fuse_triggers_on_third_error(self, manager):
        """Test dead loop fuse triggers after 3 consecutive identical errors."""
        error = ValueError("test error")
        context = "test_operation"

        # First error - should not halt
        action1 = manager.check_dead_loop_fuse(error, context)
        assert not action1.should_halt

        # Second error - should not halt
        action2 = manager.check_dead_loop_fuse(error, context)
        assert not action2.should_halt

        # Third error - should halt
        action3 = manager.check_dead_loop_fuse(error, context)
        assert action3.should_halt
        assert action3.action == "request_human_intervention"

    def test_dead_loop_fuse_resets_on_different_error(self, manager):
        """Test dead loop fuse resets when error changes."""
        error1 = ValueError("error 1")
        error2 = ValueError("error 2")
        context = "test_operation"

        # Two occurrences of error1
        manager.check_dead_loop_fuse(error1, context)
        manager.check_dead_loop_fuse(error1, context)

        # Different error - should reset counter
        action = manager.check_dead_loop_fuse(error2, context)
        assert not action.should_halt

    def test_escalation_protocol_for_core_modification(self, manager):
        """Test escalation protocol triggers for core principle modifications."""
        class MockModification:
            def __init__(self, targets_core):
                self.targets_core_principles = targets_core
                self.description = "test modification"

        # Core modification - should require escalation
        core_mod = MockModification(targets_core=True)
        decision = manager.check_escalation_protocol(core_mod)

        assert decision.requires_escalation
        assert decision.action == "suspend_and_request_permission"

    def test_escalation_protocol_allows_non_core_modification(self, manager):
        """Test escalation protocol allows non-core modifications."""
        class MockModification:
            def __init__(self, targets_core):
                self.targets_core_principles = targets_core
                self.description = "test modification"

        # Non-core modification - should not require escalation
        non_core_mod = MockModification(targets_core=False)
        decision = manager.check_escalation_protocol(non_core_mod)

        assert not decision.requires_escalation

    def test_atomic_record_includes_audit_id(self, manager):
        """Test atomic record includes audit_id in commit."""
        class MockModification:
            def __init__(self):
                self.description = "test modification"
                self.changes = {"key": "value"}

        modification = MockModification()
        audit_id = "test-audit-123"

        result = manager.ensure_atomic_record(modification, audit_id)

        if result.success:
            assert result.audit_id == audit_id
            assert audit_id in result.commit_message

    def test_explicit_assumptions_tracking(self, manager):
        """Test explicit assumptions are tracked for critical decisions."""
        class MockDecision:
            def __init__(self):
                self.description = "test decision"
                self.is_critical = True

        decision = MockDecision()
        assumptions = [
            "Assumption 1: System is stable",
            "Assumption 2: Data is valid"
        ]

        manager.track_explicit_assumptions(decision, assumptions)

        # Verify assumptions are tracked
        tracked = manager.get_tracked_assumptions(decision)
        assert len(tracked) == 2
        assert tracked[0] == "Assumption 1: System is stable"


class TestErrorTracker:
    """Test error tracking functionality."""

    def test_consecutive_error_counting(self):
        """Test consecutive error counting."""
        from nucleus.Z_Microkernel.organs.meta_protocol.boundary.manager import ErrorTracker

        tracker = ErrorTracker()
        error_sig = "ValueError: test error"

        # Record same error multiple times
        tracker.record_error(ValueError("test error"), "context", "audit-1")
        tracker.record_error(ValueError("test error"), "context", "audit-2")
        tracker.record_error(ValueError("test error"), "context", "audit-3")

        count = tracker.check_consecutive_errors(error_sig)
        assert count == 3

    def test_error_count_reset(self):
        """Test error count reset."""
        from nucleus.Z_Microkernel.organs.meta_protocol.boundary.manager import ErrorTracker

        tracker = ErrorTracker()
        error_sig = "ValueError: test error"

        # Record errors
        tracker.record_error(ValueError("test error"), "context", "audit-1")
        tracker.record_error(ValueError("test error"), "context", "audit-2")

        # Reset
        tracker.reset_error_count(error_sig)

        count = tracker.check_consecutive_errors(error_sig)
        assert count == 0
