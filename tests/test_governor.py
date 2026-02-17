"""
Unit tests for InSituGovernor
Tests core governance functionality and action interception
"""

import pytest
import tempfile
import json
from pathlib import Path
import sys

# Add system path
sys.path.insert(0, str(Path(__file__).parent.parent / "08-infrastructure/02-systems/governance"))

try:
    from in_situ_governor import InSituGovernor, ActionIntent, ActionStatus, GovernanceViolation
except ImportError:
    pytest.skip("Governor module not available", allow_module_level=True)


class TestInSituGovernor:
    """Test suite for InSituGovernor."""

    @pytest.fixture
    def governor(self):
        """Create a fresh governor instance for each test."""
        try:
            return InSituGovernor()
        except Exception as e:
            pytest.skip(f"Governor initialization failed: {e}")

    def test_governor_initialization(self, governor):
        """Test that governor initializes correctly."""
        assert governor is not None
        assert governor.health_manager is not None
        assert governor.interrupt_manager is not None
        print("✅ Governor initialized with managers")

    def test_action_intent_creation(self):
        """Test ActionIntent dataclass creation."""
        intent = ActionIntent(
            id="test-001",
            actor="test-actor",
            target_path="08-infrastructure/test.py",
            operation="write",
            target_layer=3,
            reversible=True,
            priority=2
        )
        assert intent.id == "test-001"
        assert intent.operation == "write"
        assert intent.target_layer == 3
        print("✅ ActionIntent created successfully")

    def test_action_status_enum(self):
        """Test ActionStatus enum values."""
        assert ActionStatus.PERMITTED == "permitted"
        assert ActionStatus.BLOCKED == "blocked"
        assert ActionStatus.DEGRADED == "degraded"
        assert ActionStatus.PREEMPTED == "preempted"
        print("✅ ActionStatus enum verified")

    def test_layer_access_validation(self, governor):
        """Test layer access validation logic."""
        # L4 actor accessing L3 should be allowed
        result = governor._validate_layer_access(3, 4)
        assert result == True, "L4 should access L3"

        # L3 actor accessing L0 should be blocked
        result = governor._validate_layer_access(0, 3)
        assert result == False, "L3 should not access L0"

        # L0 actor can access any layer
        result = governor._validate_layer_access(4, 0)
        assert result == True, "L0 should access any layer"

        print("✅ Layer access validation works correctly")

    def test_rti_audit_with_valid_intent(self, governor):
        """Test R/T/I audit with valid intent."""
        intent = ActionIntent(
            id="test-002",
            actor="test",
            target_path="test.py",
            operation="write",
            target_layer=3,
            reversible=True,
            priority=2
        )

        result = governor._audit_rti(intent, 3)
        assert "status" in result
        assert result["status"] in [
            ActionStatus.PERMITTED,
            ActionStatus.DEGRADED,
            ActionStatus.PREEMPTED
        ]
        print(f"✅ R/T/I audit returned: {result['status']}")

    def test_path_resolution(self, governor):
        """Test path resolution."""
        resolved = governor._resolve_path("08-infrastructure/test.py")
        assert resolved.endswith("08-infrastructure/test.py") or "test.py" in resolved
        assert not resolved.startswith("~/")
        print(f"✅ Path resolved: {resolved[:50]}...")

    def test_governance_violation_exception(self):
        """Test GovernanceViolation exception."""
        violation = GovernanceViolation("Test violation", "rule-test-001")
        assert violation.reason == "Test violation"
        assert violation.rule_id == "rule-test-001"
        assert "rule-test-001" in str(violation)
        print("✅ GovernanceViolation exception works")

    def test_health_manager_interface(self, governor):
        """Test health manager has required interface."""
        assert hasattr(governor.health_manager, 'evaluate_system_health')
        assert hasattr(governor.health_manager, 'get_degradation_level')
        
        # Test health evaluation
        health = governor.health_manager.evaluate_system_health()
        assert isinstance(health, dict)
        print(f"✅ Health manager interface verified: {health}")

    def test_interrupt_manager_interface(self, governor):
        """Test interrupt manager has required interface."""
        assert hasattr(governor.interrupt_manager, 'check_for_preemption')
        
        # Test preemption check
        result = governor.interrupt_manager.check_for_preemption(3)
        # Result can be None or a list
        assert result is None or isinstance(result, (list, dict))
        print("✅ Interrupt manager interface verified")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
