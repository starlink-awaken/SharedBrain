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
# Test Agent Daemon Core ≡ Test
# 内涵 ≝ {Test, Agent, Daemon, Core}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestAgentDaemonCore)}
# 功能 ⊢ {Test_Agent, Agent_Daemon, Daemon_Init}
# =============================================================================

"""Tests for AgentDaemonBase — ISynapseWorker contract, describe/accept/heartbeat,
registration, task dispatch, and EU-budget enforcement (M1-T3).
"""
import os
import sys

import pytest

# ── path bootstrap ────────────────────────────────────────────────────────────
_BOS_ROOT = os.path.join(os.path.dirname(__file__), "../../../../../..")
sys.path.insert(0, _BOS_ROOT)

from nucleus.interfaces.synapse import (  # noqa: E402
    AgentCard,
    ISynapseWorker,
    MessageEnvelope,
    Receipt,
)

# ── helpers: minimal concrete ISynapseWorker ──────────────────────────────────

class _MinimalWorker(ISynapseWorker):
    """Bare-minimum concrete worker for interface contract tests."""

    CAPS = ["test.ping", "test.echo"]

    def describe(self) -> AgentCard:
        return AgentCard(
            capabilities=self.CAPS,
            cost_class="low",
            mode="active",
            max_eu_budget=50.0,
        )

    def accept(self, envelope: MessageEnvelope) -> Receipt:
        if envelope.eu_budget > 50.0:
            raise ValueError(f"EU budget exceeded: {envelope.eu_budget}")
        return Receipt(envelope_id=envelope.id, status="ACCEPTED", estimated_eu=1.0)

    def heartbeat(self) -> dict:
        return {"status": "healthy", "remaining_eu": 50.0}


class _RejectionWorker(ISynapseWorker):
    """Worker that always rejects tasks."""

    def describe(self) -> AgentCard:
        return AgentCard(capabilities=[], cost_class="low", mode="passive", max_eu_budget=0.0)

    def accept(self, envelope: MessageEnvelope) -> Receipt:
        raise ValueError("Worker is not accepting tasks")

    def heartbeat(self) -> dict:
        return {"status": "offline"}


# ── T3p: ISynapseWorker contract ─────────────────────────────────────────────

class TestISynapseWorker_Contract:
    def test_abstract_class_cannot_be_instantiated(self):
        with pytest.raises(TypeError):
            ISynapseWorker()  # type: ignore[abstract]

    def test_concrete_worker_instantiates(self):
        worker = _MinimalWorker()
        assert worker is not None

    def test_describe_returns_agent_card(self):
        worker = _MinimalWorker()
        card = worker.describe()
        assert isinstance(card, AgentCard)

    def test_describe_capabilities_not_empty(self):
        worker = _MinimalWorker()
        card = worker.describe()
        assert len(card.capabilities) > 0

    def test_describe_cost_class_is_string(self):
        worker = _MinimalWorker()
        card = worker.describe()
        assert isinstance(card.cost_class, str)

    def test_describe_mode_is_string(self):
        worker = _MinimalWorker()
        card = worker.describe()
        assert isinstance(card.mode, str)

    def test_accept_returns_receipt_for_valid_envelope(self):
        worker = _MinimalWorker()
        env = MessageEnvelope(source="tester", target="worker", eu_budget=10.0)
        receipt = worker.accept(env)
        assert isinstance(receipt, Receipt)
        assert receipt.status == "ACCEPTED"

    def test_accept_receipt_envelope_id_matches(self):
        worker = _MinimalWorker()
        env = MessageEnvelope(source="tester", target="worker", eu_budget=5.0)
        receipt = worker.accept(env)
        assert receipt.envelope_id == env.id

    def test_accept_raises_on_excessive_eu_budget(self):
        worker = _MinimalWorker()
        env = MessageEnvelope(source="tester", target="worker", eu_budget=999.0)
        with pytest.raises(ValueError):
            worker.accept(env)

    def test_heartbeat_returns_dict(self):
        worker = _MinimalWorker()
        result = worker.heartbeat()
        assert isinstance(result, dict)

    def test_heartbeat_has_status_key(self):
        worker = _MinimalWorker()
        result = worker.heartbeat()
        assert "status" in result

    def test_rejection_worker_accept_raises(self):
        worker = _RejectionWorker()
        env = MessageEnvelope(source="caller", target="reject-worker", eu_budget=0.0)
        with pytest.raises(ValueError):
            worker.accept(env)


# ── T3q: AgentCard / Receipt / MessageEnvelope dataclasses ───────────────────

class TestSynapseDataclasses:
    def test_message_envelope_auto_generates_id(self):
        e1 = MessageEnvelope()
        e2 = MessageEnvelope()
        assert e1.id != e2.id

    def test_message_envelope_defaults(self):
        env = MessageEnvelope()
        assert env.type == "COMMAND"
        assert env.eu_budget == 0.0
        assert env.payload == {}

    def test_receipt_defaults(self):
        r = Receipt(envelope_id="abc")
        assert r.status == "ACCEPTED"
        assert r.estimated_eu == 0.0
        assert r.reason == ""

    def test_agent_card_max_eu_budget_default(self):
        card = AgentCard(capabilities=["x"], cost_class="low", mode="active")
        assert card.max_eu_budget == 100.0
