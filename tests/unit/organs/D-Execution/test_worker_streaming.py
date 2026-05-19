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
# Test Worker Streaming ≡ Test
# 内涵 ≝ {Test, Worker, Streaming}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestWorkerStreaming)}
# 功能 ⊢ {Test_Worker, Worker_Streaming, Streaming_Init}
# =============================================================================

# ---
# domain: D-Execution
# layer: test
# status: active
# ---
"""Tests for worker lifecycle event streaming via EventBus.

Validates that :func:`stream_worker_event` publishes correctly structured
events and that Hatcher lifecycle integration emits the right events at
spawn, start, complete, fail, and cancel points.
"""


import time

import pytest

from organs.D_Execution.organs.engine.event_bus import BOSEvent, EventBus
from organs.D_Execution.organs.engine.worker_events import (
    WORKER_LIFECYCLE_TOPIC,
    WorkerEventType,
    stream_worker_event,
)


@pytest.fixture(autouse=True)
def _reset_event_bus():
    """Ensure a fresh EventBus singleton for every test."""
    EventBus.reset_instance()
    yield
    EventBus.reset_instance()


# ── stream_worker_event unit tests ────────────────────────────────────────────


class TestStreamWorkerEvent:
    """Tests for the stream_worker_event helper function."""

    def test_spawned_event_emitted(self) -> None:
        bus = EventBus.get_instance()
        lid = bus.add_listener()

        ev = stream_worker_event(bus, WorkerEventType.worker_spawned, "w-001")

        assert isinstance(ev, BOSEvent)
        assert ev.event_type == "worker_spawned"
        assert ev.source == "hatcher"

        events = bus.get_events(lid)
        assert len(events) == 1
        assert events[0].event_id == ev.event_id

    def test_started_event_emitted(self) -> None:
        bus = EventBus.get_instance()
        lid = bus.add_listener()

        stream_worker_event(bus, WorkerEventType.worker_started, "w-002")

        events = bus.get_events(lid)
        assert len(events) == 1
        assert events[0].event_type == "worker_started"

    def test_completed_event_emitted(self) -> None:
        bus = EventBus.get_instance()
        lid = bus.add_listener()

        stream_worker_event(bus, WorkerEventType.worker_completed, "w-003")

        events = bus.get_events(lid)
        assert len(events) == 1
        assert events[0].event_type == "worker_completed"

    def test_failed_event_emitted(self) -> None:
        bus = EventBus.get_instance()
        lid = bus.add_listener()

        stream_worker_event(bus, WorkerEventType.worker_failed, "w-004", {"error": "boom"})

        events = bus.get_events(lid)
        assert len(events) == 1
        assert events[0].event_type == "worker_failed"
        assert events[0].payload["error"] == "boom"

    def test_cancelled_event_emitted(self) -> None:
        bus = EventBus.get_instance()
        lid = bus.add_listener()

        stream_worker_event(bus, WorkerEventType.worker_cancelled, "w-005")

        events = bus.get_events(lid)
        assert len(events) == 1
        assert events[0].event_type == "worker_cancelled"


class TestEventPayloadStructure:
    """Validate the required keys and structure of every lifecycle event."""

    @pytest.mark.parametrize("event_type", list(WorkerEventType))
    def test_payload_contains_required_keys(self, event_type: WorkerEventType) -> None:
        bus = EventBus.get_instance()
        bus.add_listener()

        ev = stream_worker_event(bus, event_type, "w-struct")

        assert ev.payload["topic"] == WORKER_LIFECYCLE_TOPIC
        assert ev.payload["worker_id"] == "w-struct"
        assert ev.payload["event"] == event_type.value

    def test_extra_payload_merged(self) -> None:
        bus = EventBus.get_instance()

        ev = stream_worker_event(
            bus,
            WorkerEventType.worker_spawned,
            "w-extra",
            {"handler": "cli_subprocess", "pid": 42},
        )

        assert ev.payload["handler"] == "cli_subprocess"
        assert ev.payload["pid"] == 42
        assert ev.payload["topic"] == WORKER_LIFECYCLE_TOPIC

    def test_event_has_timestamp_and_id(self) -> None:
        bus = EventBus.get_instance()

        ev = stream_worker_event(bus, WorkerEventType.worker_started, "w-ts")

        assert isinstance(ev.timestamp, float)
        assert ev.timestamp <= time.time()
        assert isinstance(ev.event_id, str)
        assert len(ev.event_id) == 8

    def test_source_is_hatcher(self) -> None:
        bus = EventBus.get_instance()

        ev = stream_worker_event(bus, WorkerEventType.worker_completed, "w-src")

        assert ev.source == "hatcher"

    def test_rejects_invalid_event_type(self) -> None:
        bus = EventBus.get_instance()

        with pytest.raises(TypeError, match="WorkerEventType"):
            stream_worker_event(bus, "not_an_enum", "w-bad")  # type: ignore[arg-type]


class TestEventBusSubscription:
    """Verify that EventBus listeners correctly receive lifecycle events."""

    def test_multiple_listeners_receive_same_event(self) -> None:
        bus = EventBus.get_instance()
        lid1 = bus.add_listener()
        lid2 = bus.add_listener()

        stream_worker_event(bus, WorkerEventType.worker_spawned, "w-multi")

        ev1 = bus.get_events(lid1)
        ev2 = bus.get_events(lid2)
        assert len(ev1) == 1
        assert len(ev2) == 1
        assert ev1[0].event_id == ev2[0].event_id

    def test_listener_receives_events_in_order(self) -> None:
        bus = EventBus.get_instance()
        lid = bus.add_listener()

        stream_worker_event(bus, WorkerEventType.worker_spawned, "w-order")
        stream_worker_event(bus, WorkerEventType.worker_started, "w-order")
        stream_worker_event(bus, WorkerEventType.worker_completed, "w-order")

        events = bus.get_events(lid)
        assert len(events) == 3
        types = [e.event_type for e in events]
        assert types == ["worker_spawned", "worker_started", "worker_completed"]

    def test_removed_listener_misses_events(self) -> None:
        bus = EventBus.get_instance()
        lid = bus.add_listener()
        bus.remove_listener(lid)

        stream_worker_event(bus, WorkerEventType.worker_failed, "w-gone")

        assert bus.get_events(lid) == []

    def test_full_lifecycle_sequence(self) -> None:
        """Simulate a complete worker lifecycle and verify all events arrive."""
        bus = EventBus.get_instance()
        lid = bus.add_listener()

        stream_worker_event(bus, WorkerEventType.worker_spawned, "w-full")
        stream_worker_event(bus, WorkerEventType.worker_started, "w-full")
        stream_worker_event(bus, WorkerEventType.worker_completed, "w-full")

        events = bus.get_events(lid)
        assert len(events) == 3
        assert all(e.payload["worker_id"] == "w-full" for e in events)
        assert all(e.payload["topic"] == WORKER_LIFECYCLE_TOPIC for e in events)

    def test_failed_lifecycle_sequence(self) -> None:
        """Simulate a worker that fails after starting."""
        bus = EventBus.get_instance()
        lid = bus.add_listener()

        stream_worker_event(bus, WorkerEventType.worker_spawned, "w-fail")
        stream_worker_event(bus, WorkerEventType.worker_started, "w-fail")
        stream_worker_event(bus, WorkerEventType.worker_failed, "w-fail", {"error": "OOM"})

        events = bus.get_events(lid)
        assert len(events) == 3
        assert events[2].event_type == "worker_failed"
        assert events[2].payload["error"] == "OOM"
