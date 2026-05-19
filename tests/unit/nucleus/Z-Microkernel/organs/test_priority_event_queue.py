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
# Test Priority Event Queue ≡ Test
# 内涵 ≝ {Test, Priority, Event, Queue}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestPriorityEventQueue)}
# 功能 ⊢ {Test_Priority, Priority_Event, Event_Init}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: test
# status: active
# ---

import time
import uuid

import pytest

from nucleus.Z_Microkernel.organs.priority_event_queue import (
    PriorityEvent,
    PriorityEventQueue,
    PriorityLevel,
)


@pytest.fixture()
def queue():
    q = PriorityEventQueue.__new__(PriorityEventQueue)
    q._heap = []
    q._stats = {"enqueued": 0, "dequeued": 0, "dropped": 0}
    q._dropped_by_priority = dict.fromkeys(PriorityLevel, 0)
    return q


def _evt(
    priority: PriorityLevel = PriorityLevel.NORMAL,
    topic: str = "test",
    ts: float | None = None,
) -> PriorityEvent:
    return PriorityEvent(
        event_id=str(uuid.uuid4()),
        priority=priority,
        topic=topic,
        payload={},
        timestamp=ts or time.time(),
    )


# ------------------------------------------------------------------
# Enqueue / dequeue
# ------------------------------------------------------------------

class TestEnqueueDequeue:
    def test_enqueue_increases_size(self, queue):
        queue.enqueue(_evt())
        assert queue.size() == 1

    def test_dequeue_empty(self, queue):
        assert queue.dequeue() is None

    def test_dequeue_returns_highest_priority(self, queue):
        queue.enqueue(_evt(PriorityLevel.LOW))
        queue.enqueue(_evt(PriorityLevel.CRITICAL))
        queue.enqueue(_evt(PriorityLevel.NORMAL))
        ev = queue.dequeue()
        assert ev.priority == PriorityLevel.CRITICAL

    def test_dequeue_fifo_within_same_priority(self, queue):
        e1 = _evt(PriorityLevel.NORMAL, ts=1.0)
        e2 = _evt(PriorityLevel.NORMAL, ts=2.0)
        queue.enqueue(e1)
        queue.enqueue(e2)
        assert queue.dequeue().timestamp == 1.0
        assert queue.dequeue().timestamp == 2.0

    def test_peek_does_not_remove(self, queue):
        queue.enqueue(_evt(PriorityLevel.HIGH))
        peeked = queue.peek()
        assert peeked is not None
        assert queue.size() == 1

    def test_peek_empty(self, queue):
        assert queue.peek() is None


# ------------------------------------------------------------------
# Size by priority
# ------------------------------------------------------------------

class TestSizeByPriority:
    def test_size_by_priority(self, queue):
        queue.enqueue(_evt(PriorityLevel.LOW))
        queue.enqueue(_evt(PriorityLevel.LOW))
        queue.enqueue(_evt(PriorityLevel.HIGH))
        counts = queue.size_by_priority()
        assert counts[PriorityLevel.LOW] == 2
        assert counts[PriorityLevel.HIGH] == 1
        assert counts[PriorityLevel.NORMAL] == 0


# ------------------------------------------------------------------
# Backpressure
# ------------------------------------------------------------------

class TestBackpressure:
    def test_no_drop_under_limit(self, queue):
        for _ in range(5):
            queue.enqueue(_evt(PriorityLevel.LOW))
        dropped = queue.apply_backpressure(max_low=10)
        assert dropped == 0
        assert queue.size() == 5

    def test_drop_excess_low(self, queue):
        for _ in range(10):
            queue.enqueue(_evt(PriorityLevel.LOW))
        queue.enqueue(_evt(PriorityLevel.CRITICAL))
        dropped = queue.apply_backpressure(max_low=3)
        assert dropped == 7
        assert queue.size() == 4  # 3 LOW + 1 CRITICAL

    def test_backpressure_preserves_high(self, queue):
        for _ in range(10):
            queue.enqueue(_evt(PriorityLevel.LOW))
        queue.enqueue(_evt(PriorityLevel.HIGH))
        queue.apply_backpressure(max_low=0)
        assert queue.size() == 1
        assert queue.dequeue().priority == PriorityLevel.HIGH


# ------------------------------------------------------------------
# Stats
# ------------------------------------------------------------------

class TestStats:
    def test_stats_tracking(self, queue):
        queue.enqueue(_evt(PriorityLevel.NORMAL))
        queue.enqueue(_evt(PriorityLevel.LOW))
        queue.dequeue()
        stats = queue.get_stats()
        assert stats["enqueued"] == 2
        assert stats["dequeued"] == 1
        assert stats["current_size"] == 1

    def test_stats_with_drops(self, queue):
        for _ in range(5):
            queue.enqueue(_evt(PriorityLevel.LOW))
        queue.apply_backpressure(max_low=2)
        stats = queue.get_stats()
        assert stats["dropped"] == 3
        assert stats["dropped_by_priority"]["LOW"] == 3
