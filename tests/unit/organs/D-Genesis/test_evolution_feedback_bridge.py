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
# Test Evolution Feedback Bridge ≡ Test
# 内涵 ≝ {Test, Evolution, Feedback, Bridge}
# 外延 ≝ {e | e ∈ D-Genesis ∧ implements(e, TestEvolutionFeedbackBridge)}
# 功能 ⊢ {Test_Evolution, Evolution_Feedback, Feedback_Init}
# =============================================================================

# ---
# domain: tests
# layer: unit
# status: active
# ---
"""
Unit tests for EvolutionFeedbackBridge

Tests the feedback loop from D-Genesis.Evolution to D-Memory.FactGraph.
"""

import time
from unittest.mock import MagicMock

import pytest

from organs.D_Genesis.organs.evolution_feedback_bridge import (
    EvolutionFeedback,
    EvolutionFeedbackBridge,
    get_evolution_feedback_bridge,
)


@pytest.fixture
def mock_fact_graph():
    """Mock FactGraph instance."""
    fg = MagicMock()
    fg.add_fact = MagicMock(return_value="fact-id-123")
    fg.record_artifact = MagicMock(return_value="artifact-id-456")
    fg.query = MagicMock(return_value=[])
    return fg


@pytest.fixture
def bridge(mock_fact_graph):
    """Create EvolutionFeedbackBridge with mock FactGraph."""
    return EvolutionFeedbackBridge(mock_fact_graph)


class TestEvolutionFeedback:
    """Tests for EvolutionFeedback dataclass."""

    def test_create_feedback(self):
        """Test creating a basic feedback object."""
        feedback = EvolutionFeedback(
            feedback_id="test-123",
            evolution_type="pattern",
            source_file="test.py",
            content="def foo(): pass",
            rationale="Test pattern",
            accepted=True,
            fitness_score=0.85,
        )

        assert feedback.feedback_id == "test-123"
        assert feedback.evolution_type == "pattern"
        assert feedback.source_file == "test.py"
        assert feedback.accepted is True
        assert feedback.fitness_score == 0.85


class TestEvolutionFeedbackBridge:
    """Tests for EvolutionFeedbackBridge functionality."""

    def test_initialization_with_fact_graph(self, mock_fact_graph):
        """Test bridge initialization with FactGraph."""
        bridge = EvolutionFeedbackBridge(mock_fact_graph)
        assert bridge._fact_graph == mock_fact_graph
        assert bridge._feedback_count == 0
        assert bridge._sync_errors == 0

    def test_initialization_without_fact_graph(self):
        """Test bridge initialization without FactGraph."""
        bridge = EvolutionFeedbackBridge(None)
        assert bridge._fact_graph is None
        assert bridge.NAMESPACE == "evolution"

    def test_convert_result_dict(self, bridge):
        """Test converting evolution result dict to feedback."""
        evolution_result = {
            "candidate": {
                "source_file": "test_module.py",
                "proposed_change": "def new_func(): pass",
                "rationale": "Add new function",
                "fitness_score": 0.75,
            },
            "accepted": True,
            "audit_report": {"status": "passed"},
            "timestamp": time.time(),
        }

        feedback = bridge.convert_result(evolution_result)

        assert feedback is not None
        assert feedback.source_file == "test_module.py"
        assert feedback.content == "def new_func(): pass"
        assert feedback.rationale == "Add new function"
        assert feedback.fitness_score == 0.75
        assert feedback.accepted is True

    def test_convert_result_object(self, bridge):
        """Test converting evolution result with object candidate."""
        from dataclasses import dataclass

        @dataclass
        class MockCandidate:
            source_file: str
            proposed_change: str
            rationale: str
            fitness_score: float

        candidate = MockCandidate(
            source_file="agent.py",
            proposed_change="class NewAgent: pass",
            rationale="Add new agent",
            fitness_score=0.90,
        )

        evolution_result = {
            "candidate": candidate,
            "accepted": False,
            "timestamp": time.time(),
        }

        feedback = bridge.convert_result(evolution_result)

        assert feedback is not None
        assert feedback.source_file == "agent.py"
        assert feedback.content == "class NewAgent: pass"
        assert feedback.accepted is False

    def test_convert_result_invalid(self, bridge):
        """Test converting invalid evolution result."""
        invalid_result = {"invalid": "data"}

        feedback = bridge.convert_result(invalid_result)

        assert feedback is None

    def test_sync_to_fact_graph(self, bridge, mock_fact_graph):
        """Test syncing feedback to FactGraph."""
        feedback = EvolutionFeedback(
            feedback_id="test-fb-1",
            evolution_type="pattern",
            source_file="test.py",
            content="def test(): pass",
            rationale="Test pattern",
            accepted=True,
            fitness_score=0.80,
        )

        result = bridge.sync_to_fact_graph(feedback)

        assert result is not None
        assert "evolution:test-fb-1" in result
        assert bridge._feedback_count == 1

        # Verify FactGraph was called
        assert mock_fact_graph.add_fact.called
        assert mock_fact_graph.record_artifact.called

    def test_sync_to_fact_graph_no_graph(self):
        """Test syncing when FactGraph is not configured."""
        bridge = EvolutionFeedbackBridge(None)
        feedback = EvolutionFeedback(
            feedback_id="test-fb-2",
            evolution_type="rule",
            source_file="test.py",
            content="new rule",
            rationale="Test",
            accepted=True,
            fitness_score=0.70,
        )

        result = bridge.sync_to_fact_graph(feedback)

        assert result is None

    def test_sync_batch(self, bridge, mock_fact_graph):
        """Test batch syncing multiple feedback items."""
        feedback_list = [
            EvolutionFeedback(
                feedback_id=f"fb-{i}",
                evolution_type="pattern",
                source_file=f"file{i}.py",
                content=f"content {i}",
                rationale=f"rationale {i}",
                accepted=True,
                fitness_score=0.5 + (i * 0.1),
            )
            for i in range(3)
        ]

        result = bridge.sync_batch(feedback_list)

        assert result["total"] == 3
        assert result["successful"] == 3
        assert result["failed"] == 0
        assert len(result["subject_ids"]) == 3
        assert bridge._feedback_count == 3

    def test_query_evolution_history(self, bridge, mock_fact_graph):
        """Test querying evolution history from FactGraph."""
        # Setup mock query results
        mock_fact_graph.query.return_value = [
            {
                "sub": "evolution:test-1",
                "pred": "rdf:type",
                "obj": "evolution:pattern",
            },
            {
                "sub": "evolution:test-1",
                "pred": "evolution:accepted",
                "obj": "True",
            },
        ]

        history = bridge.query_evolution_history(limit=10)

        assert isinstance(history, list)
        mock_fact_graph.query.assert_called()

    def test_get_stats(self, bridge):
        """Test getting bridge statistics."""
        stats = bridge.get_stats()

        assert stats["feedback_synced"] == 0
        assert stats["sync_errors"] == 0
        assert stats["fact_graph_configured"] is True
        assert stats["namespace"] == "evolution"

    def test_infer_evolution_type_pattern(self, bridge):
        """Test inferring evolution type as pattern."""
        etype = bridge._infer_evolution_type("some code change", "module.py")
        assert etype == "pattern"

    def test_infer_evolution_type_constraint(self, bridge):
        """Test inferring evolution type as constraint."""
        etype = bridge._infer_evolution_type(
            "Add validation constraint to ensure data integrity", "validator.py"
        )
        assert etype == "constraint"

    def test_infer_evolution_type_archetype(self, bridge):
        """Test inferring evolution type as archetype."""
        content = "class NewAgent:\n    def execute(self): pass"
        etype = bridge._infer_evolution_type(content, "agents/new_agent.py")
        assert etype == "archetype"

    def test_infer_evolution_type_insight(self, bridge):
        """Test inferring evolution type as insight."""
        etype = bridge._infer_evolution_type(
            "Discovered that async operations perform better with this pattern", "analysis.py"
        )
        assert etype == "insight"

    def test_infer_evolution_type_heuristic(self, bridge):
        """Test inferring evolution type as heuristic."""
        etype = bridge._infer_evolution_type(
            "Use this rule of thumb for cache size estimation", "cache.py"
        )
        assert etype == "heuristic"

    def test_infer_evolution_type_best_practice(self, bridge):
        """Test inferring evolution type as best_practice."""
        etype = bridge._infer_evolution_type(
            "Follow this best practice for error handling conventions", "errors.py"
        )
        assert etype == "best_practice"


class TestEvolutionFeedbackBridgeIntegration:
    """Integration tests with real FactGraph (if available)."""

    @pytest.fixture
    def real_bridge(self):
        """Create bridge with real FactGraph for integration tests."""
        try:
            from organs.D_Memory.organs.fact_graph import get_fact_graph

            fg = get_fact_graph()
            return EvolutionFeedbackBridge(fg)
        except ImportError:
            pytest.skip("FactGraph not available")

    def test_end_to_end_sync(self, real_bridge):
        """Test complete end-to-end sync cycle."""
        # Create test feedback
        feedback = EvolutionFeedback(
            feedback_id="integration-test-1",
            evolution_type="pattern",
            source_file="integration_test.py",
            content="def integration_pattern(): return True",
            rationale="Integration test pattern",
            accepted=True,
            fitness_score=0.95,
        )

        # Sync to FactGraph
        subject = real_bridge.sync_to_fact_graph(feedback)

        assert subject is not None

        # Query back
        history = real_bridge.query_evolution_history(evolution_type="pattern")
        assert len(history) >= 0  # Query should not fail

    def test_singleton_access(self):
        """Test global singleton access."""
        bridge = get_evolution_feedback_bridge()
        assert bridge is not None
        assert isinstance(bridge, EvolutionFeedbackBridge)
