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
# Test Capability Match ≡ Test
# 内涵 ≝ {Test, Capability, Match}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestCapabilityMatch)}
# 功能 ⊢ {Test_Capability, Capability_Match, Match_Init}
# =============================================================================

"""
Tests for CAPABILITY_MATCH routing strategy in SynapseRouter.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../../../../.."))

from unittest.mock import MagicMock

from nucleus.interfaces import AgentCard, MessageEnvelope
from nucleus.Z_Microkernel.organs.synapse_router import RoutingStrategy, SynapseRouter


def _make_registry():
    registry = MagicMock()
    registry.discover.return_value = []
    registry.get_routing_rules.return_value = []
    return registry


def _make_record(synapse_id: str, capabilities: list[str]):
    record = MagicMock()
    record.synapse_id = synapse_id
    record.agent_card = MagicMock(spec=AgentCard)
    record.agent_card.capabilities = capabilities
    record.failure_count = 0
    record.response_time_ms = 100
    record.eu_cost_per_call = 1.0
    record.status = "ACTIVE"
    return record


def test_capability_match_sorts_by_intersection_ratio():
    """Worker with highest overlap fraction should be ranked first."""
    registry = _make_registry()
    router = SynapseRouter(registry)

    required = ["nlp", "summarize", "translate"]

    record_full = _make_record("worker-full", ["nlp", "summarize", "translate", "extra"])
    record_partial = _make_record("worker-partial", ["nlp"])
    record_none = _make_record("worker-none", ["vision", "audio"])

    envelope = MessageEnvelope(
        source="test",
        target="any",
        payload={"required_capabilities": required},
    )

    router._set_pending_envelope(envelope)
    result = router._sort_by_strategy(
        [record_none, record_partial, record_full],
        RoutingStrategy.CAPABILITY_MATCH,
    )
    router._clear_pending_envelope()

    # worker-full has 3/3 = 1.0, worker-partial has 1/3 ≈ 0.33, worker-none filtered out
    assert len(result) >= 2
    assert result[0].synapse_id == "worker-full"
    assert result[1].synapse_id == "worker-partial"
    assert all(r.synapse_id != "worker-none" for r in result)


def test_capability_match_empty_required_returns_all():
    """When no required_capabilities specified, all candidates returned unchanged."""
    registry = _make_registry()
    router = SynapseRouter(registry)

    records = [_make_record(f"w{i}", ["cap-x"]) for i in range(3)]
    envelope = MessageEnvelope(
        source="test",
        target="any",
        payload={},
    )

    router._pending_envelope = envelope
    result = router._sort_by_strategy(records, RoutingStrategy.CAPABILITY_MATCH)
    router._pending_envelope = None

    assert len(result) == 3


def test_capability_match_no_envelope_returns_all():
    """When _pending_envelope is None, all candidates returned."""
    registry = _make_registry()
    router = SynapseRouter(registry)

    records = [_make_record(f"w{i}", ["cap-y"]) for i in range(2)]
    router._pending_envelope = None
    result = router._sort_by_strategy(records, RoutingStrategy.CAPABILITY_MATCH)

    assert len(result) == 2
