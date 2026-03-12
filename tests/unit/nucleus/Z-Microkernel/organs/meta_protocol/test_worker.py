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
# Test Worker ≡ Test
# 内涵 ≝ {Test, Worker}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestWorker)}
# 功能 ⊢ {Test_Worker, Init_Test, Validate_Worker}
# =============================================================================

"""
Unit tests for MetaProtocolWorker ISynapseWorker implementation.
"""


import pytest

from nucleus.interfaces import MessageEnvelope
from nucleus.Z_Microkernel.organs.meta_protocol.worker import MetaProtocolWorker


class TestMetaProtocolWorker:
    """Test MetaProtocolWorker functionality."""

    @pytest.fixture
    def worker(self):
        """Create MetaProtocolWorker instance."""
        return MetaProtocolWorker()

    def test_describe_returns_agent_card(self, worker):
        """Test describe() returns valid AgentCard."""
        card = worker.describe()

        assert card.agent_id == "meta-protocol-engine"
        assert card.agent_name == "Meta-Protocol Engine"
        assert len(card.capabilities) == 7
        assert "meta.op1.future_lookback" in card.capabilities
        assert "meta.op7.knowledge_first" in card.capabilities

    def test_describe_includes_metadata(self, worker):
        """Test describe() includes configuration metadata."""
        card = worker.describe()

        assert "compatible_with" in card.metadata
        assert "perspectives" in card.metadata
        assert "scenarios" in card.metadata
        assert card.metadata["mode"] == "delegation"

    def test_accept_handles_unknown_capability(self, worker):
        """Test accept() handles unknown capabilities gracefully."""
        envelope = MessageEnvelope(
            id="test-envelope",
            payload={
                "capability": "meta.unknown.operation",
                "data": "test"
            }
        )

        receipt = worker.accept(envelope)

        assert receipt.status == "REJECTED"
        assert receipt.error is not None
        assert "Unknown capability" in receipt.error

    def test_heartbeat_returns_health_status(self, worker):
        """Test heartbeat() returns valid health status."""
        status = worker.heartbeat()

        assert status["status"] == "healthy"
        assert status["service_mode"] == "delegation"
        assert status["operations_available"] == 7
        assert status["config_loaded"] is True

    def test_eu_cost_calculation(self, worker):
        """Test EU cost calculation for different operations."""
        # Test op1 (base cost 10.0)
        cost1 = worker._calculate_eu_cost("meta.op1.future_lookback", 1000.0)
        assert cost1 == 11.0  # 10.0 base + 1.0 time

        # Test op2 (base cost 15.0)
        cost2 = worker._calculate_eu_cost("meta.op2.multi_perspective", 2000.0)
        assert cost2 == 17.0  # 15.0 base + 2.0 time

        # Test op7 (base cost 5.0)
        cost7 = worker._calculate_eu_cost("meta.op7.knowledge_first", 500.0)
        assert cost7 == 5.5  # 5.0 base + 0.5 time

    def test_accept_includes_execution_time(self, worker):
        """Test accept() includes execution time in metadata."""
        envelope = MessageEnvelope(
            id="test-envelope",
            payload={
                "capability": "meta.op7.knowledge_first",
                "query": "test query",
                "knowledge_sources": None,
                "context": {}
            }
        )

        receipt = worker.accept(envelope)

        assert "execution_time_ms" in receipt.metadata
        assert isinstance(receipt.metadata["execution_time_ms"], (int, float))
        assert receipt.metadata["execution_time_ms"] >= 0

    def test_accept_includes_confidence_level(self, worker):
        """Test accept() includes confidence level in metadata."""
        envelope = MessageEnvelope(
            id="test-envelope",
            payload={
                "capability": "meta.op7.knowledge_first",
                "query": "test query",
                "knowledge_sources": None,
                "context": {}
            }
        )

        receipt = worker.accept(envelope)

        if receipt.status == "ACCEPTED":
            assert "confidence_level" in receipt.metadata
            assert 0.0 <= receipt.metadata["confidence_level"] <= 1.0


class TestMetaProtocolWorkerRouting:
    """Test capability routing logic."""

    @pytest.fixture
    def worker(self):
        """Create MetaProtocolWorker instance."""
        return MetaProtocolWorker()

    def test_route_op1_future_lookback(self, worker):
        """Test routing to op1_future_lookback."""
        envelope = MessageEnvelope(
            id="test",
            payload={
                "capability": "meta.op1.future_lookback",
                "decision": "test decision",
                "timepoint": "3 years",
                "context": {}
            }
        )

        receipt = worker.accept(envelope)
        assert receipt.metadata["operation"] == "meta.op1.future_lookback"

    def test_route_op2_multi_perspective(self, worker):
        """Test routing to op2_multi_perspective_analysis."""
        envelope = MessageEnvelope(
            id="test",
            payload={
                "capability": "meta.op2.multi_perspective",
                "problem": "test problem",
                "perspectives": None,
                "context": {}
            }
        )

        receipt = worker.accept(envelope)
        assert receipt.metadata["operation"] == "meta.op2.multi_perspective"

    def test_route_op7_knowledge_first(self, worker):
        """Test routing to op7_knowledge_first."""
        envelope = MessageEnvelope(
            id="test",
            payload={
                "capability": "meta.op7.knowledge_first",
                "query": "test query",
                "knowledge_sources": None,
                "context": {}
            }
        )

        receipt = worker.accept(envelope)
        assert receipt.metadata["operation"] == "meta.op7.knowledge_first"
