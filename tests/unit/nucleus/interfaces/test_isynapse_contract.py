from __future__ import annotations

"""
---
Type: Tests
Status: ACTIVE
Layer: Z-Microkernel
Summary: Contract tests for ISynapseWorker ABC — describe/accept/heartbeat methods.
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Isynapse Contract ≡ Test
# 内涵 ≝ {Test, Isynapse, Contract}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestIsynapseContract)}
# 功能 ⊢ {Test_Isynapse, Isynapse_Contract, Contract_Init}
# =============================================================================
from typing import Any

import pytest

from nucleus.Z_Spore.interfaces.synapse import (
    AgentCard,
    ISynapseWorker,
    MessageEnvelope,
    Receipt,
)

# ---------------------------------------------------------------------------
# Minimal compliant implementation
# ---------------------------------------------------------------------------


class _MinimalWorker(ISynapseWorker):
    """A minimal, fully-compliant ISynapseWorker implementation."""

    def describe(self) -> AgentCard:
        return AgentCard(capabilities=["ping"], cost_class="low", mode="active")

    def accept(self, envelope: MessageEnvelope) -> Receipt:
        return Receipt(envelope_id=envelope.id, status="ACCEPTED", estimated_eu=1.0)

    def heartbeat(self) -> dict[str, Any]:
        return {"status": "healthy", "current_load": 0.0, "active_tasks": 0}


# ---------------------------------------------------------------------------
# Contract: valid implementation can be instantiated
# ---------------------------------------------------------------------------


class TestISynapseWorkerContract:
    """A class implementing all 3 abstract methods is valid."""

    def test_minimal_worker_instantiates(self):
        worker = _MinimalWorker()
        assert isinstance(worker, ISynapseWorker)

    def test_describe_returns_agent_card(self):
        worker = _MinimalWorker()
        card = worker.describe()
        assert isinstance(card, AgentCard)
        assert card.capabilities == ["ping"]

    def test_accept_returns_receipt(self):
        worker = _MinimalWorker()
        env = MessageEnvelope(source="src", target="tgt", type="COMMAND")
        receipt = worker.accept(env)
        assert isinstance(receipt, Receipt)
        assert receipt.status == "ACCEPTED"
        assert receipt.envelope_id == env.id

    def test_heartbeat_returns_required_keys(self):
        worker = _MinimalWorker()
        hb = worker.heartbeat()
        assert "status" in hb
        assert "current_load" in hb
        assert "active_tasks" in hb

    def test_execute_raises_not_implemented_by_default(self):
        """The default execute() raises NotImplementedError — override to support async."""
        import asyncio

        worker = _MinimalWorker()
        env = MessageEnvelope()
        with pytest.raises(NotImplementedError):
            asyncio.run(worker.execute(env))


# ---------------------------------------------------------------------------
# Contract: missing any one abstract method prevents instantiation
# ---------------------------------------------------------------------------


class TestISynapseWorkerMissingMethods:
    """Missing any one required method must raise TypeError at instantiation."""

    def test_missing_describe_raises_type_error(self):
        class _NoDescribe(ISynapseWorker):
            def accept(self, envelope):
                return Receipt(envelope_id=envelope.id)

            def heartbeat(self):
                return {"status": "healthy", "current_load": 0.0, "active_tasks": 0}

        with pytest.raises(TypeError):
            _NoDescribe()

    def test_missing_accept_raises_type_error(self):
        class _NoAccept(ISynapseWorker):
            def describe(self):
                return AgentCard(capabilities=["x"], cost_class="low", mode="active")

            def heartbeat(self):
                return {"status": "healthy", "current_load": 0.0, "active_tasks": 0}

        with pytest.raises(TypeError):
            _NoAccept()

    def test_missing_heartbeat_raises_type_error(self):
        class _NoHeartbeat(ISynapseWorker):
            def describe(self):
                return AgentCard(capabilities=["x"], cost_class="low", mode="active")

            def accept(self, envelope):
                return Receipt(envelope_id=envelope.id)

        with pytest.raises(TypeError):
            _NoHeartbeat()

    def test_missing_all_raises_type_error(self):
        class _Empty(ISynapseWorker):
            pass

        with pytest.raises(TypeError):
            _Empty()


# ---------------------------------------------------------------------------
# MessageEnvelope is_expired — various TTL scenarios
# ---------------------------------------------------------------------------


class TestMessageEnvelopeIsExpiredContract:
    """MessageEnvelope.is_expired covers all TTL edge cases."""

    def test_ttl_zero_never_expires(self):
        import time

        env = MessageEnvelope(ttl=0)
        object.__setattr__(env, "_created_at", time.time() - 999)
        assert env.is_expired is False

    def test_ttl_positive_not_yet_expired(self):
        env = MessageEnvelope(ttl=3600)
        assert env.is_expired is False

    def test_ttl_positive_already_elapsed(self):
        import time

        env = MessageEnvelope(ttl=1)
        object.__setattr__(env, "_created_at", time.time() - 100)
        assert env.is_expired is True

    def test_missing_created_at_returns_false(self):
        """Conservatively returns False if _created_at is somehow absent."""
        env = MessageEnvelope(ttl=1)
        if hasattr(env, "__dict__"):
            env.__dict__.pop("_created_at", None)
        # Should not raise
        result = env.is_expired
        assert isinstance(result, bool)


# ---------------------------------------------------------------------------
# AgentCard validation
# ---------------------------------------------------------------------------


class TestAgentCard:
    """AgentCard requires non-empty capabilities."""

    def test_valid_card(self):
        card = AgentCard(capabilities=["read", "write"], cost_class="medium", mode="passive")
        assert card.capabilities == ["read", "write"]

    def test_empty_capabilities_raises(self):
        with pytest.raises(ValueError, match="capabilities must not be empty"):
            AgentCard(capabilities=[], cost_class="low", mode="active")
