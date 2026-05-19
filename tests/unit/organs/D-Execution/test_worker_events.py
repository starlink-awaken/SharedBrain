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
# Test Worker Events ≡ Test
# 内涵 ≝ {Test, Worker, Events}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestWorkerEvents)}
# 功能 ⊢ {Test_Worker, Worker_Events, Events_Init}
# =============================================================================

# ---
# domain: D-Execution
# layer: test
# status: active
# ---
"""Unit tests for worker_events.emit_step_event helper.

Covers:
- Event is published to EventBus
- Event structure contains task_id, timestamp, event_type
- Invalid status raises ValueError
- Detail dict is merged into payload
"""


import time

import pytest

from organs.D_Execution.organs.engine.event_bus import EventBus
from organs.D_Execution.organs.engine.worker_events import (
    VALID_STEP_EVENT_TYPES,
    emit_step_event,
)


@pytest.fixture(autouse=True)
def _fresh_bus():
    EventBus.reset_instance()
    yield
    EventBus.reset_instance()


# ---------------------------------------------------------------------------
# 1. Event is published to EventBus
# ---------------------------------------------------------------------------


class TestEmitStepEventPublish:
    def test_event_appears_in_listener_queue(self) -> None:
        """emit_step_event must publish a BOSEvent that a listener receives."""
        bus = EventBus.get_instance()
        lid = bus.add_listener()

        emit_step_event(bus, task_id="t-1", step="fetch_context", status="step_started")

        events = bus.get_events(lid)
        assert len(events) == 1
        assert events[0].event_type == "step_started"

    def test_returned_event_matches_published(self) -> None:
        """The returned BOSEvent must be the same object that was published."""
        bus = EventBus.get_instance()
        lid = bus.add_listener()

        returned = emit_step_event(bus, "t-2", "plan", "step_completed")
        [received] = bus.get_events(lid)
        assert returned is received


# ---------------------------------------------------------------------------
# 2. Event structure
# ---------------------------------------------------------------------------


class TestEventStructure:
    def test_event_has_task_id_in_payload(self) -> None:
        bus = EventBus.get_instance()
        ev = emit_step_event(bus, "t-3", "run", "step_started")
        assert ev.payload["task_id"] == "t-3"

    def test_event_has_step_in_payload(self) -> None:
        bus = EventBus.get_instance()
        ev = emit_step_event(bus, "t-4", "aggregate", "step_completed")
        assert ev.payload["step"] == "aggregate"

    def test_event_has_valid_timestamp(self) -> None:
        before = time.time()
        bus = EventBus.get_instance()
        ev = emit_step_event(bus, "t-5", "run", "step_started")
        after = time.time()
        assert before <= ev.timestamp <= after

    def test_event_type_matches_status(self) -> None:
        bus = EventBus.get_instance()
        for status in VALID_STEP_EVENT_TYPES:
            ev = emit_step_event(bus, "t-6", "s", status)
            assert ev.event_type == status

    def test_event_id_is_8_chars(self) -> None:
        bus = EventBus.get_instance()
        ev = emit_step_event(bus, "t-7", "s", "task_output")
        assert len(ev.event_id) == 8

    def test_source_is_worker(self) -> None:
        bus = EventBus.get_instance()
        ev = emit_step_event(bus, "t-8", "s", "step_started")
        assert ev.source == "worker"


# ---------------------------------------------------------------------------
# 3. Detail merging
# ---------------------------------------------------------------------------


class TestDetailMerging:
    def test_detail_dict_merged_into_payload(self) -> None:
        bus = EventBus.get_instance()
        ev = emit_step_event(bus, "t-9", "plan", "step_completed", detail={"tokens": 42})
        assert ev.payload["tokens"] == 42
        assert ev.payload["task_id"] == "t-9"
        assert ev.payload["step"] == "plan"

    def test_none_detail_leaves_payload_minimal(self) -> None:
        bus = EventBus.get_instance()
        ev = emit_step_event(bus, "t-10", "run", "step_started", detail=None)
        assert set(ev.payload.keys()) == {"task_id", "step"}


# ---------------------------------------------------------------------------
# 4. Validation
# ---------------------------------------------------------------------------


class TestValidation:
    def test_invalid_status_raises_value_error(self) -> None:
        bus = EventBus.get_instance()
        with pytest.raises(ValueError, match="Invalid step event status"):
            emit_step_event(bus, "t-11", "s", "not_a_real_status")

    def test_all_valid_statuses_accepted(self) -> None:
        bus = EventBus.get_instance()
        for status in VALID_STEP_EVENT_TYPES:
            emit_step_event(bus, "t-12", "s", status)  # must not raise
