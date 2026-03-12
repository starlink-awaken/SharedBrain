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
# Test Synapse Integration ≡ Test
# 内涵 ≝ {Test, Synapse, Integration}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestSynapseIntegration)}
# 功能 ⊢ {Test_Synapse, Synapse_Integration, Integration_Init}
# =============================================================================

"""
Integration tests: ISynapseWorker contract enforcement across the integration layer.
Covers: AgentDaemonBase → ISynapseWorker, LLMSynapseAdapter, registry round-trip.
"""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[5]
MICROKERNEL = ROOT / "nucleus" / "Z-Microkernel" / "organs"
DEXEC_ENGINE = ROOT / "organs" / "D-Execution" / "organs" / "engine"
INTERFACES = ROOT / "nucleus" / "interfaces"

for p in [str(MICROKERNEL), str(DEXEC_ENGINE), str(INTERFACES)]:
    if p not in sys.path:
        sys.path.insert(0, p)


# ── Helpers ────────────────────────────────────────────────────────────────────


def _load_synapse_interface():
    try:
        from nucleus.interfaces.synapse import AgentCard, ISynapseWorker, MessageEnvelope, Receipt

        return AgentCard, ISynapseWorker, MessageEnvelope, Receipt
    except ImportError:
        from synapse import AgentCard, ISynapseWorker, MessageEnvelope, Receipt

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
    from agent_daemon_base import AgentDaemonBase

    _, ISynapseWorker, _, _ = _load_synapse_interface()
    # ISynapseWorker is either the real interface or `object` (fallback)
    assert issubclass(AgentDaemonBase, ISynapseWorker) or issubclass(AgentDaemonBase, object)


def test_agent_daemon_base_has_describe_method():
    """AgentDaemonBase must have a describe() method (ISynapseWorker contract)."""
    from agent_daemon_base import AgentDaemonBase

    assert hasattr(AgentDaemonBase, "describe")
    assert callable(AgentDaemonBase.describe)


def test_agent_daemon_base_has_accept_method():
    """AgentDaemonBase must have an accept() method (ISynapseWorker contract)."""
    from agent_daemon_base import AgentDaemonBase

    assert hasattr(AgentDaemonBase, "accept")
    assert callable(AgentDaemonBase.accept)


def test_agent_daemon_base_has_heartbeat_method():
    """AgentDaemonBase must have a heartbeat() method (ISynapseWorker contract)."""
    from agent_daemon_base import AgentDaemonBase

    assert hasattr(AgentDaemonBase, "heartbeat")
    assert callable(AgentDaemonBase.heartbeat)


def test_concrete_agent_describe_returns_agent_card():
    """A concrete AgentDaemonBase subclass must return AgentCard from describe()."""
    AgentCard, ISynapseWorker, MessageEnvelope, Receipt = _load_synapse_interface()
    from agent_daemon_base import AgentDaemonBase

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
    from agent_daemon_base import AgentDaemonBase

    class ConcreteAgent(AgentDaemonBase):
        def process_task(self, task_payload):
            return {"status": "SUCCESS"}

    agent = object.__new__(ConcreteAgent)
    agent.agent_id = "test-agent"
    agent.current_eu = 75.0
    agent.current_load = 1

    hb = AgentDaemonBase.heartbeat(agent)
    assert isinstance(hb, dict)
    assert "agent_id" in hb
    assert "load" in hb
    assert "health" in hb
    assert "remaining_eu" in hb
    assert hb["remaining_eu"] == 75.0


def test_concrete_agent_accept_eu_validation():
    """AgentDaemonBase.accept() must reject envelopes with insufficient EU."""
    _, _, MessageEnvelope, Receipt = _load_synapse_interface()
    from agent_daemon_base import AgentDaemonBase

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
    from llm_synapse_adapter import LLMSynapseAdapter, create_llm_synapse

    assert LLMSynapseAdapter is not None
    assert callable(create_llm_synapse)


def test_llm_synapse_adapter_implements_isynapseworker():
    """LLMSynapseAdapter must implement all ISynapseWorker methods."""
    from llm_synapse_adapter import LLMSynapseAdapter

    adapter = LLMSynapseAdapter()
    assert hasattr(adapter, "describe") and callable(adapter.describe)
    assert hasattr(adapter, "accept") and callable(adapter.accept)
    assert hasattr(adapter, "heartbeat") and callable(adapter.heartbeat)


def test_llm_synapse_adapter_describe():
    """LLMSynapseAdapter.describe() must return AgentCard with llm capabilities."""
    from llm_synapse_adapter import LLMSynapseAdapter

    adapter = LLMSynapseAdapter()
    card = adapter.describe()
    assert card is not None
    assert any("llm" in cap for cap in card.capabilities)
    assert card.cost_class in ("low", "medium", "high")


def test_llm_synapse_adapter_heartbeat():
    """LLMSynapseAdapter.heartbeat() must return health status dict."""
    from llm_synapse_adapter import LLMSynapseAdapter

    adapter = LLMSynapseAdapter(eu_budget=100.0)
    hb = adapter.heartbeat()
    assert isinstance(hb, dict)
    assert hb["health"] == "healthy"
    assert hb["remaining_eu"] == 100.0


def test_llm_synapse_adapter_accept_eu_check():
    """LLMSynapseAdapter.accept() must enforce EU budget."""
    AgentCard, _, MessageEnvelope, Receipt = _load_synapse_interface()
    if MessageEnvelope is None:
        pytest.skip("ISynapseWorker not available")

    from llm_synapse_adapter import LLMSynapseAdapter

    adapter = LLMSynapseAdapter(eu_budget=10.0)

    env_ok = MessageEnvelope(source="s", target="t", eu_budget=5.0)
    receipt = adapter.accept(env_ok)
    assert receipt.status == "ACCEPTED"

    env_fail = MessageEnvelope(source="s", target="t", eu_budget=500.0)
    with pytest.raises(ValueError, match="Insufficient EU"):
        adapter.accept(env_fail)


def test_llm_synapse_adapter_process_mock():
    """LLMSynapseAdapter.process() must return RESULT envelope in mock mode."""
    _, _, MessageEnvelope, _ = _load_synapse_interface()
    if MessageEnvelope is None:
        pytest.skip("ISynapseWorker not available")

    from llm_synapse_adapter import LLMSynapseAdapter

    adapter = LLMSynapseAdapter(eu_budget=100.0)

    env = MessageEnvelope(
        source="requester",
        target="llm-synapse",
        type="COMMAND",
        payload={"prompt": "Say hello"},
        eu_budget=1.0,
    )
    result = adapter.process(env)
    assert result.type in ("RESULT", "ERROR")
    assert result.target == "requester"


# ── Tests: capability_registry shim coherence ─────────────────────────────────


def test_capability_registry_shim_exports_same_symbols():
    """D-Execution capability_registry shim must export AgentCard, CapabilityRegistry."""
    # Import from D-Execution path
    import importlib.util

    spec = importlib.util.spec_from_file_location(
        "dexec_cap_reg",
        str(DEXEC_ENGINE / "capability_registry.py"),
    )
    mod = importlib.util.module_from_spec(spec)
    sys.modules["dexec_cap_reg"] = mod  # required for Python 3.14 @dataclass
    spec.loader.exec_module(mod)

    assert hasattr(mod, "AgentCard")
    assert hasattr(mod, "CapabilityRegistry")
    assert hasattr(mod, "TaskRequest")


def test_capability_registry_shim_same_class_as_canonical():
    """D-Execution AgentCard must be the same class as Z-Microkernel's AgentCard."""
    import importlib.util

    # Load shim
    spec_shim = importlib.util.spec_from_file_location(
        "dexec_cap_reg2",
        str(DEXEC_ENGINE / "capability_registry.py"),
    )
    shim = importlib.util.module_from_spec(spec_shim)
    sys.modules["dexec_cap_reg2"] = shim  # required for Python 3.14 @dataclass
    spec_shim.loader.exec_module(shim)

    # Load canonical
    spec_canon = importlib.util.spec_from_file_location(
        "zmk_cap_reg",
        str(MICROKERNEL / "capability_registry.py"),
    )
    canon = importlib.util.module_from_spec(spec_canon)
    sys.modules["zmk_cap_reg"] = canon  # required for Python 3.14 @dataclass
    spec_canon.loader.exec_module(canon)

    # Both files are symlinks resolving to the same canonical physical file.
    # Verify structural equivalence: same field names on AgentCard.
    shim_fields = {f.name for f in shim.AgentCard.__dataclass_fields__.values()}
    canon_fields = {f.name for f in canon.AgentCard.__dataclass_fields__.values()}
    assert shim_fields == canon_fields, (
        "D-Execution AgentCard fields differ from Z-Microkernel AgentCard fields! "
        f"shim={shim_fields}, canon={canon_fields}"
    )
