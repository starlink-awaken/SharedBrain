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
# Test Event Replay Engine ≡ Test
# 内涵 ≝ {Test, Event, Replay, Engine}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestEventReplayEngine)}
# 功能 ⊢ {Test_Event, Event_Replay, Replay_Init}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: test
# status: active
# ---

import pytest

from nucleus.Z_Microkernel.organs.event_replay_engine import (
    EventReplayEngine,
    ReplayFilter,
    StoredEvent,
)


@pytest.fixture()
def engine():
    eng = EventReplayEngine.__new__(EventReplayEngine)
    eng._events = []
    eng._timestamps = []
    return eng


def _make_event(topic: str, ts: float, eid: str = "") -> StoredEvent:
    return StoredEvent(
        event_id=eid or f"evt-{ts}",
        topic=topic,
        payload={"ts": ts},
        timestamp=ts,
    )


# ------------------------------------------------------------------
# Store / replay
# ------------------------------------------------------------------

class TestStoreReplay:
    def test_store_and_count(self, engine):
        engine.store_event(_make_event("a", 1.0))
        engine.store_event(_make_event("b", 2.0))
        assert engine.get_event_count() == 2

    def test_replay_all(self, engine):
        engine.store_event(_make_event("a", 1.0))
        engine.store_event(_make_event("a", 2.0))
        result = engine.replay(ReplayFilter())
        assert len(result) == 2

    def test_replay_by_topic(self, engine):
        engine.store_event(_make_event("a", 1.0))
        engine.store_event(_make_event("b", 2.0))
        result = engine.replay(ReplayFilter(topic="a"))
        assert len(result) == 1
        assert result[0].topic == "a"

    def test_replay_since(self, engine):
        engine.store_event(_make_event("a", 1.0))
        engine.store_event(_make_event("a", 5.0))
        result = engine.replay(ReplayFilter(since=3.0))
        assert len(result) == 1

    def test_replay_until(self, engine):
        engine.store_event(_make_event("a", 1.0))
        engine.store_event(_make_event("a", 5.0))
        result = engine.replay(ReplayFilter(until=3.0))
        assert len(result) == 1

    def test_replay_limit(self, engine):
        for i in range(20):
            engine.store_event(_make_event("a", float(i)))
        result = engine.replay(ReplayFilter(limit=5))
        assert len(result) == 5

    def test_replay_by_topic_convenience(self, engine):
        engine.store_event(_make_event("x", 1.0))
        engine.store_event(_make_event("y", 2.0))
        result = engine.replay_by_topic("x")
        assert len(result) == 1

    def test_out_of_order_insert(self, engine):
        engine.store_event(_make_event("a", 5.0))
        engine.store_event(_make_event("a", 1.0))
        result = engine.replay(ReplayFilter())
        assert result[0].timestamp == 1.0
        assert result[1].timestamp == 5.0


# ------------------------------------------------------------------
# Topic stats / prune / latest
# ------------------------------------------------------------------

class TestStatsAndMaintenance:
    def test_topic_stats(self, engine):
        engine.store_event(_make_event("a", 1.0))
        engine.store_event(_make_event("a", 2.0))
        engine.store_event(_make_event("b", 3.0))
        stats = engine.get_topic_stats()
        assert stats == {"a": 2, "b": 1}

    def test_prune_before(self, engine):
        engine.store_event(_make_event("a", 1.0))
        engine.store_event(_make_event("a", 5.0))
        removed = engine.prune_before(3.0)
        assert removed == 1
        assert engine.get_event_count() == 1

    def test_get_latest(self, engine):
        engine.store_event(_make_event("a", 1.0))
        engine.store_event(_make_event("a", 2.0))
        engine.store_event(_make_event("b", 3.0))
        latest = engine.get_latest("a", n=1)
        assert len(latest) == 1
        assert latest[0].timestamp == 2.0

    def test_get_latest_n(self, engine):
        for i in range(5):
            engine.store_event(_make_event("a", float(i)))
        latest = engine.get_latest("a", n=3)
        assert len(latest) == 3
        assert latest[0].timestamp == 2.0
