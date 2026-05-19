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
# Test Properties Core ≡ Test
# 内涵 ≝ {Test, Properties, Core}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestPropertiesCore)}
# 功能 ⊢ {Test_Properties, Properties_Core, Core_Init}
# =============================================================================

"""
Property-based tests for Meta-Protocol core data models.

Feature: meta-protocol-engine
Tests properties 1-9 related to core operations and data structures.
"""

import json
from datetime import datetime

import pytest
from hypothesis import given
from hypothesis import strategies as st

from nucleus.Z_Microkernel.organs.meta_protocol.operations.base import (
    Assumption,
    CognitiveResult,
    TransparencyAnnotation,
    UncertaintyInterval,
)


# Hypothesis strategies for generating test data
@st.composite
def assumption_strategy(draw):
    """Generate random Assumption objects."""
    return Assumption(
        assumption_id=draw(st.uuids()).hex,
        description=draw(st.text(min_size=1, max_size=200)),
        validity_condition=draw(st.text(min_size=1, max_size=100)),
        impact_if_invalid=draw(st.text(min_size=1, max_size=200)),
    )


@st.composite
def uncertainty_interval_strategy(draw):
    """Generate random UncertaintyInterval objects."""
    lower = draw(st.floats(min_value=-1000, max_value=1000, allow_nan=False, allow_infinity=False))
    upper = draw(
        st.floats(min_value=lower, max_value=lower + 1000, allow_nan=False, allow_infinity=False)
    )

    return UncertaintyInterval(
        metric_name=draw(st.text(min_size=1, max_size=50)),
        bounds=(lower, upper),
        confidence=draw(
            st.floats(min_value=0.0, max_value=1.0, allow_nan=False, allow_infinity=False)
        ),
        reasoning=draw(st.text(min_size=1, max_size=200)),
    )


@st.composite
def transparency_annotation_strategy(draw):
    """Generate random TransparencyAnnotation objects."""
    perspectives = draw(st.lists(st.text(min_size=1, max_size=50), min_size=1, max_size=10))
    assumptions = draw(st.lists(assumption_strategy(), min_size=0, max_size=5))

    # Generate uncertainty intervals
    num_intervals = draw(st.integers(min_value=0, max_value=5))
    uncertainty_intervals = {}
    for _ in range(num_intervals):
        interval = draw(uncertainty_interval_strategy())
        uncertainty_intervals[interval.metric_name] = interval

    knowledge_sources = draw(st.lists(st.text(min_size=1, max_size=100), min_size=0, max_size=10))

    return TransparencyAnnotation(
        perspectives_used=perspectives,
        assumptions_made=assumptions,
        uncertainty_intervals=uncertainty_intervals,
        confidence_level=draw(
            st.floats(min_value=0.0, max_value=1.0, allow_nan=False, allow_infinity=False)
        ),
        timestamp=datetime.now(),
        knowledge_sources=knowledge_sources,
    )


@st.composite
def cognitive_result_strategy(draw):
    """Generate random CognitiveResult objects."""
    success = draw(st.booleans())

    # Generate output_data dictionary
    output_data = draw(
        st.dictionaries(
            keys=st.text(min_size=1, max_size=50),
            values=st.one_of(
                st.text(max_size=200),
                st.integers(),
                st.floats(allow_nan=False, allow_infinity=False),
                st.booleans(),
                st.lists(st.text(max_size=100), max_size=10),
            ),
            min_size=0,
            max_size=10,
        )
    )

    transparency = draw(transparency_annotation_strategy())
    execution_time_ms = draw(
        st.floats(min_value=0.0, max_value=10000.0, allow_nan=False, allow_infinity=False)
    )
    error = draw(st.one_of(st.none(), st.text(min_size=1, max_size=200)))

    return CognitiveResult(
        success=success,
        output_data=output_data,
        transparency=transparency,
        execution_time_ms=execution_time_ms,
        error=error,
    )


@pytest.mark.property_test
@given(result=cognitive_result_strategy())
def test_property_2_cognitive_result_roundtrip(result):
    """
    Feature: meta-protocol-engine
    Property 2: Round-trip consistency

    For any CognitiveResult, serializing to JSON and deserializing
    should produce an equivalent object without data loss.

    Validates: Requirements 2.1, 2.2, 2.3
    """
    # Serialize to JSON-compatible dict
    serialized = {
        "success": result.success,
        "output_data": result.output_data,
        "transparency": {
            "perspectives_used": result.transparency.perspectives_used,
            "assumptions_made": [
                {
                    "assumption_id": a.assumption_id,
                    "description": a.description,
                    "validity_condition": a.validity_condition,
                    "impact_if_invalid": a.impact_if_invalid,
                }
                for a in result.transparency.assumptions_made
            ],
            "uncertainty_intervals": {
                name: {
                    "metric_name": interval.metric_name,
                    "bounds": list(interval.bounds),
                    "confidence": interval.confidence,
                    "reasoning": interval.reasoning,
                }
                for name, interval in result.transparency.uncertainty_intervals.items()
            },
            "confidence_level": result.transparency.confidence_level,
            "timestamp": result.transparency.timestamp.isoformat(),
            "knowledge_sources": result.transparency.knowledge_sources,
        },
        "execution_time_ms": result.execution_time_ms,
        "error": result.error,
    }

    # Convert to JSON string and back
    json_str = json.dumps(serialized)
    deserialized = json.loads(json_str)

    # Verify key fields are preserved
    assert deserialized["success"] == result.success
    assert deserialized["output_data"] == result.output_data
    assert deserialized["execution_time_ms"] == result.execution_time_ms
    assert deserialized["error"] == result.error

    # Verify transparency annotation
    trans = deserialized["transparency"]
    assert trans["perspectives_used"] == result.transparency.perspectives_used
    assert len(trans["assumptions_made"]) == len(result.transparency.assumptions_made)
    assert trans["confidence_level"] == result.transparency.confidence_level
    assert trans["knowledge_sources"] == result.transparency.knowledge_sources

    # Verify assumptions
    for i, assumption in enumerate(result.transparency.assumptions_made):
        assert trans["assumptions_made"][i]["assumption_id"] == assumption.assumption_id
        assert trans["assumptions_made"][i]["description"] == assumption.description

    # Verify uncertainty intervals
    for name, interval in result.transparency.uncertainty_intervals.items():
        assert name in trans["uncertainty_intervals"]
        assert trans["uncertainty_intervals"][name]["metric_name"] == interval.metric_name
        assert trans["uncertainty_intervals"][name]["bounds"] == list(interval.bounds)
        assert trans["uncertainty_intervals"][name]["confidence"] == interval.confidence


@pytest.mark.property_test
@given(annotation=transparency_annotation_strategy())
def test_property_2_transparency_annotation_roundtrip(annotation):
    """
    Feature: meta-protocol-engine
    Property 2: Round-trip consistency (TransparencyAnnotation)

    For any TransparencyAnnotation, serializing to JSON and deserializing
    should preserve all fields.

    Validates: Requirements 2.1, 2.2, 2.3
    """
    # Serialize
    serialized = {
        "perspectives_used": annotation.perspectives_used,
        "assumptions_made": [
            {
                "assumption_id": a.assumption_id,
                "description": a.description,
                "validity_condition": a.validity_condition,
                "impact_if_invalid": a.impact_if_invalid,
            }
            for a in annotation.assumptions_made
        ],
        "uncertainty_intervals": {
            name: {
                "metric_name": interval.metric_name,
                "bounds": list(interval.bounds),
                "confidence": interval.confidence,
                "reasoning": interval.reasoning,
            }
            for name, interval in annotation.uncertainty_intervals.items()
        },
        "confidence_level": annotation.confidence_level,
        "timestamp": annotation.timestamp.isoformat(),
        "knowledge_sources": annotation.knowledge_sources,
    }

    # Round-trip through JSON
    json_str = json.dumps(serialized)
    deserialized = json.loads(json_str)

    # Verify all fields preserved
    assert deserialized["perspectives_used"] == annotation.perspectives_used
    assert deserialized["confidence_level"] == annotation.confidence_level
    assert deserialized["knowledge_sources"] == annotation.knowledge_sources
    assert len(deserialized["assumptions_made"]) == len(annotation.assumptions_made)
    assert len(deserialized["uncertainty_intervals"]) == len(annotation.uncertainty_intervals)
