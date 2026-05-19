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
# Test Topology Graph ≡ Test
# 内涵 ≝ {Test, Topology, Graph}
# 外延 ≝ {e | e ∈ D-Monitoring ∧ implements(e, TestTopologyGraph)}
# 功能 ⊢ {Test_Topology, Topology_Graph, Graph_Init}
# =============================================================================

# ---
# domain: D-Monitoring
# layer: test
# status: active
# ---
"""Unit tests for TopologyGraph — neuro-viz topology modelling."""


import time

import pytest

from organs.D_Monitoring.organs.topology_graph import (
    PulseEvent,
    PulseEventBridge,
    TopologyEdge,
    TopologyGraph,
    TopologyNode,
    TopologySnapshot,
)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_node(
    node_id: str = "node-1",
    node_type: str = "organ",
    status: str = "active",
    eu_balance: float = 10.0,
    last_seen: float | None = None,
) -> TopologyNode:
    return TopologyNode(
        id=node_id,
        node_type=node_type,
        status=status,
        metadata={},
        last_seen=last_seen or time.time(),
        eu_balance=eu_balance,
    )


def _make_edge(
    source: str = "node-1",
    target: str = "node-2",
    edge_type: str = "data_flow",
    weight: float = 1.0,
) -> TopologyEdge:
    return TopologyEdge(
        source_id=source,
        target_id=target,
        edge_type=edge_type,
        weight=weight,
        metadata={},
        last_active=time.time(),
    )


def _make_pulse(
    source: str = "node-1",
    target: str = "node-2",
    event_type: str = "data_transfer",
    eu_cost: float = 0.5,
) -> PulseEvent:
    return PulseEvent(
        event_id=f"pulse-{time.time_ns()}",
        source_node=source,
        target_node=target,
        event_type=event_type,
        payload={},
        timestamp=time.time(),
        eu_cost=eu_cost,
    )


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture()
def graph() -> TopologyGraph:
    return TopologyGraph(max_history=100)


@pytest.fixture()
def populated_graph(graph: TopologyGraph) -> TopologyGraph:
    """Graph with 3 nodes and 2 edges pre-loaded."""
    for nid in ("n1", "n2", "n3"):
        graph.register_node(_make_node(node_id=nid))
    graph.add_edge(_make_edge(source="n1", target="n2"))
    graph.add_edge(_make_edge(source="n2", target="n3", edge_type="control"))
    return graph


# ---------------------------------------------------------------------------
# Node Registration & Removal
# ---------------------------------------------------------------------------


class TestNodeRegistration:
    def test_register_new_node(self, graph: TopologyGraph) -> None:
        node = _make_node(node_id="alpha")
        graph.register_node(node)
        snap = graph.get_snapshot()
        assert len(snap.nodes) == 1
        assert snap.nodes[0].id == "alpha"

    def test_register_updates_existing_node(self, graph: TopologyGraph) -> None:
        graph.register_node(_make_node(node_id="alpha", status="active"))
        graph.register_node(_make_node(node_id="alpha", status="error"))
        snap = graph.get_snapshot()
        assert len(snap.nodes) == 1
        assert snap.nodes[0].status == "error"

    def test_remove_node(self, populated_graph: TopologyGraph) -> None:
        populated_graph.remove_node("n2")
        snap = populated_graph.get_snapshot()
        node_ids = [n.id for n in snap.nodes]
        assert "n2" not in node_ids

    def test_remove_node_also_removes_edges(self, populated_graph: TopologyGraph) -> None:
        populated_graph.remove_node("n2")
        snap = populated_graph.get_snapshot()
        # Both edges involving n2 should be gone
        assert len(snap.edges) == 0

    def test_remove_nonexistent_node_is_noop(self, graph: TopologyGraph) -> None:
        # Should not raise
        graph.remove_node("does-not-exist")


# ---------------------------------------------------------------------------
# Edge Creation & Removal
# ---------------------------------------------------------------------------


class TestEdgeManagement:
    def test_add_edge(self, graph: TopologyGraph) -> None:
        graph.register_node(_make_node(node_id="a"))
        graph.register_node(_make_node(node_id="b"))
        graph.add_edge(_make_edge(source="a", target="b"))
        snap = graph.get_snapshot()
        assert len(snap.edges) == 1
        assert snap.edges[0].source_id == "a"
        assert snap.edges[0].target_id == "b"

    def test_add_edge_updates_existing(self, graph: TopologyGraph) -> None:
        graph.register_node(_make_node(node_id="a"))
        graph.register_node(_make_node(node_id="b"))
        graph.add_edge(_make_edge(source="a", target="b", weight=1.0))
        graph.add_edge(_make_edge(source="a", target="b", weight=5.0))
        snap = graph.get_snapshot()
        assert len(snap.edges) == 1
        assert snap.edges[0].weight == 5.0

    def test_remove_edge(self, populated_graph: TopologyGraph) -> None:
        populated_graph.remove_edge("n1", "n2")
        snap = populated_graph.get_snapshot()
        assert len(snap.edges) == 1
        assert snap.edges[0].source_id == "n2"

    def test_remove_nonexistent_edge_is_noop(self, graph: TopologyGraph) -> None:
        graph.remove_edge("x", "y")


# ---------------------------------------------------------------------------
# Pulse Recording & Edge Weight Updates
# ---------------------------------------------------------------------------


class TestPulseRecording:
    def test_record_pulse_creates_edge_if_missing(self, graph: TopologyGraph) -> None:
        graph.register_node(_make_node(node_id="s"))
        graph.register_node(_make_node(node_id="t"))
        pulse = _make_pulse(source="s", target="t", eu_cost=1.0)
        graph.record_pulse(pulse)
        snap = graph.get_snapshot()
        assert len(snap.edges) == 1

    def test_pulse_updates_edge_weight(self, graph: TopologyGraph) -> None:
        graph.register_node(_make_node(node_id="s"))
        graph.register_node(_make_node(node_id="t"))
        for _ in range(5):
            graph.record_pulse(_make_pulse(source="s", target="t"))
        snap = graph.get_snapshot()
        # Weight should reflect pulse count
        assert snap.edges[0].weight >= 5.0

    def test_pulse_updates_node_last_seen(self, graph: TopologyGraph) -> None:
        before = time.time()
        graph.register_node(_make_node(node_id="s", last_seen=before - 100))
        graph.register_node(_make_node(node_id="t", last_seen=before - 100))
        graph.record_pulse(_make_pulse(source="s", target="t"))
        snap = graph.get_snapshot()
        for n in snap.nodes:
            assert n.last_seen >= before

    def test_pulse_history_bounded(self) -> None:
        g = TopologyGraph(max_history=3)
        g.register_node(_make_node(node_id="a"))
        g.register_node(_make_node(node_id="b"))
        for _ in range(10):
            g.record_pulse(_make_pulse(source="a", target="b"))
        # Internal history should be capped
        assert len(g._pulse_history) <= 3


# ---------------------------------------------------------------------------
# Snapshot Generation
# ---------------------------------------------------------------------------


class TestSnapshot:
    def test_snapshot_counts(self, populated_graph: TopologyGraph) -> None:
        snap = populated_graph.get_snapshot()
        assert isinstance(snap, TopologySnapshot)
        assert len(snap.nodes) == 3
        assert len(snap.edges) == 2
        assert snap.active_connections == 2

    def test_snapshot_eu_flow_from_pulses(self, graph: TopologyGraph) -> None:
        graph.register_node(_make_node(node_id="a"))
        graph.register_node(_make_node(node_id="b"))
        graph.record_pulse(_make_pulse(source="a", target="b", eu_cost=2.5))
        graph.record_pulse(_make_pulse(source="a", target="b", eu_cost=1.5))
        snap = graph.get_snapshot()
        assert snap.total_eu_flow == pytest.approx(4.0, abs=0.01)

    def test_snapshot_timestamp_is_recent(self, graph: TopologyGraph) -> None:
        before = time.time()
        snap = graph.get_snapshot()
        assert snap.timestamp >= before


# ---------------------------------------------------------------------------
# Hot Paths
# ---------------------------------------------------------------------------


class TestHotPaths:
    def test_hot_paths_returns_top_n(self, graph: TopologyGraph) -> None:
        for i in range(5):
            src, tgt = f"n{i}", f"n{i + 1}"
            graph.register_node(_make_node(node_id=src))
            graph.register_node(_make_node(node_id=tgt))
            for _ in range(i + 1):
                graph.record_pulse(_make_pulse(source=src, target=tgt))

        hot = graph.get_hot_paths(top_n=3)
        assert len(hot) == 3
        # Weights should be descending
        assert hot[0].weight >= hot[1].weight >= hot[2].weight

    def test_hot_paths_empty_graph(self, graph: TopologyGraph) -> None:
        assert graph.get_hot_paths() == []


# ---------------------------------------------------------------------------
# Neighbor Discovery
# ---------------------------------------------------------------------------


class TestNeighbors:
    def test_get_node_neighbors(self, populated_graph: TopologyGraph) -> None:
        neighbors = populated_graph.get_node_neighbors("n2")
        ids = {n.id for n in neighbors}
        assert "n1" in ids
        assert "n3" in ids

    def test_neighbors_of_leaf_node(self, populated_graph: TopologyGraph) -> None:
        neighbors = populated_graph.get_node_neighbors("n3")
        assert len(neighbors) == 1
        assert neighbors[0].id == "n2"

    def test_neighbors_nonexistent_node(self, graph: TopologyGraph) -> None:
        assert graph.get_node_neighbors("ghost") == []


# ---------------------------------------------------------------------------
# Stale Node Pruning
# ---------------------------------------------------------------------------


class TestStalePruning:
    def test_prune_removes_old_nodes(self, graph: TopologyGraph) -> None:
        old_time = time.time() - 600
        graph.register_node(_make_node(node_id="old", last_seen=old_time))
        graph.register_node(_make_node(node_id="fresh"))
        pruned = graph.prune_stale_nodes(max_age_seconds=300.0)
        assert pruned == 1
        snap = graph.get_snapshot()
        assert len(snap.nodes) == 1
        assert snap.nodes[0].id == "fresh"

    def test_prune_also_removes_edges(self, graph: TopologyGraph) -> None:
        old_time = time.time() - 600
        graph.register_node(_make_node(node_id="old", last_seen=old_time))
        graph.register_node(_make_node(node_id="fresh"))
        graph.add_edge(_make_edge(source="old", target="fresh"))
        graph.prune_stale_nodes(max_age_seconds=300.0)
        snap = graph.get_snapshot()
        assert len(snap.edges) == 0

    def test_prune_nothing_when_all_fresh(self, populated_graph: TopologyGraph) -> None:
        pruned = populated_graph.prune_stale_nodes(max_age_seconds=300.0)
        assert pruned == 0


# ---------------------------------------------------------------------------
# Energy Flow
# ---------------------------------------------------------------------------


class TestEnergyFlow:
    def test_energy_flow_per_node(self, graph: TopologyGraph) -> None:
        graph.register_node(_make_node(node_id="a"))
        graph.register_node(_make_node(node_id="b"))
        graph.register_node(_make_node(node_id="c"))
        graph.record_pulse(_make_pulse(source="a", target="b", eu_cost=3.0))
        graph.record_pulse(_make_pulse(source="a", target="c", eu_cost=2.0))
        flow = graph.get_energy_flow()
        # 'a' sent 5.0 total (outbound)
        assert flow["a"] == pytest.approx(-5.0, abs=0.01)
        # 'b' received 3.0
        assert flow["b"] == pytest.approx(3.0, abs=0.01)
        # 'c' received 2.0
        assert flow["c"] == pytest.approx(2.0, abs=0.01)

    def test_energy_flow_empty(self, graph: TopologyGraph) -> None:
        assert graph.get_energy_flow() == {}


# ---------------------------------------------------------------------------
# Serialization (to_dict)
# ---------------------------------------------------------------------------


class TestSerialization:
    def test_to_dict_structure(self, populated_graph: TopologyGraph) -> None:
        d = populated_graph.to_dict()
        assert "nodes" in d
        assert "edges" in d
        assert "timestamp" in d
        assert "total_eu_flow" in d
        assert "active_connections" in d
        assert isinstance(d["nodes"], list)
        assert isinstance(d["edges"], list)

    def test_to_dict_node_fields(self, graph: TopologyGraph) -> None:
        graph.register_node(_make_node(node_id="x", node_type="gateway", eu_balance=42.0))
        d = graph.to_dict()
        node = d["nodes"][0]
        assert node["id"] == "x"
        assert node["node_type"] == "gateway"
        assert node["eu_balance"] == 42.0

    def test_to_dict_edge_fields(self, graph: TopologyGraph) -> None:
        graph.register_node(_make_node(node_id="a"))
        graph.register_node(_make_node(node_id="b"))
        graph.add_edge(_make_edge(source="a", target="b", edge_type="healing", weight=7.0))
        d = graph.to_dict()
        edge = d["edges"][0]
        assert edge["source_id"] == "a"
        assert edge["target_id"] == "b"
        assert edge["edge_type"] == "healing"
        assert edge["weight"] == 7.0

    def test_to_dict_is_json_serializable(self, populated_graph: TopologyGraph) -> None:
        import json

        d = populated_graph.to_dict()
        # Must not raise
        json.dumps(d)


# ---------------------------------------------------------------------------
# PulseEventBridge
# ---------------------------------------------------------------------------


class TestPulseEventBridge:
    @pytest.fixture()
    def bridge_graph(self) -> TopologyGraph:
        g = TopologyGraph(max_history=50)
        g.register_node(_make_node(node_id="src"))
        g.register_node(_make_node(node_id="dst"))
        return g

    @pytest.fixture()
    def bridge(self, bridge_graph: TopologyGraph) -> PulseEventBridge:
        return PulseEventBridge(topology=bridge_graph)

    def test_worker_event_maps_to_data_flow(
        self,
        bridge: PulseEventBridge,
        bridge_graph: TopologyGraph,
    ) -> None:
        event = {
            "event_type": "worker_started",
            "source": "src",
            "payload": {"target": "dst"},
            "timestamp": time.time(),
            "event_id": "e1",
        }
        bridge.on_event(event)
        snap = bridge_graph.get_snapshot()
        assert len(snap.edges) == 1
        assert snap.edges[0].edge_type == "data_flow"

    def test_consensus_event_maps_to_control(
        self,
        bridge: PulseEventBridge,
        bridge_graph: TopologyGraph,
    ) -> None:
        event = {
            "event_type": "consensus_reached",
            "source": "src",
            "payload": {"target": "dst"},
            "timestamp": time.time(),
            "event_id": "e2",
        }
        bridge.on_event(event)
        snap = bridge_graph.get_snapshot()
        assert snap.edges[0].edge_type == "control"

    def test_federation_event_maps_to_federation(
        self,
        bridge: PulseEventBridge,
        bridge_graph: TopologyGraph,
    ) -> None:
        event = {
            "event_type": "federation_sync",
            "source": "src",
            "payload": {"target": "dst"},
            "timestamp": time.time(),
            "event_id": "e3",
        }
        bridge.on_event(event)
        snap = bridge_graph.get_snapshot()
        assert snap.edges[0].edge_type == "federation"

    def test_heal_event_maps_to_healing(
        self,
        bridge: PulseEventBridge,
        bridge_graph: TopologyGraph,
    ) -> None:
        event = {
            "event_type": "heal_triggered",
            "source": "src",
            "payload": {"target": "dst"},
            "timestamp": time.time(),
            "event_id": "e4",
        }
        bridge.on_event(event)
        snap = bridge_graph.get_snapshot()
        assert snap.edges[0].edge_type == "healing"

    def test_unknown_event_maps_to_data_flow(
        self,
        bridge: PulseEventBridge,
        bridge_graph: TopologyGraph,
    ) -> None:
        event = {
            "event_type": "something_else",
            "source": "src",
            "payload": {"target": "dst"},
            "timestamp": time.time(),
            "event_id": "e5",
        }
        bridge.on_event(event)
        snap = bridge_graph.get_snapshot()
        assert snap.edges[0].edge_type == "data_flow"

    def test_bridge_extracts_eu_cost(
        self,
        bridge: PulseEventBridge,
        bridge_graph: TopologyGraph,
    ) -> None:
        event = {
            "event_type": "worker_done",
            "source": "src",
            "payload": {"target": "dst", "eu_cost": 7.5},
            "timestamp": time.time(),
            "event_id": "e6",
        }
        bridge.on_event(event)
        snap = bridge_graph.get_snapshot()
        assert snap.total_eu_flow == pytest.approx(7.5, abs=0.01)


# ---------------------------------------------------------------------------
# Call Interface (BOS-URI handler)
# ---------------------------------------------------------------------------


class TestCallInterface:
    def test_call_get_snapshot(self, populated_graph: TopologyGraph) -> None:
        result = populated_graph.call("get_snapshot", {})
        assert "nodes" in result
        assert "edges" in result

    def test_call_get_hot_paths(self, populated_graph: TopologyGraph) -> None:
        result = populated_graph.call("get_hot_paths", {"top_n": 2})
        assert isinstance(result, dict)
        assert "hot_paths" in result

    def test_call_get_energy_flow(self, populated_graph: TopologyGraph) -> None:
        result = populated_graph.call("get_energy_flow", {})
        assert isinstance(result, dict)
        assert "energy_flow" in result

    def test_call_unknown_action(self, graph: TopologyGraph) -> None:
        result = graph.call("nonexistent_action", {})
        assert "error" in result
