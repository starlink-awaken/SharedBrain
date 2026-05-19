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
# Test M10b Event Store ≡ Test
# 内涵 ≝ {Test, M10b, Event, Store}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestM10bEventStore)}
# 功能 ⊢ {Test_M10b, M10b_Event, Event_Init}
# =============================================================================

"""
tests/unit/test_m10b_event_store.py

≥15 tests for EventStore — Phase 10B Workstream DATA (M10B-7).
"""


import time
from datetime import UTC, datetime, timedelta

import pytest

from nucleus.Z_Microkernel.organs.event_store import BusEvent, EventStore

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def store(tmp_path):
    db = str(tmp_path / "event_store_test.db")
    return EventStore(db_path=db)


# ---------------------------------------------------------------------------
# publish() tests
# ---------------------------------------------------------------------------


def test_publish_returns_bus_event(store):
    event = store.publish("test.topic", {"msg": "hello"}, publisher="unit_test")
    assert isinstance(event, BusEvent)


def test_publish_event_has_uuid_id(store):
    event = store.publish("test.topic", {}, publisher="unit_test")
    assert event.id and len(event.id) == 36


def test_publish_stores_topic(store):
    event = store.publish("domain.action", {}, publisher="unit_test")
    assert event.topic == "domain.action"


def test_publish_stores_payload(store):
    payload = {"key": "value", "count": 7}
    event = store.publish("test.topic", payload, publisher="unit_test")
    assert event.payload == payload


def test_publish_stores_publisher(store):
    event = store.publish("test.topic", {}, publisher="my_service")
    assert event.publisher == "my_service"


def test_publish_stores_subscribers(store):
    subs = ["worker_a", "worker_b"]
    event = store.publish("test.topic", {}, publisher="source", subscribers=subs)
    assert event.subscribers == subs


def test_publish_default_subscribers_is_empty_list(store):
    event = store.publish("test.topic", {}, publisher="source")
    assert event.subscribers == []


def test_publish_event_not_processed_initially(store):
    event = store.publish("test.topic", {}, publisher="source")
    assert event.processed is False


def test_publish_timestamp_is_utc(store):
    event = store.publish("test.topic", {}, publisher="source")
    dt = datetime.fromisoformat(event.published_at)
    assert dt.tzinfo is not None


# ---------------------------------------------------------------------------
# get() tests
# ---------------------------------------------------------------------------


def test_get_returns_event_by_id(store):
    published = store.publish("test.topic", {"x": 1}, publisher="src")
    fetched = store.get(published.id)
    assert fetched is not None
    assert fetched.id == published.id


def test_get_missing_returns_none(store):
    assert store.get("does-not-exist") is None


def test_get_preserves_payload(store):
    payload = {"nested": {"a": [1, 2, 3]}}
    published = store.publish("test.topic", payload, publisher="src")
    fetched = store.get(published.id)
    assert fetched.payload == payload


# ---------------------------------------------------------------------------
# list_by_topic() tests
# ---------------------------------------------------------------------------


def test_list_by_topic_filters_correctly(store):
    store.publish("topic.a", {}, publisher="src")
    store.publish("topic.b", {}, publisher="src")
    store.publish("topic.a", {}, publisher="src")
    results = store.list_by_topic("topic.a")
    assert len(results) == 2
    assert all(e.topic == "topic.a" for e in results)


def test_list_by_topic_limit(store):
    for _ in range(10):
        store.publish("paged.topic", {}, publisher="src")
    results = store.list_by_topic("paged.topic", limit=4)
    assert len(results) == 4


def test_list_by_topic_empty_for_unknown_topic(store):
    store.publish("known.topic", {}, publisher="src")
    assert store.list_by_topic("unknown.topic") == []


# ---------------------------------------------------------------------------
# list_unprocessed() tests
# ---------------------------------------------------------------------------


def test_list_unprocessed_returns_all_by_default(store):
    e1 = store.publish("t1", {}, publisher="src")
    e2 = store.publish("t2", {}, publisher="src")
    store.mark_processed(e1.id)
    unprocessed = store.list_unprocessed()
    ids = [e.id for e in unprocessed]
    assert e2.id in ids
    assert e1.id not in ids


def test_list_unprocessed_filters_by_topic(store):
    e1 = store.publish("alpha", {}, publisher="src")
    store.publish("beta", {}, publisher="src")
    unprocessed = store.list_unprocessed(topic="alpha")
    assert len(unprocessed) == 1
    assert unprocessed[0].id == e1.id


def test_list_unprocessed_empty_when_all_processed(store):
    event = store.publish("t1", {}, publisher="src")
    store.mark_processed(event.id)
    assert store.list_unprocessed() == []


# ---------------------------------------------------------------------------
# mark_processed() tests
# ---------------------------------------------------------------------------


def test_mark_processed_returns_true_for_existing(store):
    event = store.publish("test.topic", {}, publisher="src")
    assert store.mark_processed(event.id) is True


def test_mark_processed_returns_false_for_missing(store):
    assert store.mark_processed("no-such-id") is False


def test_mark_processed_flips_flag(store):
    event = store.publish("test.topic", {}, publisher="src")
    store.mark_processed(event.id)
    fetched = store.get(event.id)
    assert fetched.processed is True


# ---------------------------------------------------------------------------
# replay() tests
# ---------------------------------------------------------------------------


def test_replay_returns_in_chronological_order(store):
    for i in range(3):
        store.publish("replay.topic", {"i": i}, publisher="src")
        time.sleep(0.005)
    events = store.replay("replay.topic")
    assert len(events) == 3
    timestamps = [e.published_at for e in events]
    assert timestamps == sorted(timestamps)


def test_replay_since_filters_old_events(store):
    store.publish("replay.topic", {}, publisher="src")
    after_ts = datetime.now(UTC).isoformat()
    time.sleep(0.01)
    store.publish("replay.topic", {}, publisher="src")
    results = store.replay("replay.topic", since=after_ts)
    assert len(results) == 1
    assert results[0].published_at >= after_ts


def test_replay_empty_topic_returns_empty_list(store):
    assert store.replay("nonexistent.topic") == []


# ---------------------------------------------------------------------------
# prune() tests
# ---------------------------------------------------------------------------


def test_prune_removes_old_processed_events(tmp_path):
    db = str(tmp_path / "prune_test.db")
    store_obj = EventStore(db_path=db)

    event = store_obj.publish("old.topic", {}, publisher="src")
    store_obj.mark_processed(event.id)

    # Backdate published_at to 40 days ago
    import sqlite3

    old_ts = (datetime.now(UTC) - timedelta(days=40)).isoformat()
    conn = sqlite3.connect(db)
    conn.execute("UPDATE bus_events SET published_at = ? WHERE id = ?", (old_ts, event.id))
    conn.commit()
    conn.close()

    pruned = store_obj.prune(older_than_days=30)
    assert pruned >= 1
    assert store_obj.get(event.id) is None


def test_prune_keeps_unprocessed_events(tmp_path):
    db = str(tmp_path / "prune_keep_test.db")
    store_obj = EventStore(db_path=db)

    event = store_obj.publish("keep.topic", {}, publisher="src")
    # Do NOT mark_processed

    import sqlite3

    old_ts = (datetime.now(UTC) - timedelta(days=40)).isoformat()
    conn = sqlite3.connect(db)
    conn.execute("UPDATE bus_events SET published_at = ? WHERE id = ?", (old_ts, event.id))
    conn.commit()
    conn.close()

    pruned = store_obj.prune(older_than_days=30)
    assert pruned == 0
    assert store_obj.get(event.id) is not None


def test_prune_returns_count(store):
    pruned = store.prune(older_than_days=30)
    assert isinstance(pruned, int)
    assert pruned == 0  # nothing to prune in fresh store


# ---------------------------------------------------------------------------
# SQLite persistence round-trip
# ---------------------------------------------------------------------------


def test_event_store_persistence_roundtrip(tmp_path):
    db = str(tmp_path / "es_roundtrip.db")
    s1 = EventStore(db_path=db)
    published = s1.publish("persist.topic", {"data": 42}, publisher="src")

    s2 = EventStore(db_path=db)
    fetched = s2.get(published.id)
    assert fetched is not None
    assert fetched.topic == "persist.topic"
    assert fetched.payload == {"data": 42}
