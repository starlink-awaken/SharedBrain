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
# Test M5 Omega Wiring ≡ Test
# 内涵 ≝ {Test, M5, Omega, Wiring}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestM5OmegaWiring)}
# 功能 ⊢ {Test_M5, M5_Omega, Omega_Init}
# =============================================================================

"""
tests/unit/test_m5_omega_wiring.py

Tests for M5-Omega wiring:
  1. EventBus.bridge_topology_graph() — creates and stores topology refs
  2. EventBus.reset_instance()        — cleans up topology refs
  3. AutoHealer._broadcast_healing_fact() — federation proposal + p2p broadcast
  4. Federation proposal failure does NOT block p2p broadcast
"""


import asyncio
import types
from unittest.mock import MagicMock, patch

import pytest

from organs.D_Execution.organs.engine.event_bus import EventBus

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture(autouse=True)
def _reset_eventbus():
    """Ensure every test starts with a pristine EventBus singleton."""
    EventBus.reset_instance()
    yield
    EventBus.reset_instance()


# ===========================================================================
# Part 1 — EventBus.bridge_topology_graph()
# ===========================================================================


class TestBridgeTopologyGraph:
    """Verify EventBus ↔ TopologyGraph wiring via PulseEventBridge."""

    def test_bridge_creates_topology_graph_ref(self):
        """bridge_topology_graph() should store a TopologyGraph instance."""
        fake_topo = MagicMock(name="TopologyGraph")
        fake_bridge = MagicMock(name="PulseEventBridge")
        fake_module = types.ModuleType("fake_topo_module")
        fake_module.TopologyGraph = MagicMock(return_value=fake_topo)
        fake_module.PulseEventBridge = MagicMock(return_value=fake_bridge)

        with patch("importlib.import_module", return_value=fake_module) as mock_import:
            EventBus.bridge_topology_graph()
            mock_import.assert_called_once_with("organs.D_Monitoring.organs.topology_graph")

        assert EventBus._topology_graph is fake_topo
        assert EventBus._topology_bridge is fake_bridge

    def test_bridge_creates_pulse_event_bridge_with_topo(self):
        """PulseEventBridge should receive the TopologyGraph instance."""
        fake_topo = MagicMock(name="TopologyGraph")
        fake_module = types.ModuleType("fake_topo_module")
        fake_module.TopologyGraph = MagicMock(return_value=fake_topo)
        fake_module.PulseEventBridge = MagicMock()

        with patch("importlib.import_module", return_value=fake_module):
            EventBus.bridge_topology_graph()

        fake_module.PulseEventBridge.assert_called_once_with(fake_topo)

    def test_bridge_ensures_singleton_exists(self):
        """bridge_topology_graph() must create the EventBus singleton."""
        assert EventBus._instance is None

        fake_module = types.ModuleType("fake_topo_module")
        fake_module.TopologyGraph = MagicMock()
        fake_module.PulseEventBridge = MagicMock()

        with patch("importlib.import_module", return_value=fake_module):
            EventBus.bridge_topology_graph()

        assert EventBus._instance is not None

    def test_bridge_import_error_is_silent(self):
        """When the topology module is unavailable, no exception escapes."""
        with patch("importlib.import_module", side_effect=ImportError("no module")):
            EventBus.bridge_topology_graph()  # must not raise

        assert EventBus._topology_graph is None
        assert EventBus._topology_bridge is None

    def test_bridge_generic_exception_is_silent(self):
        """Arbitrary exceptions during wiring are caught and logged."""
        with patch("importlib.import_module", side_effect=RuntimeError("boom")):
            EventBus.bridge_topology_graph()  # must not raise

        assert EventBus._topology_graph is None


# ===========================================================================
# Part 2 — EventBus.reset_instance() cleans up topology refs
# ===========================================================================


class TestResetInstanceCleansTopology:
    """Verify reset_instance() nullifies topology references."""

    def test_reset_clears_topology_graph(self):
        EventBus._topology_graph = MagicMock()
        EventBus._topology_bridge = MagicMock()

        EventBus.reset_instance()

        assert EventBus._topology_graph is None
        assert EventBus._topology_bridge is None

    def test_reset_clears_all_bridge_refs(self):
        """Both ResultBus and TopologyGraph refs should be cleared."""
        EventBus._result_bridge = MagicMock()
        EventBus._topology_graph = MagicMock()
        EventBus._topology_bridge = MagicMock()
        EventBus._instance = EventBus()

        EventBus.reset_instance()

        assert EventBus._instance is None
        assert EventBus._result_bridge is None
        assert EventBus._topology_graph is None
        assert EventBus._topology_bridge is None


# ===========================================================================
# Part 3 — AutoHealer._broadcast_healing_fact() calls both paths
# ===========================================================================


class TestBroadcastHealingFact:
    """Verify AutoHealer broadcasts via federation AND p2p."""

    @pytest.fixture()
    def healer(self):
        from organs.D_Genesis.organs.auto_healer import AutoHealer

        return AutoHealer()

    @pytest.fixture()
    def sample_metrics(self):
        from organs.D_Genesis.organs.auto_healer import HealingMetrics

        return HealingMetrics(tests_run=10, tests_passed=9, tests_failed=1)

    def test_calls_federation_proposal_then_p2p_broadcast(self, healer, sample_metrics):
        """Both Router.call URIs should be invoked in order."""
        call_order: list[str] = []

        async def fake_router_call(uri, params):
            call_order.append(uri)
            return {"status": "success", "patch_id": "test-patch-123"}

        with patch(
            "nucleus.Z_Microkernel.organs.uri_router.Router.call",
            side_effect=fake_router_call,
        ):
            asyncio.run(healer._broadcast_healing_fact("test_pattern", "diff_data", sample_metrics))

        assert len(call_order) == 2
        assert call_order[0] == "bos://gateway/healing/propose"
        assert call_order[1] == "bos://gateway/p2p/broadcast"

    def test_federation_proposal_contains_correct_fields(self, healer, sample_metrics):
        """The proposal dict should include node_id, failure_pattern, etc."""
        captured_params: list[dict] = []

        async def capture_call(uri, params):
            captured_params.append({"uri": uri, "params": params})
            return {"status": "success", "patch_id": "p1"}

        with patch(
            "nucleus.Z_Microkernel.organs.uri_router.Router.call",
            side_effect=capture_call,
        ):
            asyncio.run(healer._broadcast_healing_fact("pattern_x", "diff_x", sample_metrics))

        # First call is the federation proposal
        proposal = captured_params[0]["params"]
        assert "node_id" in proposal
        assert proposal["failure_pattern"] == "pattern_x"
        assert proposal["patch_diff"] == "diff_x"
        assert "validation_result" in proposal
        assert "success_rate" in proposal["validation_result"]

    def test_p2p_broadcast_still_sends_fact(self, healer, sample_metrics):
        """The p2p broadcast should send the fact structure unchanged."""
        captured: list[dict] = []

        async def capture_call(uri, params):
            captured.append({"uri": uri, "params": params})
            return {"status": "success"}

        with patch(
            "nucleus.Z_Microkernel.organs.uri_router.Router.call",
            side_effect=capture_call,
        ):
            asyncio.run(healer._broadcast_healing_fact("pat", "dif", sample_metrics))

        broadcast = captured[1]
        assert broadcast["uri"] == "bos://gateway/p2p/broadcast"
        assert "facts" in broadcast["params"]
        fact = broadcast["params"]["facts"][0]
        assert fact["pred"] == "healed_by"
        assert fact["obj"] == "patch"


# ===========================================================================
# Part 4 — Federation proposal failure does NOT block p2p broadcast
# ===========================================================================


class TestFederationFailureDoesNotBlockBroadcast:
    """Failures in federation proposal must not prevent p2p broadcast."""

    @pytest.fixture()
    def healer(self):
        from organs.D_Genesis.organs.auto_healer import AutoHealer

        return AutoHealer()

    @pytest.fixture()
    def sample_metrics(self):
        from organs.D_Genesis.organs.auto_healer import HealingMetrics

        return HealingMetrics(tests_run=5, tests_passed=5)

    def test_p2p_broadcast_succeeds_when_federation_raises(self, healer, sample_metrics):
        """p2p broadcast should still be called even if federation blows up."""
        call_log: list[str] = []

        async def flaky_call(uri, params):
            call_log.append(uri)
            if "healing/propose" in uri:
                raise ConnectionError("federation node unreachable")
            return {"status": "success"}

        with patch(
            "nucleus.Z_Microkernel.organs.uri_router.Router.call",
            side_effect=flaky_call,
        ):
            asyncio.run(healer._broadcast_healing_fact("p", "d", sample_metrics))

        assert "bos://gateway/healing/propose" in call_log
        assert "bos://gateway/p2p/broadcast" in call_log

    def test_p2p_broadcast_succeeds_when_federation_returns_error(self, healer, sample_metrics):
        """p2p broadcast proceeds even when federation returns an error dict."""
        call_log: list[str] = []

        async def error_call(uri, params):
            call_log.append(uri)
            if "healing/propose" in uri:
                return {"error": "quorum not reached"}
            return {"status": "success"}

        with patch(
            "nucleus.Z_Microkernel.organs.uri_router.Router.call",
            side_effect=error_call,
        ):
            asyncio.run(healer._broadcast_healing_fact("p", "d", sample_metrics))

        assert len(call_log) == 2
        assert call_log[1] == "bos://gateway/p2p/broadcast"

    def test_no_exception_when_both_calls_fail(self, healer, sample_metrics):
        """Even if both calls fail, _broadcast_healing_fact should not raise."""

        async def all_fail(uri, params):
            raise RuntimeError("total failure")

        with patch(
            "nucleus.Z_Microkernel.organs.uri_router.Router.call",
            side_effect=all_fail,
        ):
            # Must not raise
            asyncio.run(healer._broadcast_healing_fact("p", "d", sample_metrics))
