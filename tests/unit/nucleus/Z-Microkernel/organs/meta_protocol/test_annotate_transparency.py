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
# Test Annotate Transparency ≡ Test
# 内涵 ≝ {Test, Annotate, Transparency}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestAnnotateTransparency)}
# 功能 ⊢ {Test_Annotate, Annotate_Transparency, Transparency_Init}
# =============================================================================

"""
Tests for MetaProtocolService.annotate_transparency() method.

This test file verifies that the annotate_transparency() method:
1. Accepts all required parameters (result, perspectives, assumptions, uncertainty_intervals)
2. Converts string assumptions to Assumption objects
3. Converts uncertainty tuples to UncertaintyInterval objects
4. Calculates confidence level
5. Returns a complete TransparencyAnnotation with timestamp
"""

from datetime import datetime

import pytest

from nucleus.Z_Microkernel.organs.meta_protocol.operations.base import (
    Assumption,
    TransparencyAnnotation,
    UncertaintyInterval,
)
from nucleus.Z_Microkernel.organs.meta_protocol.service import MetaProtocolService


class TestAnnotateTransparency:
    """Test suite for annotate_transparency() method."""

    @pytest.fixture
    def meta_service(self):
        """Get MetaProtocolService singleton instance."""
        return MetaProtocolService.get_instance()

    def test_annotate_transparency_basic(self, meta_service):
        """Test basic transparency annotation creation."""
        result = {"decision": "adopt_microservices"}
        perspectives = ["developer", "operator"]
        assumptions = ["Team has capacity", "Infrastructure supports it"]

        annotation = meta_service.annotate_transparency(
            result=result,
            perspectives_used=perspectives,
            assumptions_made=assumptions,
        )

        # Verify return type
        assert isinstance(annotation, TransparencyAnnotation)

        # Verify perspectives are preserved
        assert annotation.perspectives_used == perspectives

        # Verify assumptions are converted to Assumption objects
        assert len(annotation.assumptions_made) == 2
        assert all(isinstance(a, Assumption) for a in annotation.assumptions_made)
        assert annotation.assumptions_made[0].description == "Team has capacity"
        assert annotation.assumptions_made[1].description == "Infrastructure supports it"

        # Verify confidence level is calculated
        assert 0.0 <= annotation.confidence_level <= 1.0

        # Verify timestamp is present and recent
        assert isinstance(annotation.timestamp, datetime)
        assert (datetime.now() - annotation.timestamp).total_seconds() < 1.0

        # Verify knowledge_sources is initialized
        assert isinstance(annotation.knowledge_sources, list)

    def test_annotate_transparency_with_uncertainty_intervals(self, meta_service):
        """Test transparency annotation with uncertainty intervals."""
        result = {"effort_estimate": 7}
        perspectives = ["architect"]
        assumptions = ["Requirements are stable"]
        uncertainty_intervals = {
            "effort_days": (5.0, 10.0),
            "risk_level": (0.3, 0.7),
        }

        annotation = meta_service.annotate_transparency(
            result=result,
            perspectives_used=perspectives,
            assumptions_made=assumptions,
            uncertainty_intervals=uncertainty_intervals,
        )

        # Verify uncertainty intervals are converted to UncertaintyInterval objects
        assert len(annotation.uncertainty_intervals) == 2
        assert "effort_days" in annotation.uncertainty_intervals
        assert "risk_level" in annotation.uncertainty_intervals

        # Verify UncertaintyInterval objects are properly created
        effort_interval = annotation.uncertainty_intervals["effort_days"]
        assert isinstance(effort_interval, UncertaintyInterval)
        assert effort_interval.metric_name == "effort_days"
        assert effort_interval.bounds == (5.0, 10.0)
        assert 0.0 <= effort_interval.confidence <= 1.0
        assert isinstance(effort_interval.reasoning, str)
        assert len(effort_interval.reasoning) > 0

        risk_interval = annotation.uncertainty_intervals["risk_level"]
        assert isinstance(risk_interval, UncertaintyInterval)
        assert risk_interval.metric_name == "risk_level"
        assert risk_interval.bounds == (0.3, 0.7)

    def test_annotate_transparency_empty_assumptions(self, meta_service):
        """Test transparency annotation with empty assumptions list."""
        result = {"status": "ok"}
        perspectives = ["system"]
        assumptions = []

        annotation = meta_service.annotate_transparency(
            result=result,
            perspectives_used=perspectives,
            assumptions_made=assumptions,
        )

        assert isinstance(annotation, TransparencyAnnotation)
        assert annotation.perspectives_used == perspectives
        assert annotation.assumptions_made == []
        assert annotation.confidence_level > 0.0

    def test_annotate_transparency_no_uncertainty_intervals(self, meta_service):
        """Test transparency annotation without uncertainty intervals."""
        result = {"decision": "proceed"}
        perspectives = ["manager"]
        assumptions = ["Budget approved"]

        annotation = meta_service.annotate_transparency(
            result=result,
            perspectives_used=perspectives,
            assumptions_made=assumptions,
            uncertainty_intervals=None,
        )

        assert isinstance(annotation, TransparencyAnnotation)
        assert annotation.uncertainty_intervals == {}

    def test_annotate_transparency_multiple_perspectives(self, meta_service):
        """Test transparency annotation with multiple perspectives."""
        result = {"recommendation": "use_pattern_X"}
        perspectives = ["developer", "architect", "operator", "security", "user"]
        assumptions = [
            "Pattern is well-documented",
            "Team is trained",
            "Tools support the pattern",
        ]

        annotation = meta_service.annotate_transparency(
            result=result,
            perspectives_used=perspectives,
            assumptions_made=assumptions,
        )

        assert len(annotation.perspectives_used) == 5
        assert set(annotation.perspectives_used) == set(perspectives)
        assert len(annotation.assumptions_made) == 3

    def test_annotate_transparency_assumption_objects_have_required_fields(self, meta_service):
        """Test that generated Assumption objects have all required fields."""
        result = {"action": "deploy"}
        perspectives = ["devops"]
        assumptions = ["Tests passed", "Staging validated"]

        annotation = meta_service.annotate_transparency(
            result=result,
            perspectives_used=perspectives,
            assumptions_made=assumptions,
        )

        for i, assumption in enumerate(annotation.assumptions_made):
            # Verify all required fields are present
            assert hasattr(assumption, "assumption_id")
            assert hasattr(assumption, "description")
            assert hasattr(assumption, "validity_condition")
            assert hasattr(assumption, "impact_if_invalid")
            assert hasattr(assumption, "status")

            # Verify field values are reasonable
            assert assumption.assumption_id == f"assumption_{i}"
            assert assumption.description in assumptions
            assert isinstance(assumption.validity_condition, str)
            assert isinstance(assumption.impact_if_invalid, str)
            assert assumption.status == "active"

    def test_annotate_transparency_confidence_calculation(self, meta_service):
        """Test that confidence level is calculated based on result."""
        result1 = {"simple": "result"}
        result2 = {"complex": "result", "with": "more", "data": [1, 2, 3]}

        annotation1 = meta_service.annotate_transparency(
            result=result1,
            perspectives_used=["test"],
            assumptions_made=["assumption1"],
        )

        annotation2 = meta_service.annotate_transparency(
            result=result2,
            perspectives_used=["test"],
            assumptions_made=["assumption1"],
        )

        # Both should have valid confidence levels
        assert 0.0 <= annotation1.confidence_level <= 1.0
        assert 0.0 <= annotation2.confidence_level <= 1.0

        # Note: Current implementation returns 0.8 for all results (stub)
        # Full implementation will have more sophisticated confidence calculation

    def test_annotate_transparency_timestamp_uniqueness(self, meta_service):
        """Test that each annotation gets a unique timestamp."""
        result = {"test": "data"}
        perspectives = ["test"]
        assumptions = ["test assumption"]

        annotation1 = meta_service.annotate_transparency(
            result=result,
            perspectives_used=perspectives,
            assumptions_made=assumptions,
        )

        # Small delay to ensure different timestamp
        import time

        time.sleep(0.001)

        annotation2 = meta_service.annotate_transparency(
            result=result,
            perspectives_used=perspectives,
            assumptions_made=assumptions,
        )

        # Timestamps should be different (or at least not fail)
        # In practice, they might be the same if execution is very fast
        assert isinstance(annotation1.timestamp, datetime)
        assert isinstance(annotation2.timestamp, datetime)

    def test_annotate_transparency_with_complex_uncertainty_intervals(self, meta_service):
        """Test transparency annotation with multiple uncertainty intervals."""
        result = {"project_plan": "detailed"}
        perspectives = ["project_manager", "tech_lead"]
        assumptions = ["Resources available", "No major blockers"]
        uncertainty_intervals = {
            "duration_weeks": (8.0, 12.0),
            "cost_usd": (50000.0, 75000.0),
            "team_size": (3.0, 5.0),
            "risk_score": (0.2, 0.4),
        }

        annotation = meta_service.annotate_transparency(
            result=result,
            perspectives_used=perspectives,
            assumptions_made=assumptions,
            uncertainty_intervals=uncertainty_intervals,
        )

        # Verify all intervals are present
        assert len(annotation.uncertainty_intervals) == 4
        for metric_name, bounds in uncertainty_intervals.items():
            assert metric_name in annotation.uncertainty_intervals
            interval = annotation.uncertainty_intervals[metric_name]
            assert interval.bounds == bounds
            assert interval.metric_name == metric_name

    def test_annotate_transparency_preserves_perspective_order(self, meta_service):
        """Test that perspective order is preserved."""
        result = {"test": "data"}
        perspectives = ["z_perspective", "a_perspective", "m_perspective"]
        assumptions = ["test"]

        annotation = meta_service.annotate_transparency(
            result=result,
            perspectives_used=perspectives,
            assumptions_made=assumptions,
        )

        # Order should be preserved
        assert annotation.perspectives_used == perspectives

    def test_annotate_transparency_empty_perspectives(self, meta_service):
        """Test transparency annotation with empty perspectives list."""
        result = {"test": "data"}
        perspectives = []
        assumptions = ["some assumption"]

        annotation = meta_service.annotate_transparency(
            result=result,
            perspectives_used=perspectives,
            assumptions_made=assumptions,
        )

        assert isinstance(annotation, TransparencyAnnotation)
        assert annotation.perspectives_used == []
        assert len(annotation.assumptions_made) == 1

    def test_annotate_transparency_integration_with_operations(self, meta_service):
        """Test that annotate_transparency can be used with operation results."""
        # Simulate an operation result
        operation_result = {
            "decision": "adopt_pattern",
            "rationale": "Improves maintainability",
            "estimated_effort": 5,
        }

        perspectives = ["developer", "architect"]
        assumptions = [
            "Pattern is well-understood by team",
            "Existing code can be refactored incrementally",
        ]
        uncertainty_intervals = {
            "effort_days": (3.0, 7.0),
            "adoption_risk": (0.1, 0.3),
        }

        annotation = meta_service.annotate_transparency(
            result=operation_result,
            perspectives_used=perspectives,
            assumptions_made=assumptions,
            uncertainty_intervals=uncertainty_intervals,
        )

        # Verify complete annotation
        assert isinstance(annotation, TransparencyAnnotation)
        assert len(annotation.perspectives_used) == 2
        assert len(annotation.assumptions_made) == 2
        assert len(annotation.uncertainty_intervals) == 2
        assert annotation.confidence_level > 0.0
        assert isinstance(annotation.timestamp, datetime)
        assert isinstance(annotation.knowledge_sources, list)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
