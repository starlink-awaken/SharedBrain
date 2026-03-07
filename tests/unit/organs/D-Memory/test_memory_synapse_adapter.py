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
# Test Memory Synapse Adapter ≡ Test
# 内涵 ≝ {Test, Memory, Synapse, Adapter}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, TestMemorySynapseAdapter)}
# 功能 ⊢ {Test_Memory, Memory_Synapse, Synapse_Init}
# =============================================================================

"""Unit tests for MemorySynapseAdapter — ISynapseWorker contract compliance
and HoloMemory routing (Part 2, 8+ tests).
"""
import os
import sys
from unittest.mock import MagicMock

import pytest

# ── path bootstrap ────────────────────────────────────────────────────────────
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../../.."))
sys.path.insert(0, "organs/D-Memory/organs")

from nucleus.interfaces.synapse import (  # noqa: E402
    AgentCard,
    ISynapseWorker,
    MessageEnvelope,
    Receipt,
)
from organs.D_Memory.organs.memory_synapse_adapter import (  # noqa: E402
    _CAPABILITIES,
    MemorySynapseAdapter,
)

# ── fixtures ──────────────────────────────────────────────────────────────────

def _make_mock_memory():
    mem = MagicMock()
    mem.write.return_value = None
    mem.read.return_value = "some-value"
    mem.keyword_search.return_value = [{"key": "k1", "value": "v1"}]
    mem.semantic_search.return_value = [{"key": "k2", "value": "v2"}]
    return mem


def _make_adapter() -> MemorySynapseAdapter:
    return MemorySynapseAdapter(memory=_make_mock_memory())


def _envelope(action: str, eu_budget: float = 5.0, **extra) -> MessageEnvelope:
    return MessageEnvelope(
        source="test",
        target="d-memory-adapter",
        eu_budget=eu_budget,
        payload={"action": action, **extra},
    )


# ── T: ISynapseWorker contract ────────────────────────────────────────────────

class TestMemorySynapseAdapter_Contract:
    def test_is_isynapse_worker_subclass(self):
        assert issubclass(MemorySynapseAdapter, ISynapseWorker)

    def test_describe_returns_agent_card(self):
        adapter = _make_adapter()
        card = adapter.describe()
        assert isinstance(card, AgentCard)

    def test_describe_capabilities_match_spec(self):
        adapter = _make_adapter()
        card = adapter.describe()
        assert set(card.capabilities) == set(_CAPABILITIES)
        assert "memory.write" in card.capabilities
        assert "memory.read" in card.capabilities
        assert "memory.keyword_search" in card.capabilities
        assert "memory.semantic_search" in card.capabilities

    def test_describe_cost_class_is_medium(self):
        adapter = _make_adapter()
        assert adapter.describe().cost_class == "medium"

    def test_accept_valid_write_returns_receipt(self):
        adapter = _make_adapter()
        env = _envelope("memory.write")
        receipt = adapter.accept(env)
        assert isinstance(receipt, Receipt)
        assert receipt.status == "ACCEPTED"
        assert receipt.envelope_id == env.id

    def test_accept_rejects_unknown_action(self):
        adapter = _make_adapter()
        env = _envelope("unknown.action")
        with pytest.raises(ValueError, match="unknown action"):
            adapter.accept(env)

    def test_accept_rejects_excessive_eu_budget(self):
        adapter = _make_adapter()
        env = _envelope("memory.write", eu_budget=999_999.0)
        with pytest.raises(ValueError, match="EU budget"):
            adapter.accept(env)

    def test_heartbeat_returns_dict_with_required_keys(self):
        adapter = _make_adapter()
        hb = adapter.heartbeat()
        assert hb["status"] == "healthy"
        assert hb["domain"] == "D-Memory"
        assert "call_count" in hb


# ── T: Action routing ─────────────────────────────────────────────────────────

class TestMemorySynapseAdapter_Routing:
    def test_process_write_calls_memory_write(self):
        mock_mem = _make_mock_memory()
        adapter = MemorySynapseAdapter(memory=mock_mem)
        env = _envelope("memory.write", key="k1", value="hello")
        result = adapter.process(env)
        assert result["status"] == "ok"
        mock_mem.write.assert_called_once()

    def test_process_read_returns_value(self):
        mock_mem = _make_mock_memory()
        adapter = MemorySynapseAdapter(memory=mock_mem)
        env = _envelope("memory.read", key="k1")
        result = adapter.process(env)
        assert result["status"] == "ok"
        assert result["value"] == "some-value"
        assert result["found"] is True

    def test_process_read_missing_key_returns_not_found(self):
        mock_mem = _make_mock_memory()
        mock_mem.read.return_value = None
        adapter = MemorySynapseAdapter(memory=mock_mem)
        env = _envelope("memory.read", key="missing")
        result = adapter.process(env)
        assert result["found"] is False

    def test_process_keyword_search_returns_results(self):
        mock_mem = _make_mock_memory()
        adapter = MemorySynapseAdapter(memory=mock_mem)
        env = _envelope("memory.keyword_search", query="test query")
        result = adapter.process(env)
        assert result["status"] == "ok"
        assert result["count"] == 1
        mock_mem.keyword_search.assert_called_once_with(query="test query", limit=5)

    def test_process_semantic_search_returns_results(self):
        mock_mem = _make_mock_memory()
        adapter = MemorySynapseAdapter(memory=mock_mem)
        env = _envelope("memory.semantic_search", query="semantic query", limit=3)
        result = adapter.process(env)
        assert result["status"] == "ok"
        mock_mem.semantic_search.assert_called_once_with(query="semantic query", limit=3)

    def test_process_increments_call_count(self):
        adapter = _make_adapter()
        adapter.process(_envelope("memory.read", key="x"))
        adapter.process(_envelope("memory.read", key="y"))
        assert adapter._call_count == 2

    def test_heartbeat_degraded_when_memory_raises(self):
        broken_mem = MagicMock()
        broken_mem.read.side_effect = RuntimeError("DB unavailable")
        adapter = MemorySynapseAdapter(memory=broken_mem)
        hb = adapter.heartbeat()
        assert hb["status"] == "degraded"

    def test_process_returns_receipt_id(self):
        adapter = _make_adapter()
        env = _envelope("memory.read", key="probe")
        result = adapter.process(env)
        assert result.get("_receipt_id") == env.id

    def test_adapter_id_is_d_memory(self):
        assert MemorySynapseAdapter.ADAPTER_ID == "d-memory-adapter"
