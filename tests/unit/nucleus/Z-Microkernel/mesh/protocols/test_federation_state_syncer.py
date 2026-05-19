from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Copilot"
Layer: tests/unit
Summary: FederationStateSyncer unit tests — CRDT ops, vector clock, sync protocol.
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Federation State Syncer ≡ Test
# 内涵 ≝ {Test, Federation, State, Syncer}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestFederationStateSyncer)}
# 功能 ⊢ {Test_Federation, Federation_State, State_Init}
# =============================================================================



import time

from nucleus.Z_Microkernel.mesh.protocols.federation_state_syncer import (
    CRDTState,
    FederationStateSyncer,
    VectorClock,
)

# ---------------------------------------------------------------------------
# VectorClock tests
# ---------------------------------------------------------------------------


class TestVectorClock:
    def test_increment(self) -> None:
        vc = VectorClock()
        vc.increment("A")
        vc.increment("A")
        vc.increment("B")
        assert vc.clocks == {"A": 2, "B": 1}

    def test_merge_takes_max(self) -> None:
        a = VectorClock(clocks={"A": 3, "B": 1})
        b = VectorClock(clocks={"A": 1, "B": 5, "C": 2})
        a.merge(b)
        assert a.clocks == {"A": 3, "B": 5, "C": 2}

    def test_happens_before(self) -> None:
        a = VectorClock(clocks={"A": 1, "B": 1})
        b = VectorClock(clocks={"A": 2, "B": 2})
        assert a.happens_before(b) is True
        assert b.happens_before(a) is False

    def test_concurrent(self) -> None:
        a = VectorClock(clocks={"A": 2, "B": 1})
        b = VectorClock(clocks={"A": 1, "B": 2})
        assert a.is_concurrent(b) is True

    def test_equal_clocks_not_happens_before(self) -> None:
        a = VectorClock(clocks={"A": 1})
        b = VectorClock(clocks={"A": 1})
        assert a.happens_before(b) is False
        assert a.is_concurrent(b) is True


# ---------------------------------------------------------------------------
# LWW-Register tests
# ---------------------------------------------------------------------------


class TestLWWRegister:
    def test_set_and_get(self) -> None:
        s = FederationStateSyncer("node-1")
        s.set("color", "blue")
        assert s.get("color") == "blue"

    def test_overwrite(self) -> None:
        s = FederationStateSyncer("node-1")
        s.set("color", "blue")
        s.set("color", "red")
        assert s.get("color") == "red"

    def test_get_missing_returns_none(self) -> None:
        s = FederationStateSyncer("node-1")
        assert s.get("nonexistent") is None


# ---------------------------------------------------------------------------
# G-Counter tests
# ---------------------------------------------------------------------------


class TestGCounter:
    def test_increment_returns_total(self) -> None:
        s = FederationStateSyncer("node-1")
        assert s.increment("hits") == 1
        assert s.increment("hits") == 2
        assert s.increment("hits", 5) == 7

    def test_get_returns_counter_sum(self) -> None:
        s = FederationStateSyncer("node-1")
        s.increment("hits", 3)
        assert s.get("hits") == 3


# ---------------------------------------------------------------------------
# OR-Set tests
# ---------------------------------------------------------------------------


class TestORSet:
    def test_add_and_get(self) -> None:
        s = FederationStateSyncer("node-1")
        s.add_to_set("tags", "python")
        s.add_to_set("tags", "rust")
        result = s.get("tags")
        assert isinstance(result, set)
        assert result == {"python", "rust"}

    def test_remove(self) -> None:
        s = FederationStateSyncer("node-1")
        s.add_to_set("tags", "python")
        s.add_to_set("tags", "rust")
        s.remove_from_set("tags", "python")
        assert s.get("tags") == {"rust"}

    def test_add_after_remove(self) -> None:
        s = FederationStateSyncer("node-1")
        s.add_to_set("tags", "python")
        s.remove_from_set("tags", "python")
        s.add_to_set("tags", "python")
        assert "python" in s.get("tags")


# ---------------------------------------------------------------------------
# Sync protocol tests
# ---------------------------------------------------------------------------


class TestSync:
    def test_get_sync_state_structure(self) -> None:
        s = FederationStateSyncer("node-1")
        s.set("k", "v")
        state = s.get_sync_state()
        assert isinstance(state, CRDTState)
        assert state.node_id == "node-1"
        assert "lww" in state.data

    def test_receive_sync_lww(self) -> None:
        a = FederationStateSyncer("A")
        b = FederationStateSyncer("B")
        a.set("color", "blue")
        time.sleep(0.01)
        b.set("color", "red")
        state_b = b.get_sync_state()
        result = a.receive_sync(state_b)
        assert result["merged_keys"] >= 1
        assert a.get("color") == "red"

    def test_receive_sync_g_counter(self) -> None:
        a = FederationStateSyncer("A")
        b = FederationStateSyncer("B")
        a.increment("hits", 3)
        b.increment("hits", 5)
        state_b = b.get_sync_state()
        a.receive_sync(state_b)
        assert a.get("hits") == 8  # 3 (A) + 5 (B)

    def test_receive_sync_or_set(self) -> None:
        a = FederationStateSyncer("A")
        b = FederationStateSyncer("B")
        a.add_to_set("tags", "python")
        b.add_to_set("tags", "rust")
        state_b = b.get_sync_state()
        a.receive_sync(state_b)
        assert a.get("tags") == {"python", "rust"}

    def test_anti_entropy(self) -> None:
        a = FederationStateSyncer("A")
        b = FederationStateSyncer("B")
        a.set("x", 1)
        b.set("y", 2)
        peer_state = b.get_sync_state()
        sent, merged = a.anti_entropy(peer_state)
        assert isinstance(sent, CRDTState)
        assert isinstance(merged, CRDTState)
        assert a.get("y") == 2


# ---------------------------------------------------------------------------
# get_all, get_clock, get_stats
# ---------------------------------------------------------------------------


class TestAccessors:
    def test_get_all_mixed_types(self) -> None:
        s = FederationStateSyncer("node-1")
        s.set("name", "alice")
        s.increment("count", 5)
        s.add_to_set("tags", "a")
        all_data = s.get_all()
        assert all_data["name"] == "alice"
        assert all_data["count"] == 5
        assert "a" in all_data["tags"]

    def test_get_clock_returns_copy(self) -> None:
        s = FederationStateSyncer("node-1")
        c = s.get_clock()
        assert isinstance(c, VectorClock)
        c.increment("node-1")
        assert s.get_clock().clocks["node-1"] < c.clocks["node-1"]

    def test_stats_track_operations(self) -> None:
        s = FederationStateSyncer("node-1")
        s.set("a", 1)
        s.get("a")
        s.increment("b")
        s.add_to_set("c", "x")
        s.remove_from_set("c", "x")
        stats = s.get_stats()
        assert stats["sets"] == 1
        assert stats["gets"] == 1
        assert stats["increments"] == 1
        assert stats["set_adds"] == 1
        assert stats["set_removes"] == 1
