from __future__ import annotations

"""
---
Type: Test
Layer: L4
Domain: D-Economy
Status: ACTIVE
Updated: 2026-03-18
Authority: TRK-014
Keywords: [circuit, breaker, reputation, isolation, integration]
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Circuit Breaker ≡ Test
# 内涵 ≝ {Test, Circuit, Breaker}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestCircuitBreaker)}
# 功能 ⊢ {Test_Circuit, Circuit_Breaker, Breaker_Init}
# =============================================================================


# =============================================================================
# tests/integration/test_circuit_breaker.py
# Integration tests — TRK-014 Circuit Breaker Pattern
# =============================================================================

import time

import pytest

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def reputation_ledger():
    """Create a ReputationLedger with in-memory database."""
    from organs.D_Economy.organs.reputation_ledger import ReputationLedger

    ledger = ReputationLedger(db_path=":memory:")
    return ledger


@pytest.fixture
def agent_matcher(reputation_ledger):
    """Create an AgentMatcher with reputation ledger injected."""
    from organs.D_Execution.organs.symphony.agent_matcher import AgentMatcher

    matcher = AgentMatcher()
    matcher.set_reputation_source(reputation_ledger)
    return matcher


@pytest.fixture
def sample_agents():
    """Create sample agent profiles for testing."""
    from organs.D_Execution.organs.symphony.models import AgentCapability, AgentProfile

    agents = [
        AgentProfile(
            agent_id=f"node-{i}",
            capabilities={
                AgentCapability.CODE_GENERATION: 0.8,
                AgentCapability.CODE_REVIEW: 0.7,
            },
            historical_performance={"task_1": 0.8},
            current_load=0.3,
            specialization="coding",
        )
        for i in range(5)
    ]
    return agents


@pytest.fixture
def sample_task():
    """Create a sample task requirement."""
    from organs.D_Execution.organs.symphony.models import AgentCapability, TaskRequirement

    return TaskRequirement(
        task_id="test-task-001",
        required_capabilities={AgentCapability.CODE_GENERATION},
        complexity=5,
        priority=5,
    )


# ---------------------------------------------------------------------------
# Tests: Circuit Breaker Trip on Low Reputation
# ---------------------------------------------------------------------------


class TestCircuitBreakerTrip:
    """Test circuit breaker trips when reputation drops below threshold."""

    def test_circuit_opens_on_low_reputation(self, reputation_ledger):
        """Circuit breaker should trip when reputation < 0.3."""
        node_id = "test-node-low-rep"

        # Report multiple failures to drive reputation down
        for _ in range(5):
            reputation_ledger.report_outcome(node_id, success=False, quality=0.1)

        # Verify reputation is below threshold
        final_reputation = reputation_ledger.get_reputation(node_id)
        assert final_reputation < 0.3, f"Reputation {final_reputation} should be below 0.3"

        # Verify circuit is open
        assert reputation_ledger.is_node_circuit_open(node_id), "Circuit should be open"


# ---------------------------------------------------------------------------
# Tests: Circuit Breaker Auto-Reset
# ---------------------------------------------------------------------------


class TestCircuitBreakerReset:
    """Test circuit breaker auto-resets after duration expires."""

    def test_circuit_resets_after_duration(self, reputation_ledger):
        """Circuit should reset after CIRCUIT_BREAK_DURATION seconds."""
        from organs.D_Economy.organs.reputation_ledger import CIRCUIT_BREAK_DURATION

        node_id = "test-node-reset"

        # Trip the circuit
        reputation_ledger.report_outcome(node_id, success=False, quality=0.1)
        reputation_ledger.report_outcome(node_id, success=False, quality=0.1)
        reputation_ledger.report_outcome(node_id, success=False, quality=0.1)

        # Verify circuit is open
        assert reputation_ledger.is_node_circuit_open(node_id), "Circuit should be open"

        # Manually set circuit_opened_at to past time using ledger's connection
        now = time.time()
        past_time = now - CIRCUIT_BREAK_DURATION - 10  # 10 seconds ago

        conn = reputation_ledger._persistent_conn
        conn.execute(
            "UPDATE reputation_nodes SET circuit_opened_at = ? WHERE node_id = ?",
            (past_time, node_id),
        )
        conn.commit()

        # Verify circuit is now closed (auto-reset)
        assert not reputation_ledger.is_node_circuit_open(node_id), "Circuit should be auto-reset"


# ---------------------------------------------------------------------------
# Tests: Circuit Breaker Exclusion from Agent Matching
# ---------------------------------------------------------------------------


class TestCircuitBreakerExclusion:
    """Test that circuit-open nodes are excluded from matching."""

    def test_circuit_breaker_exclusion(
        self, agent_matcher, reputation_ledger, sample_agents, sample_task
    ):
        """Nodes with open circuits should be excluded from candidate list."""
        # Identify first node to trip
        bad_node = sample_agents[0].agent_id

        # Trip the circuit for bad_node
        for _ in range(5):
            reputation_ledger.report_outcome(bad_node, success=False, quality=0.1)

        # Verify circuit is open
        assert reputation_ledger.is_node_circuit_open(bad_node), (
            "Circuit should be open for bad node"
        )

        # Match should succeed but exclude bad_node
        best_agent, result = agent_matcher.match(sample_task, sample_agents)

        # Verify the matched agent is NOT the bad node
        assert best_agent.agent_id != bad_node, "Bad node should be excluded from matching"
        assert result.score > 0, "Should have a valid match score"

    def test_all_nodes_isolated_raises_error(
        self, agent_matcher, reputation_ledger, sample_agents, sample_task
    ):
        """Should raise ValueError when all nodes are isolated."""
        # Trip circuits for ALL nodes
        for agent in sample_agents:
            for _ in range(5):
                reputation_ledger.report_outcome(agent.agent_id, success=False, quality=0.1)

        # All circuits should be open
        for agent in sample_agents:
            assert agent_matcher._reputation_ledger.is_node_circuit_open(agent.agent_id)

        # Matching should raise ValueError
        with pytest.raises(ValueError, match="所有 Agent 均被熔断器隔离"):
            agent_matcher.match(sample_task, sample_agents)


# ---------------------------------------------------------------------------
# Tests: Time Decay
# ---------------------------------------------------------------------------


class TestTimeDecay:
    """Test time decay functionality."""

    def test_time_decay_reduces_old_scores(self, reputation_ledger):
        """Old reputation scores should decay over time."""
        node_id = "test-node-decay"

        # Set a good reputation
        reputation_ledger.report_outcome(node_id, success=True, quality=0.9)
        initial_reputation = reputation_ledger.get_reputation(node_id)

        # Manually age the reputation using the ledger's connection
        old_time = time.time() - 86400  # 1 day ago
        conn = reputation_ledger._persistent_conn
        conn.execute(
            "UPDATE reputation_nodes SET last_updated = ? WHERE node_id = ?",
            (old_time, node_id),
        )
        conn.commit()

        # Get decayed reputation
        decayed_reputation = reputation_ledger.get_reputation(node_id)

        # Decayed reputation should be lower
        assert decayed_reputation < initial_reputation, "Old scores should decay"


# ---------------------------------------------------------------------------
# Tests: IQR Anomaly Detection
# ---------------------------------------------------------------------------


class TestIQROutliers:
    """Test IQR-based anomaly detection."""

    def test_detect_anomalies_identifies_outliers(self, reputation_ledger):
        """IQR method should identify statistical outliers."""
        # Create normal nodes
        for i in range(10):
            node_id = f"normal-node-{i}"
            reputation_ledger.report_outcome(node_id, success=True, quality=0.7)

        # Create one outlier (very low reputation)
        outlier_node = "outlier-node-bad"
        for _ in range(5):
            reputation_ledger.report_outcome(outlier_node, success=False, quality=0.1)

        # Create one outlier (very high reputation)
        outlier_node_high = "outlier-node-good"
        for _ in range(5):
            reputation_ledger.report_outcome(outlier_node_high, success=True, quality=1.0)

        # Detect anomalies
        anomalies = reputation_ledger.detect_anomalies()

        # Should include the outliers
        assert len(anomalies) >= 1, "Should detect at least one anomaly"
        assert any("outlier" in node for node in anomalies), "Should identify outlier nodes"


# ---------------------------------------------------------------------------
# Tests: Manual Circuit Reset
# ---------------------------------------------------------------------------


class TestManualCircuitReset:
    """Test manual circuit reset functionality."""

    def test_manual_reset_closes_circuit(self, reputation_ledger):
        """Manual reset should close the circuit immediately."""
        node_id = "test-node-manual-reset"

        # Trip the circuit
        for _ in range(5):
            reputation_ledger.report_outcome(node_id, success=False, quality=0.1)

        # Verify circuit is open
        assert reputation_ledger.is_node_circuit_open(node_id)

        # Manually reset
        reputation_ledger.reset_circuit(node_id)

        # Verify circuit is now closed
        assert not reputation_ledger.is_node_circuit_open(node_id), (
            "Circuit should be closed after manual reset"
        )
