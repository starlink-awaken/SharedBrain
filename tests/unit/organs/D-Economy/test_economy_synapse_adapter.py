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
# Test Economy Synapse Adapter ≡ Test
# 内涵 ≝ {Test, Economy, Synapse, Adapter}
# 外延 ≝ {e | e ∈ D-Economy ∧ implements(e, TestEconomySynapseAdapter)}
# 功能 ⊢ {Test_Economy, Economy_Synapse, Synapse_Init}
# =============================================================================

"""Unit tests for EconomySynapseAdapter — ISynapseWorker contract compliance
and EnergyLedger routing (Part 2, 8+ tests).
"""
import os
import sys
from unittest.mock import MagicMock

import pytest

# ── path bootstrap ────────────────────────────────────────────────────────────
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../../.."))
sys.path.insert(0, "organs/D-Economy/organs")

from nucleus.interfaces.synapse import (  # noqa: E402
    AgentCard,
    ISynapseWorker,
    MessageEnvelope,
    Receipt,
)
from organs.D_Economy.organs.economy_synapse_adapter import (  # noqa: E402
    _CAPABILITIES,
    EconomySynapseAdapter,
)

# ── fixtures ──────────────────────────────────────────────────────────────────

def _make_mock_ledger(balance: float = 5000.0):
    ledger = MagicMock()
    ledger.get_balance.return_value = balance
    ledger.deduct_eu.return_value = {"status": "ok", "balance_after": balance - 1.0}
    return ledger


def _make_adapter(balance: float = 5000.0) -> EconomySynapseAdapter:
    return EconomySynapseAdapter(ledger=_make_mock_ledger(balance))


def _envelope(action: str, eu_budget: float = 10.0, **extra) -> MessageEnvelope:
    return MessageEnvelope(
        source="test",
        target="d-economy-adapter",
        eu_budget=eu_budget,
        payload={"action": action, **extra},
    )


# ── T: ISynapseWorker contract ────────────────────────────────────────────────

class TestEconomySynapseAdapter_Contract:
    def test_is_isynapse_worker_subclass(self):
        assert issubclass(EconomySynapseAdapter, ISynapseWorker)

    def test_describe_returns_agent_card(self):
        adapter = _make_adapter()
        card = adapter.describe()
        assert isinstance(card, AgentCard)

    def test_describe_capabilities_match_spec(self):
        adapter = _make_adapter()
        card = adapter.describe()
        assert set(card.capabilities) == set(_CAPABILITIES)
        assert "economy.ledger.consume" in card.capabilities
        assert "economy.ledger.report" in card.capabilities
        assert "economy.budget.check" in card.capabilities

    def test_describe_cost_class_is_low(self):
        adapter = _make_adapter()
        assert adapter.describe().cost_class == "low"

    def test_accept_valid_consume_returns_receipt(self):
        adapter = _make_adapter()
        env = _envelope("economy.ledger.consume")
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
        env = _envelope("economy.ledger.consume", eu_budget=999_999.0)
        with pytest.raises(ValueError, match="EU budget"):
            adapter.accept(env)

    def test_heartbeat_returns_dict_with_required_keys(self):
        adapter = _make_adapter()
        hb = adapter.heartbeat()
        assert hb["status"] == "healthy"
        assert hb["domain"] == "D-Economy"
        assert "ledger_balance" in hb
        assert "call_count" in hb


# ── T: Action routing ─────────────────────────────────────────────────────────

class TestEconomySynapseAdapter_Routing:
    def test_process_consume_calls_deduct_eu(self):
        mock_ledger = _make_mock_ledger()
        adapter = EconomySynapseAdapter(ledger=mock_ledger)
        env = _envelope("economy.ledger.consume", agent_id="tester", amount=5.0)
        result = adapter.process(env)
        assert result["status"] == "ok"
        mock_ledger.deduct_eu.assert_called_once()

    def test_process_report_calls_get_balance(self):
        mock_ledger = _make_mock_ledger(balance=9999.0)
        adapter = EconomySynapseAdapter(ledger=mock_ledger)
        env = _envelope("economy.ledger.report")
        result = adapter.process(env)
        assert result["status"] == "ok"
        assert result["balance"] == 9999.0

    def test_process_budget_check_sufficient(self):
        mock_ledger = _make_mock_ledger(balance=1000.0)
        adapter = EconomySynapseAdapter(ledger=mock_ledger)
        env = _envelope("economy.budget.check", required=500.0)
        result = adapter.process(env)
        assert result["sufficient"] is True

    def test_process_budget_check_insufficient(self):
        mock_ledger = _make_mock_ledger(balance=100.0)
        adapter = EconomySynapseAdapter(ledger=mock_ledger)
        env = _envelope("economy.budget.check", required=9000.0)
        result = adapter.process(env)
        assert result["sufficient"] is False

    def test_process_increments_call_count(self):
        adapter = _make_adapter()
        adapter.process(_envelope("economy.ledger.report"))
        adapter.process(_envelope("economy.ledger.report"))
        assert adapter._call_count == 2

    def test_heartbeat_degraded_when_ledger_raises(self):
        broken_ledger = MagicMock()
        broken_ledger.get_balance.side_effect = RuntimeError("DB unavailable")
        adapter = EconomySynapseAdapter(ledger=broken_ledger)
        hb = adapter.heartbeat()
        assert hb["status"] == "degraded"

    def test_process_returns_receipt_id(self):
        adapter = _make_adapter()
        env = _envelope("economy.ledger.report")
        result = adapter.process(env)
        assert result.get("_receipt_id") == env.id
