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
# Test Event Bus Sse ≡ Test
# 内涵 ≝ {Test, Event, Bus, Sse}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestEventBusSse)}
# 功能 ⊢ {Test_Event, Event_Bus, Bus_Init}
# =============================================================================

# ---
# domain: D-Execution
# layer: organ
# status: active
# ---
"""Unit tests for EventBus SSE subscriber-side behaviour.

Covers:
- Singleton identity (get_instance returns same object)
- Publish broadcasts to all registered listeners
- Listener receives correct event data (fields match)
- Graceful handling of edge cases (unknown listener, listener removed mid-stream,
  MAX_LISTENERS enforcement)
"""


import threading
import time

import pytest

from organs.D_Execution.organs.engine.event_bus import BOSEvent, EventBus, make_event

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _fresh() -> EventBus:
    """Return a pristine EventBus singleton (resets state between tests)."""
    EventBus.reset_instance()
    return EventBus.get_instance()


# ---------------------------------------------------------------------------
# 1. Singleton
# ---------------------------------------------------------------------------


class TestSingleton:
    def test_get_instance_returns_same_object(self) -> None:
        """Two consecutive get_instance() calls must return the identical object."""
        EventBus.reset_instance()
        a = EventBus.get_instance()
        b = EventBus.get_instance()
        assert a is b

    def test_get_instance_is_thread_safe(self) -> None:
        """Concurrent first-time creation must still produce exactly one instance."""
        EventBus.reset_instance()
        results: list[EventBus] = []

        def _grab() -> None:
            results.append(EventBus.get_instance())

        threads = [threading.Thread(target=_grab) for _ in range(20)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        # All threads must have received the same singleton object
        assert all(r is results[0] for r in results)

    def test_reset_instance_clears_singleton(self) -> None:
        """After reset, get_instance creates a fresh bus (different object)."""
        bus1 = EventBus.get_instance()
        EventBus.reset_instance()
        bus2 = EventBus.get_instance()
        assert bus1 is not bus2


# ---------------------------------------------------------------------------
# 2. Publish triggers all registered subscribers
# ---------------------------------------------------------------------------


class TestPublishFanout:
    def test_publish_delivers_to_all_listeners(self) -> None:
        """Event published to a bus with N listeners must appear in every queue."""
        bus = _fresh()
        ids = [bus.add_listener() for _ in range(5)]
        event = make_event("task_submitted", "scheduler", {"task_id": "t1"})

        bus.publish(event)

        for lid in ids:
            events = bus.get_events(lid)
            assert len(events) == 1, f"Listener {lid} should have received exactly 1 event"
            assert events[0] is event

    def test_publish_multiple_events_ordered(self) -> None:
        """Events must arrive in publish order (FIFO per listener)."""
        bus = _fresh()
        lid = bus.add_listener()

        types_sent = ["task_submitted", "agent_started", "agent_completed"]
        for et in types_sent:
            bus.publish(make_event(et, "src", {}))

        received = [e.event_type for e in bus.get_events(lid, max_count=10)]
        assert received == types_sent

    def test_publish_with_no_listeners_does_not_raise(self) -> None:
        """Publishing when there are no subscribers must be a silent no-op."""
        bus = _fresh()
        assert bus.listener_count() == 0
        bus.publish(make_event("agent_failed", "src", {}))  # must not raise

    def test_listener_count_tracks_registrations(self) -> None:
        bus = _fresh()
        assert bus.listener_count() == 0
        id1 = bus.add_listener()
        assert bus.listener_count() == 1
        id2 = bus.add_listener()
        assert bus.listener_count() == 2
        bus.remove_listener(id1)
        assert bus.listener_count() == 1
        bus.remove_listener(id2)
        assert bus.listener_count() == 0


# ---------------------------------------------------------------------------
# 3. Subscriber callback receives correct event data
# ---------------------------------------------------------------------------


class TestEventDataIntegrity:
    def test_event_fields_preserved_after_publish(self) -> None:
        """All BOSEvent fields must be identical after a round-trip through the bus."""
        bus = _fresh()
        lid = bus.add_listener()

        original = make_event(
            "consensus_reached",
            "consensus_monitor",
            {"workers": ["w1", "w2"], "confidence": 0.95},
        )
        bus.publish(original)

        [received] = bus.get_events(lid)
        assert received.event_type == original.event_type
        assert received.source == original.source
        assert received.payload == original.payload
        assert received.timestamp == original.timestamp
        assert received.event_id == original.event_id

    def test_make_event_fills_timestamp_and_id(self) -> None:
        """make_event factory must set non-empty timestamp and event_id."""
        before = time.time()
        ev = make_event("task_cancelled", "scheduler", {})
        after = time.time()

        assert before <= ev.timestamp <= after
        assert len(ev.event_id) == 8

    def test_bos_event_is_dataclass(self) -> None:
        """BOSEvent must be constructible as a plain dataclass."""
        ev = BOSEvent(
            event_type="agent_started",
            source="hatcher",
            payload={"worker": "w-99"},
            timestamp=1_700_000_000.0,
            event_id="abcd1234",
        )
        assert ev.event_type == "agent_started"
        assert ev.source == "hatcher"
        assert ev.payload == {"worker": "w-99"}
        assert ev.event_id == "abcd1234"

    def test_get_events_max_count_limits_drain(self) -> None:
        """get_events max_count must cap how many events are drained per call."""
        bus = _fresh()
        lid = bus.add_listener()

        for i in range(10):
            bus.publish(make_event("agent_started", "src", {"i": i}))

        first_batch = bus.get_events(lid, max_count=3)
        assert len(first_batch) == 3

        second_batch = bus.get_events(lid, max_count=100)
        assert len(second_batch) == 7  # remaining 7


# ---------------------------------------------------------------------------
# 4. Graceful handling of edge cases / "subscriber exceptions"
# ---------------------------------------------------------------------------


class TestGracefulEdgeCases:
    def test_get_events_unknown_listener_returns_empty_list(self) -> None:
        """Polling a non-existent listener must return [] without raising."""
        bus = _fresh()
        result = bus.get_events("nonexistent-listener-id")
        assert result == []

    def test_remove_unknown_listener_is_silent_noop(self) -> None:
        """Removing a listener ID that was never registered must not raise."""
        bus = _fresh()
        bus.remove_listener("ghost-listener")  # must not raise

    def test_listener_removed_mid_stream_does_not_lose_other_queues(self) -> None:
        """Removing one listener while others are active must not affect remaining queues."""
        bus = _fresh()
        keep = bus.add_listener()
        remove_me = bus.add_listener()

        bus.publish(make_event("task_submitted", "sched", {"x": 1}))
        bus.remove_listener(remove_me)
        bus.publish(make_event("agent_started", "sched", {"x": 2}))

        events = bus.get_events(keep, max_count=10)
        assert len(events) == 2
        assert events[0].event_type == "task_submitted"
        assert events[1].event_type == "agent_started"

    def test_max_listeners_raises_runtime_error(self) -> None:
        """Adding more than MAX_LISTENERS connections must raise RuntimeError."""
        bus = _fresh()
        # Register exactly MAX_LISTENERS
        ids = [bus.add_listener() for _ in range(EventBus.MAX_LISTENERS)]
        assert bus.listener_count() == EventBus.MAX_LISTENERS

        with pytest.raises(RuntimeError, match="MAX_LISTENERS"):
            bus.add_listener()

        # Clean up so teardown is fast
        for lid in ids:
            bus.remove_listener(lid)

    def test_queue_bounded_oldest_entry_silently_dropped(self) -> None:
        """Publishing more than MAX_QUEUE_SIZE events must not raise; oldest drop silently."""
        bus = _fresh()
        lid = bus.add_listener()

        overflow = EventBus.MAX_QUEUE_SIZE + 10
        for i in range(overflow):
            bus.publish(make_event("agent_started", "src", {"seq": i}))

        events = bus.get_events(lid, max_count=EventBus.MAX_QUEUE_SIZE + 10)
        # The queue is bounded — no more than MAX_QUEUE_SIZE events survive
        assert len(events) <= EventBus.MAX_QUEUE_SIZE
        # The retained events must be the most-recent ones (oldest were silently dropped)
        last_seq = events[-1].payload["seq"]
        assert last_seq == overflow - 1

    def test_concurrent_publish_and_listen_is_thread_safe(self) -> None:
        """Simultaneous publish + get_events from multiple threads must not corrupt state."""
        bus = _fresh()
        lid = bus.add_listener()
        published: list[str] = []
        lock = threading.Lock()

        def _publish(n: int) -> None:
            for i in range(n):
                ev = make_event("agent_completed", "worker", {"i": i})
                bus.publish(ev)
                with lock:
                    published.append(ev.event_id)

        threads = [threading.Thread(target=_publish, args=(20,)) for _ in range(5)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        # Drain — may not see all 100 if queue filled, but must not raise
        drained = bus.get_events(lid, max_count=EventBus.MAX_QUEUE_SIZE)
        assert all(isinstance(e, BOSEvent) for e in drained)
