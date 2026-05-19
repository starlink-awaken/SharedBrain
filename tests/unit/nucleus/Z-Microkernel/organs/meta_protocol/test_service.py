from __future__ import annotations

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
# Test Service ≡ Test
# 内涵 ≝ {Test, Service}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestService)}
# 功能 ⊢ {Test_Service, Init_Test, Validate_Service}
# =============================================================================

"""
Unit tests for MetaProtocolService.
"""

import pytest


def test_service_singleton():
    """Test that MetaProtocolService is a singleton."""
    from nucleus.Z_Microkernel.organs.meta_protocol.service import MetaProtocolService

    instance1 = MetaProtocolService.get_instance()
    instance2 = MetaProtocolService.get_instance()

    assert instance1 is instance2, "Service should be singleton"


def test_service_config_loaded():
    """Test that service loads configuration."""
    from nucleus.Z_Microkernel.organs.meta_protocol.service import MetaProtocolService

    service = MetaProtocolService.get_instance()

    assert service.config is not None, "Config should be loaded"
    assert "version" in service.config, "Config should have version"


def test_service_loads_governance_engine(monkeypatch, tmp_path):
    """Test that service resolves the canonical governance engine module."""
    from nucleus.Z_Microkernel.organs.meta_protocol.service import MetaProtocolService

    MetaProtocolService._instance = None
    monkeypatch.setenv("BOS_ROOT", str(tmp_path))

    try:
        service = MetaProtocolService.get_instance()
        assert service.governance_engine is not None, "GovernanceEngine should be available"
    finally:
        MetaProtocolService._instance = None


def test_service_operations_dict():
    """Test that service has operations dictionary."""
    from nucleus.Z_Microkernel.organs.meta_protocol.service import MetaProtocolService

    service = MetaProtocolService.get_instance()

    assert hasattr(service, "operations"), "Service should have operations dict"
    assert isinstance(service.operations, dict), "Operations should be dict"


def test_op1_future_lookback_basic():
    """Test op1 future lookback basic functionality."""
    from nucleus.Z_Microkernel.organs.meta_protocol.service import MetaProtocolService

    service = MetaProtocolService.get_instance()

    result = service.op1_future_lookback(
        decision="Test decision", timepoint="3 years later", context={}
    )

    assert result.success, "Operation should succeed"
    assert "future_perspective" in result.output_data
    assert "risks" in result.output_data
    assert "long_term_value" in result.output_data
    assert result.transparency is not None
    assert result.execution_time_ms >= 0


def test_op2_multi_perspective_basic():
    """Test op2 multi-perspective analysis basic functionality."""
    from nucleus.Z_Microkernel.organs.meta_protocol.service import MetaProtocolService

    service = MetaProtocolService.get_instance()

    result = service.op2_multi_perspective_analysis(
        problem="Test problem", perspectives=["user", "developer"], context={}
    )

    assert result.success, "Operation should succeed"
    assert "perspective_analyses" in result.output_data
    assert "consensus_points" in result.output_data
    assert "conflict_points" in result.output_data
    assert result.transparency is not None


def test_op3_counterfactual_basic():
    """Test op3 counterfactual test basic functionality."""
    from nucleus.Z_Microkernel.organs.meta_protocol.service import MetaProtocolService

    service = MetaProtocolService.get_instance()

    result = service.op3_counterfactual_test(
        decision="Test decision", scenarios=["high_load", "network_failure"], context={}
    )

    assert result.success, "Operation should succeed"
    assert "scenario_evaluations" in result.output_data
    assert "failure_modes" in result.output_data
    assert "mitigation_strategies" in result.output_data
    assert result.transparency is not None


def test_transparency_annotation():
    """Test transparency annotation creation."""
    from nucleus.Z_Microkernel.organs.meta_protocol.service import MetaProtocolService

    service = MetaProtocolService.get_instance()

    annotation = service.annotate_transparency(
        result={"test": "data"},
        perspectives_used=["test_perspective"],
        assumptions_made=["test assumption"],
        uncertainty_intervals=None,
    )

    assert annotation is not None
    assert annotation.perspectives_used == ["test_perspective"]
    assert len(annotation.assumptions_made) == 1
    assert annotation.confidence_level >= 0.0
    assert annotation.confidence_level <= 1.0


def test_cognitive_result_structure():
    """Test CognitiveResult data structure."""
    from datetime import datetime

    from nucleus.Z_Microkernel.organs.meta_protocol.operations.base import (
        CognitiveResult,
        TransparencyAnnotation,
    )

    transparency = TransparencyAnnotation(
        perspectives_used=["test"],
        assumptions_made=[],
        uncertainty_intervals={},
        confidence_level=0.8,
        timestamp=datetime.now(),
    )

    result = CognitiveResult(
        success=True,
        output_data={"key": "value"},
        transparency=transparency,
        execution_time_ms=100.0,
    )

    assert result.success is True
    assert result.output_data["key"] == "value"
    assert result.transparency.confidence_level == 0.8
    assert result.execution_time_ms == 100.0
    assert result.error is None


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
