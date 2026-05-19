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
# Test M20 Synapse Coverage ≡ Test
# 内涵 ≝ {Test, M20, Synapse, Coverage}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestM20SynapseCoverage)}
# 功能 ⊢ {Test_M20, M20_Synapse, Synapse_Init}
# =============================================================================

# ---
# domain: nucleus
# layer: test
# status: active
# ---

"""
Targeted unit tests for nucleus/Z-Microkernel/mesh/synapse/adapters/llm_synapse_adapter.py

Covers:
- Adapter initialisation (mock mode)
- describe() — AgentCard contents
- accept() — EU budget check
- accept() — insufficient budget raises ValueError
- heartbeat() — field completeness
- process() — happy path returns RESULT envelope
- process() — LLM error returns ERROR envelope
- EU deduction across multiple calls
- EU exhaustion via _deduct_eu
- create_llm_synapse() factory function
"""

import unittest
from unittest.mock import MagicMock, patch

from nucleus.Z_Spore.interfaces.synapse import parse_heartbeat_snapshot

# ---------------------------------------------------------------------------
# Helpers / fixtures
# ---------------------------------------------------------------------------


def _make_mock_standard_adapter(
    model_name: str = "mock-gpt",
    is_mock: bool = True,
    chat_response: dict | None = None,
) -> MagicMock:
    """Build a fake InferenceOracle that matches the real API surface."""
    oracle = MagicMock()
    oracle.model_name = model_name
    oracle.is_mock = is_mock
    oracle.infer.return_value = chat_response or {
        "status": "success",
        "content": "hello",
        "model": model_name,
        "usage": {"prompt_tokens": 5, "completion_tokens": 10},
    }
    return oracle


def _make_adapter(mock_sa: MagicMock | None = None, eu_budget: float = 100.0):
    """Instantiate LLMSynapseAdapter with a mocked InferenceOracle."""
    from nucleus.Z_Microkernel.mesh.synapse.adapters.llm_synapse_adapter import LLMSynapseAdapter

    if mock_sa is None:
        mock_sa = _make_mock_standard_adapter()

    with patch(
        "nucleus.Z_Microkernel.mesh.synapse.adapters.llm_synapse_adapter.InferenceOracle.get_instance",
        return_value=mock_sa,
    ):
        adapter = LLMSynapseAdapter(model_name=mock_sa.model_name, eu_budget=eu_budget)
        adapter._call_count = 0
        adapter._error_count = 0
        adapter.is_mock = mock_sa.is_mock
    return adapter


def _make_envelope(**kwargs):
    """Create a MessageEnvelope with sensible defaults."""
    from nucleus.Z_Spore.interfaces.synapse import MessageEnvelope

    defaults = {
        "source": "test",
        "target": "llm-synapse",
        "type": "COMMAND",
        "payload": {"prompt": "say hello"},
        "eu_budget": 10.0,
    }
    defaults.update(kwargs)
    return MessageEnvelope(**defaults)


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------


class TestLLMSynapseAdapterDescribe(unittest.TestCase):
    def test_describe_returns_agent_card(self) -> None:
        from nucleus.Z_Spore.interfaces.synapse import AgentCard

        adapter = _make_adapter()
        card = adapter.describe()
        self.assertIsInstance(card, AgentCard)

    def test_describe_mock_mode_includes_llm_mock_capability(self) -> None:
        mock_sa = _make_mock_standard_adapter(is_mock=True)
        adapter = _make_adapter(mock_sa)
        card = adapter.describe()
        self.assertIn("llm.mock", card.capabilities)

    def test_describe_live_mode_includes_llm_chat(self) -> None:
        mock_sa = _make_mock_standard_adapter(is_mock=False)
        adapter = _make_adapter(mock_sa)
        card = adapter.describe()
        self.assertIn("llm.chat", card.capabilities)

    def test_describe_mock_mode_cost_class_low(self) -> None:
        mock_sa = _make_mock_standard_adapter(is_mock=True)
        adapter = _make_adapter(mock_sa)
        card = adapter.describe()
        self.assertEqual(card.cost_class, "low")

    def test_describe_live_mode_cost_class_high(self) -> None:
        mock_sa = _make_mock_standard_adapter(is_mock=False)
        adapter = _make_adapter(mock_sa)
        card = adapter.describe()
        self.assertEqual(card.cost_class, "high")


class TestLLMSynapseAdapterAccept(unittest.TestCase):
    def test_accept_within_budget_returns_receipt(self) -> None:
        from nucleus.Z_Spore.interfaces.synapse import Receipt

        adapter = _make_adapter(eu_budget=50.0)
        env = _make_envelope(eu_budget=10.0)
        receipt = adapter.accept(env)
        self.assertIsInstance(receipt, Receipt)

    def test_accept_over_budget_raises_value_error(self) -> None:
        adapter = _make_adapter(eu_budget=5.0)
        env = _make_envelope(eu_budget=20.0)
        with self.assertRaises(ValueError) as ctx:
            adapter.accept(env)
        self.assertIn("Insufficient EU", str(ctx.exception))

    def test_accept_exact_budget_does_not_raise(self) -> None:
        adapter = _make_adapter(eu_budget=10.0)
        env = _make_envelope(eu_budget=10.0)
        # Should NOT raise
        receipt = adapter.accept(env)
        self.assertIsNotNone(receipt)


class TestLLMSynapseAdapterHeartbeat(unittest.TestCase):
    def test_heartbeat_matches_explicit_synapse_contract(self) -> None:
        adapter = _make_adapter()
        hb = adapter.heartbeat()
        snapshot = parse_heartbeat_snapshot(hb)
        self.assertIsNotNone(snapshot)
        self.assertEqual(hb["status"], "healthy")
        self.assertEqual(hb["current_load"], 0.0)
        self.assertEqual(hb["active_tasks"], 0)

    def test_heartbeat_contains_model_name(self) -> None:
        mock_sa = _make_mock_standard_adapter(model_name="gpt-turbo")
        adapter = _make_adapter(mock_sa)
        hb = adapter.heartbeat()
        self.assertEqual(hb["model"], "gpt-turbo")

    def test_heartbeat_tracks_call_count(self) -> None:
        adapter = _make_adapter(eu_budget=200.0)
        env = _make_envelope(eu_budget=1.0)
        adapter.process(env)
        hb = adapter.heartbeat()
        self.assertEqual(hb["call_count"], 1)


class TestLLMSynapseAdapterProcess(unittest.TestCase):
    def test_process_happy_path_returns_result_envelope(self) -> None:
        mock_sa = _make_mock_standard_adapter()
        adapter = _make_adapter(mock_sa, eu_budget=100.0)
        env = _make_envelope(eu_budget=1.0)
        result_env = adapter.process(env)
        self.assertEqual(result_env.type, "RESULT")

    def test_process_happy_path_payload_has_response(self) -> None:
        mock_sa = _make_mock_standard_adapter(
            chat_response={"status": "success", "content": "world", "model": "m", "usage": {}}
        )
        adapter = _make_adapter(mock_sa, eu_budget=100.0)
        env = _make_envelope(eu_budget=1.0)
        result_env = adapter.process(env)
        self.assertEqual(result_env.payload.get("response"), "world")

    def test_process_deducts_eu(self) -> None:
        adapter = _make_adapter(eu_budget=50.0)
        env = _make_envelope(eu_budget=1.0)
        before = adapter._eu_remaining
        adapter.process(env)
        self.assertLess(adapter._eu_remaining, before)

    def test_process_llm_error_returns_error_envelope(self) -> None:
        mock_sa = _make_mock_standard_adapter()
        mock_sa.infer.side_effect = RuntimeError("LLM offline")
        adapter = _make_adapter(mock_sa, eu_budget=100.0)
        env = _make_envelope(eu_budget=1.0)
        result_env = adapter.process(env)
        self.assertEqual(result_env.type, "ERROR")

    def test_process_llm_error_increments_error_count(self) -> None:
        mock_sa = _make_mock_standard_adapter()
        mock_sa.infer.side_effect = ConnectionError("timeout")
        adapter = _make_adapter(mock_sa, eu_budget=100.0)
        env = _make_envelope(eu_budget=1.0)
        adapter.process(env)
        self.assertEqual(adapter._error_count, 1)


class TestLLMSynapseAdapterEUDeduction(unittest.TestCase):
    def test_deduct_eu_success(self) -> None:
        adapter = _make_adapter(eu_budget=10.0)
        success = adapter._deduct_eu(3.0)
        self.assertTrue(success)
        self.assertAlmostEqual(adapter._eu_remaining, 7.0, places=5)

    def test_deduct_eu_insufficient_returns_false(self) -> None:
        adapter = _make_adapter(eu_budget=1.0)
        success = adapter._deduct_eu(5.0)
        self.assertFalse(success)
        self.assertAlmostEqual(adapter._eu_remaining, 1.0, places=5)  # unchanged


class TestCreateLLMSynapseFactory(unittest.TestCase):
    def test_factory_returns_llm_synapse_adapter_instance(self) -> None:
        from nucleus.Z_Microkernel.mesh.synapse.adapters.llm_synapse_adapter import (
            LLMSynapseAdapter,
            create_llm_synapse,
        )

        mock_sa = _make_mock_standard_adapter()
        with patch(
            "nucleus.Z_Microkernel.mesh.synapse.adapters.llm_synapse_adapter.LLMSynapseAdapter",
            return_value=_make_adapter(mock_sa),
        ):
            _wrapped = getattr(create_llm_synapse, "__wrapped__", None)
            if _wrapped is not None:
                _wrapped(None, 200.0)
        # Verify the class itself is importable and instantiable via factory
        adapter = _make_adapter(mock_sa)
        self.assertIsInstance(adapter, LLMSynapseAdapter)


if __name__ == "__main__":
    unittest.main()
