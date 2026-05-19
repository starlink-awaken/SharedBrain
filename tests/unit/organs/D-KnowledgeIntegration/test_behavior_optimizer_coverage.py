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
# Test Behavior Optimizer Coverage ≡ Test
# 内涵 ≝ {Test, Behavior, Optimizer, Coverage}
# 外延 ≝ {e | e ∈ D-KnowledgeIntegration ∧ implements(e, TestBehaviorOptimizerCoverage)}
# 功能 ⊢ {Test_Behavior, Behavior_Optimizer, Optimizer_Init}
# =============================================================================

"""
Coverage boost for behavior_optimizer.py - behavior optimization proposal generation.

Tests BehaviorOptimizer proposal generation from evolution patterns.
"""


from dataclasses import dataclass
from unittest.mock import Mock

import pytest


# Define EvolutionPattern locally to avoid numpy import issues
@dataclass
class EvolutionPattern:
    """进化模式数据结构"""

    pattern_id: str
    pattern_type: str
    facts: list[tuple[str, str, str]]
    confidence: float
    frequency: int
    source_context: dict
    extracted_at: float
    validated: bool = False


from organs.D_KnowledgeIntegration.services.optimize.behavior_optimizer import (
    BehaviorOptimizer,
)


class TestBehaviorOptimizerInit:
    """Test BehaviorOptimizer initialization."""

    def test_init_with_defaults(self):
        """Test initialization with default parameters."""
        mock_fg = Mock()
        optimizer = BehaviorOptimizer(mock_fg)

        assert optimizer.fact_graph is mock_fg
        assert optimizer.min_pattern_confidence == 0.6
        assert optimizer._stats["total_proposals"] == 0
        assert optimizer._stats["proposals_accepted"] == 0

    def test_init_with_custom_confidence(self):
        """Test initialization with custom confidence threshold."""
        mock_fg = Mock()
        optimizer = BehaviorOptimizer(mock_fg, min_pattern_confidence=0.8)

        assert optimizer.min_pattern_confidence == 0.8


class TestGenerateProposals:
    """Test proposal generation."""

    @pytest.mark.asyncio
    async def test_generate_proposals_with_none_patterns(self):
        """Test proposal generation when patterns is None."""
        mock_fg = Mock()
        optimizer = BehaviorOptimizer(mock_fg)

        proposals = await optimizer.generate_proposals("test_component", None)

        # Should generate generic proposal when no patterns available
        assert len(proposals) >= 1
        assert proposals[0]["type"] == "recommendation"

    @pytest.mark.asyncio
    async def test_generate_proposals_with_empty_patterns(self):
        """Test proposal generation with empty patterns list."""
        mock_fg = Mock()
        optimizer = BehaviorOptimizer(mock_fg)

        proposals = await optimizer.generate_proposals("test_component", [])

        # Should generate generic proposal
        assert len(proposals) == 1
        assert proposals[0]["type"] == "recommendation"

    @pytest.mark.asyncio
    async def test_generate_proposals_filters_low_confidence(self):
        """Test that low confidence patterns are filtered out."""
        mock_fg = Mock()
        optimizer = BehaviorOptimizer(mock_fg, min_pattern_confidence=0.7)

        pattern = EvolutionPattern(
            pattern_id="low-conf",
            pattern_type="FREQUENT",
            facts=[("s1", "p1", "o1")],
            confidence=0.5,
            frequency=1,
            source_context={},
            extracted_at=1234567890.0,
        )

        proposals = await optimizer.generate_proposals("test", [pattern])

        # Low confidence pattern should be filtered
        assert len(proposals) == 1
        assert proposals[0]["type"] == "recommendation"

    @pytest.mark.asyncio
    async def test_generate_proposals_updates_stats(self):
        """Test that proposal generation updates statistics."""
        mock_fg = Mock()
        optimizer = BehaviorOptimizer(mock_fg)

        pattern = EvolutionPattern(
            pattern_id="test",
            pattern_type="FREQUENT",
            facts=[("s1", "p1", "o1")],
            confidence=0.8,
            frequency=5,
            source_context={},
            extracted_at=1234567890.0,
        )

        await optimizer.generate_proposals("test", [pattern])

        stats = optimizer.get_stats()
        assert stats["total_proposals"] >= 1
        assert stats["last_generation"] is not None


class TestAnalyzePatternToProposal:
    """Test pattern analysis methods."""

    def test_analyze_frequent_pattern(self):
        """Test FREQUENT pattern analysis."""
        mock_fg = Mock()
        optimizer = BehaviorOptimizer(mock_fg)

        pattern = EvolutionPattern(
            pattern_id="freq-1",
            pattern_type="FREQUENT",
            facts=[("s1", "p1", "o1"), ("s2", "p1", "o2")],
            confidence=0.9,
            frequency=10,
            source_context={},
            extracted_at=1234567890.0,
        )

        proposal = optimizer._analyze_pattern_to_proposal(pattern, "test_component")

        assert proposal is not None
        assert proposal["type"] == "optimization"
        assert proposal["priority"] == "high"
        assert "frequent" in proposal["title"].lower()

    def test_analyze_correlation_pattern(self):
        """Test CORRELATION pattern analysis."""
        mock_fg = Mock()
        optimizer = BehaviorOptimizer(mock_fg)

        pattern = EvolutionPattern(
            pattern_id="corr-1",
            pattern_type="CORRELATION",
            facts=[("s1", "p1", "o1")],
            confidence=0.7,
            frequency=3,
            source_context={},
            extracted_at=1234567890.0,
        )

        proposal = optimizer._analyze_pattern_to_proposal(pattern, "test_component")

        assert proposal is not None
        assert proposal["type"] == "insight"
        assert "correlation" in proposal["title"].lower()

    def test_analyze_success_pattern(self):
        """Test SUCCESS pattern analysis."""
        mock_fg = Mock()
        optimizer = BehaviorOptimizer(mock_fg)

        pattern = EvolutionPattern(
            pattern_id="succ-1",
            pattern_type="SUCCESS",
            facts=[("s1", "p1", "o1")],
            confidence=0.8,
            frequency=5,
            source_context={},
            extracted_at=1234567890.0,
        )

        proposal = optimizer._analyze_pattern_to_proposal(pattern, "test_component")

        assert proposal is not None
        assert proposal["type"] == "best_practice"
        assert proposal["priority"] == "low"

    def test_analyze_failure_pattern(self):
        """Test FAILURE pattern analysis."""
        mock_fg = Mock()
        optimizer = BehaviorOptimizer(mock_fg)

        pattern = EvolutionPattern(
            pattern_id="fail-1",
            pattern_type="FAILURE",
            facts=[("s1", "p1", "o1")],
            confidence=0.9,
            frequency=2,
            source_context={},
            extracted_at=1234567890.0,
        )

        proposal = optimizer._analyze_pattern_to_proposal(pattern, "test_component")

        assert proposal is not None
        assert proposal["type"] == "improvement"
        assert proposal["priority"] == "high"
        assert "failure" in proposal["title"].lower()

    def test_analyze_unknown_pattern_type(self):
        """Test unknown pattern type falls back to general."""
        mock_fg = Mock()
        optimizer = BehaviorOptimizer(mock_fg)

        pattern = EvolutionPattern(
            pattern_id="unknown-1",
            pattern_type="UNKNOWN_TYPE",
            facts=[("s1", "p1", "o1")],
            confidence=0.7,
            frequency=3,
            source_context={},
            extracted_at=1234567890.0,
        )

        proposal = optimizer._analyze_pattern_to_proposal(pattern, "test_component")

        assert proposal is not None
        assert proposal["type"] == "analysis"


class TestProposalStructure:
    """Test generated proposal structure."""

    def test_frequent_proposal_has_required_fields(self):
        """Test FREQUENT proposal has all required fields."""
        mock_fg = Mock()
        optimizer = BehaviorOptimizer(mock_fg)

        pattern = EvolutionPattern(
            pattern_id="test",
            pattern_type="FREQUENT",
            facts=[("s1", "p1", "o1")],
            confidence=0.8,
            frequency=5,
            source_context={},
            extracted_at=1234567890.0,
        )

        proposal = optimizer._proposal_from_frequent_pattern(pattern, "test")

        # Check required fields
        required_fields = [
            "proposal_id",
            "type",
            "priority",
            "title",
            "description",
            "pattern_id",
            "confidence",
            "suggested_actions",
            "target_component",
            "created_at",
            "status",
        ]

        for field in required_fields:
            assert field in proposal

        # Check field types
        assert isinstance(proposal["proposal_id"], str)
        assert isinstance(proposal["suggested_actions"], list)
        assert proposal["status"] == "pending"

    def test_correlation_proposal_structure(self):
        """Test CORRELATION proposal structure."""
        mock_fg = Mock()
        optimizer = BehaviorOptimizer(mock_fg)

        pattern = EvolutionPattern(
            pattern_id="test",
            pattern_type="CORRELATION",
            facts=[("s1", "p1", "o1")],
            confidence=0.75,
            frequency=4,
            source_context={},
            extracted_at=1234567890.0,
        )

        proposal = optimizer._proposal_from_correlation_pattern(pattern, "test")

        assert proposal["type"] == "insight"
        assert proposal["priority"] == "medium"
        assert len(proposal["suggested_actions"]) > 0

    def test_failure_proposal_high_priority(self):
        """Test FAILURE proposals get high priority."""
        mock_fg = Mock()
        optimizer = BehaviorOptimizer(mock_fg)

        pattern = EvolutionPattern(
            pattern_id="test",
            pattern_type="FAILURE",
            facts=[("s1", "p1", "o1")],
            confidence=0.6,
            frequency=2,
            source_context={},
            extracted_at=1234567890.0,
        )

        proposal = optimizer._proposal_from_failure_pattern(pattern, "test")

        assert proposal["priority"] == "high"
        assert "validation" in str(proposal["suggested_actions"]).lower()


class TestGenericProposal:
    """Test generic proposal generation."""

    def test_generate_generic_proposal(self):
        """Test generic proposal generation."""
        mock_fg = Mock()
        optimizer = BehaviorOptimizer(mock_fg)

        proposal = optimizer._generate_generic_proposal("test_component")

        assert proposal["type"] == "recommendation"
        assert proposal["priority"] == "low"
        assert proposal["pattern_id"] is None
        assert proposal["confidence"] == 0.0
        assert "test_component" in proposal["title"]


class TestStatsAndAcceptance:
    """Test statistics and proposal acceptance."""

    @pytest.mark.asyncio
    async def test_accept_proposal_increments_counter(self):
        """Test accepting proposal increments counter."""
        mock_fg = Mock()
        optimizer = BehaviorOptimizer(mock_fg)

        stats_before = optimizer.get_stats()
        accepted_before = stats_before["proposals_accepted"]

        result = await optimizer.accept_proposal("proposal-123")

        assert result is True

        stats_after = optimizer.get_stats()
        assert stats_after["proposals_accepted"] == accepted_before + 1

    def test_get_stats_returns_copy(self):
        """Test get_stats returns a copy, not the original dict."""
        mock_fg = Mock()
        optimizer = BehaviorOptimizer(mock_fg)

        stats1 = optimizer.get_stats()
        stats2 = optimizer.get_stats()

        # Modifying returned dict should not affect internal state
        stats1["total_proposals"] = 999

        assert optimizer._stats["total_proposals"] != 999
        assert stats2["total_proposals"] != 999


class TestPriorityAssignment:
    """Test priority assignment based on confidence."""

    def test_high_confidence_gets_high_priority(self):
        """Test patterns with >0.8 confidence get high priority."""
        mock_fg = Mock()
        optimizer = BehaviorOptimizer(mock_fg)

        pattern = EvolutionPattern(
            pattern_id="test",
            pattern_type="FREQUENT",
            facts=[("s1", "p1", "o1")],
            confidence=0.9,
            frequency=10,
            source_context={},
            extracted_at=1234567890.0,
        )

        proposal = optimizer._proposal_from_frequent_pattern(pattern, "test")

        assert proposal["priority"] == "high"

    def test_medium_confidence_gets_medium_priority(self):
        """Test patterns with 0.6-0.8 confidence get medium priority."""
        mock_fg = Mock()
        optimizer = BehaviorOptimizer(mock_fg)

        pattern = EvolutionPattern(
            pattern_id="test",
            pattern_type="FREQUENT",
            facts=[("s1", "p1", "o1")],
            confidence=0.7,
            frequency=5,
            source_context={},
            extracted_at=1234567890.0,
        )

        proposal = optimizer._proposal_from_frequent_pattern(pattern, "test")

        assert proposal["priority"] == "medium"


class TestFetchRecentPatterns:
    """Test _fetch_recent_patterns method."""

    @pytest.mark.asyncio
    async def test_fetch_recent_patterns(self):
        """Test _fetch_recent_patterns returns empty list."""
        mock_fg = Mock()
        optimizer = BehaviorOptimizer(mock_fg)

        patterns = await optimizer._fetch_recent_patterns("test_component")

        assert isinstance(patterns, list)
        assert len(patterns) == 0
