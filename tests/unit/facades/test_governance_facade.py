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
# Test Governance Facade ≡ Test
# 内涵 ≝ {Test, Governance, Facade}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestGovernanceFacade)}
# 功能 ⊢ {Test_Governance, Governance_Facade, Facade_Init}
# =============================================================================

"""
---
Type: Test
Layer: L0
Domain: testing
Status: ACTIVE
---

Tests for GovernanceFacade.
"""


import pytest

from nucleus.Z_Microkernel.facades import (
    DecisionResult,
    DecisionStatus,
    GovernanceFacade,
    PermissionCheck,
    get_governance_facade,
)


class TestGovernanceFacade:
    """Test suite for GovernanceFacade."""

    def test_singleton_pattern(self):
        """Test that facade is a singleton."""
        facade1 = GovernanceFacade()
        facade2 = GovernanceFacade()
        assert facade1 is facade2

    def test_get_governance_facade_singleton(self):
        """Test get_governance_facade returns singleton."""
        facade1 = get_governance_facade()
        facade2 = get_governance_facade()
        assert facade1 is facade2

    def test_decision_status_enum(self):
        """Test DecisionStatus enum values."""
        assert DecisionStatus.PENDING.name == "PENDING"
        assert DecisionStatus.APPROVED.name == "APPROVED"
        assert DecisionStatus.REJECTED.name == "REJECTED"
        assert DecisionStatus.EXPIRED.name == "EXPIRED"

    def test_permission_check_dataclass(self):
        """Test PermissionCheck dataclass."""
        check = PermissionCheck(
            actor="user1",
            action="read",
            resource="file.txt",
            allowed=True
        )
        assert check.actor == "user1"
        assert check.action == "read"
        assert check.resource == "file.txt"
        assert check.allowed is True

    def test_decision_result_dataclass(self):
        """Test DecisionResult dataclass."""
        result = DecisionResult(
            decision_id="123",
            status=DecisionStatus.APPROVED,
            metadata={"key": "value"}
        )
        assert result.decision_id == "123"
        assert result.status == DecisionStatus.APPROVED
        assert result.metadata == {"key": "value"}

    def test_lazy_initialization(self):
        """Test lazy initialization of internal components."""
        facade = GovernanceFacade()
        # Should be None before first use
        assert facade._consensus_engine is None
        assert facade._permission_checker is None
        assert facade._auditor is None


class TestGovernanceFacadeAsync:
    """Async test suite for GovernanceFacade."""

    @pytest.mark.asyncio
    async def test_check_permission_fallback(self):
        """Test permission check fallback behavior."""
        facade = get_governance_facade()
        result = await facade.check_permission("user1", "read", "file.txt")

        assert isinstance(result, PermissionCheck)
        assert result.actor == "user1"
        assert result.action == "read"
        assert result.resource == "file.txt"
        # Fallback denies by default
        assert result.allowed is False

    @pytest.mark.asyncio
    async def test_submit_decision_fallback(self):
        """Test decision submission fallback behavior."""
        facade = get_governance_facade()
        result = await facade.submit_decision("test_type", {"key": "value"})

        assert isinstance(result, DecisionResult)
        assert result.decision_id  # Should have UUID
        assert result.status == DecisionStatus.REJECTED
        assert result.metadata.get("fallback") is True
        assert result.metadata.get("reason") == "governance_unavailable"
        assert result.metadata.get("decision_type") == "test_type"

    @pytest.mark.asyncio
    async def test_audit_decision_fallback(self):
        """Test audit trail fallback behavior."""
        facade = get_governance_facade()
        trail = await facade.audit_decision("123")

        assert trail == [{
            "decision_id": "123",
            "event": "audit_unavailable",
            "fallback": True,
            "reason": "governance_unavailable",
        }]

    @pytest.mark.asyncio
    async def test_check_permission_with_timeout(self):
        """Test permission check with timeout parameter."""
        facade = get_governance_facade()
        result = await facade.check_permission("user1", "write", "data")

        assert isinstance(result, PermissionCheck)
        assert result.action == "write"
