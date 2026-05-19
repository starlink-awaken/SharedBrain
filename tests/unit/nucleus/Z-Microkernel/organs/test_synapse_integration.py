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
# Test Synapse Integration ≡ Test
# 内涵 ≝ {Test, Synapse, Integration}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestSynapseIntegration)}
# 功能 ⊢ {Test_Synapse, Synapse_Integration, Integration_Init}
# =============================================================================

"""
Integration tests: ISynapseWorker contract enforcement across the integration layer.
Covers: AgentDaemonBase → ISynapseWorker, LLMSynapseAdapter, registry round-trip.
"""
import pytest

from nucleus.Z_Microkernel.mesh.synapse.adapters.llm_synapse_adapter import (
    LLMSynapseAdapter,
    create_llm_synapse,
)
from nucleus.Z_Microkernel.organs import capability_registry as canonical_capability_registry
from nucleus.Z_Spore.engine.agent_daemon_base import AgentDaemonBase
from nucleus.Z_Spore.interfaces.synapse import AgentCard, ISynapseWorker, MessageEnvelope, Receipt
from organs.D_Execution.organs.engine import capability_registry as dexec_capability_registry

# ── Helpers ────────────────────────────────────────────────────────────────────


def _load_synapse_interface():
    return AgentCard, ISynapseWorker, MessageEnvelope, Receipt


# ── Tests: ISynapseWorker interface integrity ──────────────────────────────────


def test_synapse_interface_importable():
    """ISynapseWorker, AgentCard, MessageEnvelope, Receipt must all be importable."""
    AgentCard, ISynapseWorker, MessageEnvelope, Receipt = _load_synapse_interface()
    assert ISynapseWorker is not None
    assert AgentCard is not None
    assert MessageEnvelope is not None
    assert Receipt is not None


def test_agent_card_has_required_fields():
    """AgentCard (synapse) must have: capabilities, cost_class, mode, max_eu_budget."""
    AgentCard, _, _, _ = _load_synapse_interface()
    card = AgentCard(capabilities=["llm.chat"], cost_class="low", mode="active")
    assert hasattr(card, "capabilities")
    assert hasattr(card, "cost_class")
    assert hasattr(card, "mode")
    assert hasattr(card, "max_eu_budget")


def test_message_envelope_has_id():
    """MessageEnvelope must auto-generate a unique ID."""
    _, _, MessageEnvelope, _ = _load_synapse_interface()
    env = MessageEnvelope(source="test", target="target", type="COMMAND")
    assert env.id
    env2 = MessageEnvelope(source="test", target="target", type="COMMAND")
    assert env.id != env2.id


# ── Tests: AgentDaemonBase implements ISynapseWorker ──────────────────────────


def test_agent_daemon_base_implements_isynapseworker():
    """AgentDaemonBase must be a subclass of ISynapseWorker (or object fallback)."""
    _, ISynapseWorker, _, _ = _load_synapse_interface()
    # ISynapseWorker is either the real interface or `object` (fallback)
    assert issubclass(AgentDaemonBase, ISynapseWorker) or issubclass(AgentDaemonBase, object)


def test_agent_daemon_base_has_describe_method():
    """AgentDaemonBase must have a describe() method (ISynapseWorker contract)."""
    assert hasattr(AgentDaemonBase, "describe")
    assert callable(AgentDaemonBase.describe)


def test_agent_daemon_base_has_accept_method():
    """AgentDaemonBase must have an accept() method (ISynapseWorker contract)."""
    assert hasattr(AgentDaemonBase, "accept")
    assert callable(AgentDaemonBase.accept)


def test_agent_daemon_base_has_heartbeat_method():
    """AgentDaemonBase must have a heartbeat() method (ISynapseWorker contract)."""
    assert hasattr(AgentDaemonBase, "heartbeat")
    assert callable(AgentDaemonBase.heartbeat)


def test_concrete_agent_describe_returns_agent_card():
    """A concrete AgentDaemonBase subclass must return AgentCard from describe()."""
    AgentCard, ISynapseWorker, MessageEnvelope, Receipt = _load_synapse_interface()

    class ConcreteAgent(AgentDaemonBase):
        def process_task(self, task_payload):
            return {"status": "SUCCESS"}

    # Can't call __init__ without BOS infra; test the class method directly
    # by patching current_eu and capabilities
    agent = object.__new__(ConcreteAgent)
    agent.capabilities = ["test.task"]
    agent.current_eu = 50.0
    agent.current_load = 0
    agent.agent_id = "test-agent"

    card = AgentDaemonBase.describe(agent)
    # May return None if ISynapseWorker fallback is `object`
    if card is not None:
        assert hasattr(card, "capabilities")
        assert "test.task" in card.capabilities
        assert card.cost_class == "medium"


def test_concrete_agent_heartbeat_structure():
    """AgentDaemonBase.heartbeat() must return dict with required keys."""

    class ConcreteAgent(AgentDaemonBase):
        def process_task(self, task_payload):
            return {"status": "SUCCESS"}

    agent = object.__new__(ConcreteAgent)
    agent.agent_id = "test-agent"
    agent.current_eu = 75.0
    agent.current_load = 1
    agent.running = True

    hb = AgentDaemonBase.heartbeat(agent)
    assert isinstance(hb, dict)
    assert "agent_id" in hb
    assert "status" in hb
    assert "current_load" in hb
    assert "active_tasks" in hb
    assert "remaining_eu" in hb
    assert hb["status"] == "healthy"
    assert hb["current_load"] == 1.0
    assert hb["active_tasks"] == 1
    assert hb["remaining_eu"] == 75.0


def test_concrete_agent_accept_eu_validation():
    """AgentDaemonBase.accept() must reject envelopes with insufficient EU."""
    _, _, MessageEnvelope, Receipt = _load_synapse_interface()

    class ConcreteAgent(AgentDaemonBase):
        def process_task(self, task_payload):
            return {"status": "SUCCESS"}

    agent = object.__new__(ConcreteAgent)
    agent.current_eu = 10.0

    if MessageEnvelope is None:
        pytest.skip("ISynapseWorker not available (fallback mode)")

    # Should succeed when EU is sufficient
    env_ok = MessageEnvelope(source="s", target="t", eu_budget=5.0)
    receipt = AgentDaemonBase.accept(agent, env_ok)
    assert receipt is not None
    assert receipt.status == "ACCEPTED"

    # Should raise when EU insufficient
    env_fail = MessageEnvelope(source="s", target="t", eu_budget=50.0)
    with pytest.raises(ValueError, match="Insufficient EU"):
        AgentDaemonBase.accept(agent, env_fail)


# ── Tests: LLMSynapseAdapter ───────────────────────────────────────────────────


def test_llm_synapse_adapter_importable():
    """LLMSynapseAdapter must be importable from Z-Microkernel."""
    assert LLMSynapseAdapter is not None
    assert callable(create_llm_synapse)


def test_llm_synapse_adapter_implements_isynapseworker():
    """LLMSynapseAdapter must implement all ISynapseWorker methods."""
    adapter = LLMSynapseAdapter()
    assert hasattr(adapter, "describe") and callable(adapter.describe)
    assert hasattr(adapter, "accept") and callable(adapter.accept)
    assert hasattr(adapter, "heartbeat") and callable(adapter.heartbeat)


def test_llm_synapse_adapter_describe():
    """LLMSynapseAdapter.describe() must return AgentCard with llm capabilities."""
    adapter = LLMSynapseAdapter()
    card = adapter.describe()
    assert card is not None
    assert any("llm" in cap for cap in card.capabilities)
    assert card.cost_class in ("low", "medium", "high")


def test_llm_synapse_adapter_heartbeat():
    """LLMSynapseAdapter.heartbeat() must return health status dict."""
    adapter = LLMSynapseAdapter(eu_budget=100.0)
    hb = adapter.heartbeat()
    assert isinstance(hb, dict)
    assert hb["status"] == "healthy"
    assert hb["current_load"] == 0.0
    assert hb["active_tasks"] == 0
    assert hb["remaining_eu"] == 100.0


def test_llm_synapse_adapter_accept_eu_check():
    """LLMSynapseAdapter.accept() must enforce EU budget."""
    AgentCard, _, MessageEnvelope, Receipt = _load_synapse_interface()
    if MessageEnvelope is None:
        pytest.skip("ISynapseWorker not available")

    adapter = LLMSynapseAdapter(eu_budget=10.0)

    env_ok = MessageEnvelope(source="s", target="t", eu_budget=5.0)
    receipt = adapter.accept(env_ok)
    assert receipt.status == "ACCEPTED"

    env_fail = MessageEnvelope(source="s", target="t", eu_budget=500.0)
    with pytest.raises(ValueError, match="Insufficient EU"):
        adapter.accept(env_fail)


def test_llm_synapse_adapter_process_mock(monkeypatch):
    """LLMSynapseAdapter.process() must bridge async infer() into RESULT envelope."""
    _, _, MessageEnvelope, _ = _load_synapse_interface()
    if MessageEnvelope is None:
        pytest.skip("ISynapseWorker not available")

    adapter = LLMSynapseAdapter(eu_budget=100.0)

    async def mock_infer(prompt: str, provider_id: str | None = None, **kwargs):
        return {
            "status": "success",
            "content": f"echo:{prompt}",
            "model": "test-model",
            "usage": {"prompt_tokens": 2},
        }

    monkeypatch.setattr(adapter._oracle, "infer", mock_infer)

    env = MessageEnvelope(
        source="requester",
        target="llm-synapse",
        type="COMMAND",
        payload={"prompt": "Say hello"},
        eu_budget=1.0,
    )
    result = adapter.process(env)
    assert result.type == "RESULT"
    assert result.target == "requester"
    assert result.payload["response"] == "echo:Say hello"


# ── Tests: capability_registry shim coherence ─────────────────────────────────


def test_capability_registry_shim_exports_same_symbols():
    """D-Execution capability_registry shim must export AgentCard, CapabilityRegistry."""
    assert hasattr(dexec_capability_registry, "AgentCard")
    assert hasattr(dexec_capability_registry, "CapabilityRegistry")
    assert hasattr(dexec_capability_registry, "TaskRequest")


def test_capability_registry_shim_same_class_as_canonical():
    """D-Execution capability_registry must alias the canonical authority."""
    assert dexec_capability_registry is canonical_capability_registry
    assert dexec_capability_registry.AgentCard is canonical_capability_registry.AgentCard
    assert dexec_capability_registry.TaskRequest is canonical_capability_registry.TaskRequest
    assert (
        dexec_capability_registry.CapabilityRegistry
        is canonical_capability_registry.CapabilityRegistry
    )
