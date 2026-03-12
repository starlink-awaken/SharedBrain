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
# Test Op1 Future Lookback ≡ Test
# 内涵 ≝ {Test, Op1, Future, Lookback}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestOp1FutureLookback)}
# 功能 ⊢ {Test_Op1, Op1_Future, Future_Init}
# =============================================================================

"""
Unit tests for op1_future_lookback operation.

Tests the future lookback cognitive operation to ensure it correctly
evaluates decisions from future perspectives.
"""

import pytest

from nucleus.Z_Microkernel.organs.meta_protocol.operations.op1_future_lookback import (
    FutureLookbackOperation,
)


@pytest.fixture
def operation():
    """Create a FutureLookbackOperation instance for testing."""
    config = {
        "version": "2.0.0",
        "perspectives": [],
        "scenarios": [],
    }
    return FutureLookbackOperation(config)


def test_basic_execution(operation):
    """Test basic future lookback execution."""
    result = operation.execute(
        decision="采用微服务架构",
        timepoint="3年后",
        context={}
    )

    assert result.success
    assert "future_perspective" in result.output_data
    assert "risks" in result.output_data
    assert "long_term_value" in result.output_data
    assert result.output_data["timepoint"] == "3年后"
    assert result.output_data["decision"] == "采用微服务架构"
    assert result.execution_time_ms > 0


def test_with_context(operation):
    """Test future lookback with rich context."""
    context = {
        "current_state": "monolithic architecture",
        "constraints": ["team size", "budget"],
        "goals": ["scalability", "maintainability"],
        "strategic_alignment": 0.8,
        "sustainability": 0.7,
        "adaptability": 0.9,
    }

    result = operation.execute(
        decision="Migrate to microservices",
        timepoint="5年后",
        context=context
    )

    assert result.success
    assert "monolithic architecture" in result.output_data["future_perspective"]
    assert len(result.output_data["risks"]) >= 3
    assert result.output_data["long_term_value"]["overall_score"] > 0.7


def test_transparency_annotation(operation):
    """Test that transparency annotation is properly created."""
    result = operation.execute(
        decision="Implement new feature",
        timepoint="1年后",
        context={"current_state": "stable"}
    )

    assert result.success
    transparency = result.transparency
    assert "future" in transparency.perspectives_used
    assert "1年后" in transparency.perspectives_used
    assert len(transparency.assumptions_made) >= 3
    assert "risk_likelihood" in transparency.uncertainty_intervals
    assert "value_score" in transparency.uncertainty_intervals
    assert 0.0 <= transparency.confidence_level <= 1.0


def test_risk_identification(operation):
    """Test that risks are properly identified."""
    result = operation.execute(
        decision="Adopt new technology",
        timepoint="2年后",
        context={"characteristics": ["high_complexity"]}
    )

    assert result.success
    risks = result.output_data["risks"]
    assert len(risks) >= 4  # Should include complexity_accumulation risk

    # Check risk structure
    for risk in risks:
        assert "type" in risk
        assert "description" in risk
        assert "likelihood" in risk
        assert "impact" in risk
        assert "mitigation" in risk
        assert 0.0 <= risk["likelihood"] <= 1.0
        assert 0.0 <= risk["impact"] <= 1.0


def test_long_term_value_assessment(operation):
    """Test long-term value assessment."""
    # High value scenario
    high_value_context = {
        "strategic_alignment": 0.9,
        "sustainability": 0.8,
        "adaptability": 0.85,
    }
    result = operation.execute(
        decision="Invest in infrastructure",
        timepoint="10年后",
        context=high_value_context
    )

    assert result.success
    value = result.output_data["long_term_value"]
    assert value["overall_score"] >= 0.7
    assert "strong long-term value" in value["assessment"]
    assert "Proceed with confidence" in value["recommendation"]


def test_empty_decision_validation(operation):
    """Test that empty decision returns failed result."""
    result = operation.execute(decision="", timepoint="1年后")
    assert not result.success
    assert "Decision must be a non-empty string" in result.error


def test_empty_timepoint_validation(operation):
    """Test that empty timepoint returns failed result."""
    result = operation.execute(decision="Some decision", timepoint="")
    assert not result.success
    assert "Timepoint must be a non-empty string" in result.error


def test_whitespace_only_decision(operation):
    """Test that whitespace-only decision returns failed result."""
    result = operation.execute(decision="   ", timepoint="1年后")
    assert not result.success
    assert "Decision cannot be empty or whitespace only" in result.error


def test_invalid_context_type(operation):
    """Test that invalid context type returns failed result."""
    result = operation.execute(
        decision="Some decision",
        timepoint="1年后",
        context="invalid"  # Should be dict
    )
    assert not result.success
    assert "Context must be a dictionary" in result.error


def test_none_context_is_valid(operation):
    """Test that None context is valid (optional parameter)."""
    result = operation.execute(
        decision="Some decision",
        timepoint="1年后",
        context=None
    )
    assert result.success


def test_execution_time_recorded(operation):
    """Test that execution time is properly recorded."""
    result = operation.execute(
        decision="Test decision",
        timepoint="1年后",
        context={}
    )

    assert result.success
    assert result.execution_time_ms > 0
    assert isinstance(result.execution_time_ms, float)


def test_error_handling(operation):
    """Test error handling for invalid input."""
    result = operation.execute(
        decision=None,  # Invalid
        timepoint="1年后",
        context={}
    )

    assert not result.success
    assert result.error is not None
    assert result.output_data == {}
    assert result.transparency.confidence_level == 0.0
