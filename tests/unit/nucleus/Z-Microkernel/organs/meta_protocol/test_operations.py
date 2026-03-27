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
# Test Operations ≡ Test
# 内涵 ≝ {Test, Operations}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestOperations)}
# 功能 ⊢ {Test_Operations, Init_Test, Validate_Operations}
# =============================================================================

"""
Unit tests for Meta-Protocol Engine cognitive operations.

Tests edge cases and error conditions.
"""

import sqlite3
from types import SimpleNamespace

import pytest

from nucleus.Z_Microkernel.organs.meta_protocol.service import MetaProtocolService


class TestCognitiveOperationsEdgeCases:
    """Test edge cases for all cognitive operations."""

    @pytest.fixture
    def service(self):
        """Get MetaProtocolService instance."""
        return MetaProtocolService.get_instance()

    def test_op1_empty_decision(self, service):
        """Test op1 with empty decision string."""
        result = service.op1_future_lookback(decision="", timepoint="3 years", context={})

        assert not result.success, "Should fail with empty decision"
        assert result.error is not None

    def test_op1_invalid_timepoint(self, service):
        """Test op1 with invalid timepoint format."""
        result = service.op1_future_lookback(decision="test decision", timepoint="", context={})

        assert not result.success, "Should fail with empty timepoint"

    def test_op2_empty_perspectives_list(self, service):
        """Test op2 with empty perspectives list."""
        result = service.op2_multi_perspective_analysis(
            problem="test problem", perspectives=[], context={}
        )

        # Should use default perspectives from config
        assert result.success, "Should succeed with default perspectives"

    def test_op2_empty_problem(self, service):
        """Test op2 with empty problem string."""
        result = service.op2_multi_perspective_analysis(problem="", perspectives=None, context={})

        assert not result.success, "Should fail with empty problem"

    def test_op3_empty_scenarios_list(self, service):
        """Test op3 with empty scenarios list."""
        result = service.op3_counterfactual_test(decision="test decision", scenarios=[], context={})

        # Should use default scenarios from config
        assert result.success, "Should succeed with default scenarios"

    def test_op3_empty_decision(self, service):
        """Test op3 with empty decision string."""
        result = service.op3_counterfactual_test(decision="", scenarios=None, context={})

        assert not result.success, "Should fail with empty decision"

    def test_op4_missing_assumptions(self, service):
        """Test op4 with empty assumptions list."""
        result = service.op4_close_loop_validation(
            prediction={"value": 10}, actual_result={"value": 12}, assumptions=[], context={}
        )

        # Should succeed but note no assumptions to validate
        assert result.success, "Should succeed with empty assumptions"
        assert "assumption_validation" in result.output_data

    def test_op4_empty_prediction(self, service):
        """Test op4 with empty prediction dict."""
        result = service.op4_close_loop_validation(
            prediction={}, actual_result={"value": 12}, assumptions=["test assumption"], context={}
        )

        assert result.success, "Should succeed with empty prediction"

    def test_op5_empty_process_trace(self, service):
        """Test op5 with empty process trace."""
        result = service.op5_process_audit(process_trace={}, quality_standards=None, context={})

        assert result.success, "Should succeed with empty trace"
        assert "quality_assessment" in result.output_data

    def test_op6_empty_historical_data(self, service):
        """Test op6 with empty historical data."""
        result = service.op6_self_evolution(historical_data={}, optimization_goals=None, context={})

        assert result.success, "Should succeed with empty data"
        assert "optimization_suggestions" in result.output_data

    def test_op6_thresholds_fall_back_on_governance_db_errors(self):
        """Policy-store sqlite errors should fall back to op6 defaults."""
        from nucleus.Z_Microkernel.organs.meta_protocol.operations.op6_self_evolution import (
            SelfEvolutionOperation,
        )

        class BrokenGovernance:
            def list_policies(self, policy_type=None, status=None):
                raise sqlite3.OperationalError("db unavailable")

        op = SelfEvolutionOperation(config={"test_mode": True}, governance_engine=BrokenGovernance())

        assert op._get_thresholds() == (5, 1000)

    def test_op6_thresholds_fall_back_on_malformed_policy_values(self):
        """Malformed numeric policy values should fall back to defaults."""
        from nucleus.Z_Microkernel.organs.meta_protocol.operations.op6_self_evolution import (
            SelfEvolutionOperation,
        )

        policy = SimpleNamespace(
            name="op6_self_evolution",
            rules=[
                {"name": "error_threshold", "value": "not-an-int"},
                {"name": "slow_execution_threshold_ms", "value": 2500},
            ],
        )
        governance = SimpleNamespace(
            list_policies=lambda policy_type=None, status=None: [policy]
        )
        op = SelfEvolutionOperation(config={"test_mode": True}, governance_engine=governance)

        assert op._get_thresholds() == (5, 1000)

    def test_op6_thresholds_propagate_custom_runtime_errors(self):
        """Unexpected custom governance runtime failures should bubble up."""
        from nucleus.Z_Microkernel.organs.meta_protocol.operations.op6_self_evolution import (
            SelfEvolutionOperation,
        )

        class ExternalGovernanceRuntimeError(RuntimeError):
            pass

        class BrokenGovernance:
            def list_policies(self, policy_type=None, status=None):
                raise ExternalGovernanceRuntimeError("unexpected governance failure")

        op = SelfEvolutionOperation(config={"test_mode": True}, governance_engine=BrokenGovernance())

        with pytest.raises(ExternalGovernanceRuntimeError):
            op._get_thresholds()

    def test_op7_empty_query(self, service):
        """Test op7 with empty query string."""
        result = service.op7_knowledge_first(query="", knowledge_sources=None, context={})

        assert not result.success, "Should fail with empty query"

    def test_op7_none_memory_api(self, service):
        """Test op7 when memory API is not available."""
        result = service.op7_knowledge_first(query="test query", knowledge_sources=None, context={})

        # Should succeed but note no knowledge base
        assert result.success, "Should succeed without memory API"
        assert len(result.output_data.get("retrieved_knowledge", [])) == 0


class TestCognitiveOperationsNoneInputs:
    """Test operations with None inputs."""

    @pytest.fixture
    def service(self):
        """Get MetaProtocolService instance."""
        return MetaProtocolService.get_instance()

    def test_op1_none_context(self, service):
        """Test op1 with None context."""
        result = service.op1_future_lookback(
            decision="test decision", timepoint="3 years", context=None
        )

        assert result.success, "Should handle None context"

    def test_op2_none_perspectives(self, service):
        """Test op2 with None perspectives."""
        result = service.op2_multi_perspective_analysis(
            problem="test problem", perspectives=None, context={}
        )

        assert result.success, "Should use default perspectives"

    def test_op3_none_scenarios(self, service):
        """Test op3 with None scenarios."""
        result = service.op3_counterfactual_test(
            decision="test decision", scenarios=None, context={}
        )

        assert result.success, "Should use default scenarios"
