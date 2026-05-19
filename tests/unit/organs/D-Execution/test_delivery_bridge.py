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
# Test Delivery Bridge ≡ Test
# 内涵 ≝ {Test, Delivery, Bridge}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestDeliveryBridge)}
# 功能 ⊢ {Test_Delivery, Delivery_Bridge, Bridge_Init}
# =============================================================================

# ---
# domain: D-Execution
# layer: test
# status: active
# ---
"""Unit tests for DeliveryBridge control-plane bridge.

Covers:
- Full delivery lifecycle (dispatch → complete → deliver)
- Failure path (dispatch → fail → retry → dispatch → complete → deliver)
- Retry budget exhaustion
- EventBus event emission at each transition
- Custom event_publisher callback
- Attempt tracking and cleanup
"""


import asyncio
from unittest.mock import MagicMock, patch

from organs.D_Execution.organs.engine.delivery_bridge import (
    DeliveryBridge,
    DeliveryRecord,
    DeliveryStatus,
)
from organs.D_Execution.organs.engine.event_bus import EventBus

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _fresh_bus() -> EventBus:
    EventBus.reset_instance()
    return EventBus.get_instance()


def _run(coro):
    return asyncio.run(coro)


# ---------------------------------------------------------------------------
# 1. Happy-path lifecycle
# ---------------------------------------------------------------------------


class TestHappyPath:
    def test_dispatch_creates_record(self) -> None:
        bus = _fresh_bus()
        lid = bus.add_listener()
        bridge = DeliveryBridge()

        rec = _run(bridge.on_task_dispatched("t1", "w1"))

        assert isinstance(rec, DeliveryRecord)
        assert rec.task_id == "t1"
        assert rec.worker_id == "w1"
        assert rec.status == DeliveryStatus.DISPATCHED
        assert rec.attempt == 1

        events = bus.get_events(lid)
        assert any(e.event_type == "delivery.task.dispatched" for e in events)
        bus.remove_listener(lid)
        EventBus.reset_instance()

    def test_complete_creates_record(self) -> None:
        bus = _fresh_bus()
        lid = bus.add_listener()
        bridge = DeliveryBridge()
        _run(bridge.on_task_dispatched("t1", "w1"))

        rec = _run(bridge.on_task_completed("t1", "w1", {"answer": 42}))

        assert rec.status == DeliveryStatus.COMPLETED
        assert rec.result == {"answer": 42}
        assert rec.attempt == 1

        events = bus.get_events(lid)
        assert any(e.event_type == "delivery.task.completed" for e in events)
        bus.remove_listener(lid)
        EventBus.reset_instance()

    def test_deliver_result(self) -> None:
        bus = _fresh_bus()
        lid = bus.add_listener()
        bridge = DeliveryBridge()
        _run(bridge.on_task_dispatched("t1", "w1"))
        _run(bridge.on_task_completed("t1", "w1"))

        rec = _run(bridge.on_result_delivered("t1", "w1", {"ok": True}, caller_id="user-abc"))

        assert rec.status == DeliveryStatus.DELIVERED
        assert bridge.current_attempt("t1") == 0  # cleaned up

        events = bus.get_events(lid)
        delivered = [e for e in events if e.event_type == "delivery.result.delivered"]
        assert len(delivered) == 1
        assert delivered[0].payload["caller_id"] == "user-abc"
        bus.remove_listener(lid)
        EventBus.reset_instance()


# ---------------------------------------------------------------------------
# 2. Failure and retry path
# ---------------------------------------------------------------------------


class TestFailureRetry:
    def test_fail_creates_record(self) -> None:
        bus = _fresh_bus()
        lid = bus.add_listener()
        bridge = DeliveryBridge()
        _run(bridge.on_task_dispatched("t1", "w1"))

        rec = _run(bridge.on_task_failed("t1", "w1", "timeout"))

        assert rec.status == DeliveryStatus.FAILED
        assert rec.error == "timeout"

        events = bus.get_events(lid)
        assert any(e.event_type == "delivery.task.failed" for e in events)
        bus.remove_listener(lid)
        EventBus.reset_instance()

    def test_retry_increments_attempt(self) -> None:
        bus = _fresh_bus()
        lid = bus.add_listener()
        bridge = DeliveryBridge(max_retries=3)
        _run(bridge.on_task_dispatched("t1", "w1"))  # attempt 1

        rec = _run(bridge.on_retry_triggered("t1", "w1", "transient error"))

        assert rec is not None
        assert rec.status == DeliveryStatus.RETRYING
        assert rec.attempt == 2

        events = bus.get_events(lid)
        assert any(e.event_type == "delivery.retry.triggered" for e in events)
        bus.remove_listener(lid)
        EventBus.reset_instance()

    def test_retry_exhausted_returns_none(self) -> None:
        bus = _fresh_bus()
        lid = bus.add_listener()
        bridge = DeliveryBridge(max_retries=2)
        _run(bridge.on_task_dispatched("t1", "w1"))  # attempt 1
        _run(bridge.on_task_dispatched("t1", "w1"))  # attempt 2

        rec = _run(bridge.on_retry_triggered("t1", "w1", "still failing"))

        assert rec is None

        events = bus.get_events(lid)
        assert any(e.event_type == "delivery.retry.exhausted" for e in events)
        bus.remove_listener(lid)
        EventBus.reset_instance()

    def test_full_retry_cycle(self) -> None:
        """dispatch → fail → retry → dispatch → complete → deliver."""
        _fresh_bus()
        bridge = DeliveryBridge(max_retries=3)

        _run(bridge.on_task_dispatched("t1", "w1"))
        assert bridge.current_attempt("t1") == 1

        _run(bridge.on_task_failed("t1", "w1", "oom"))
        retry = _run(bridge.on_retry_triggered("t1", "w1", "auto"))
        assert retry is not None

        _run(bridge.on_task_dispatched("t1", "w2"))
        assert bridge.current_attempt("t1") == 2

        _run(bridge.on_task_completed("t1", "w2", {"ok": True}))
        delivered = _run(bridge.on_result_delivered("t1", "w2", {"ok": True}))
        assert delivered.status == DeliveryStatus.DELIVERED
        assert bridge.current_attempt("t1") == 0
        EventBus.reset_instance()


# ---------------------------------------------------------------------------
# 3. Attempt tracking
# ---------------------------------------------------------------------------


class TestAttemptTracking:
    def test_unknown_task_returns_zero(self) -> None:
        bridge = DeliveryBridge()
        assert bridge.current_attempt("nonexistent") == 0

    def test_max_retries_property(self) -> None:
        bridge = DeliveryBridge(max_retries=5)
        assert bridge.max_retries == 5

    def test_default_max_retries(self) -> None:
        bridge = DeliveryBridge()
        assert bridge.max_retries == 3


# ---------------------------------------------------------------------------
# 4. Event publisher callback
# ---------------------------------------------------------------------------


class TestEventPublisher:
    def test_custom_publisher_called_on_dispatch(self) -> None:
        _fresh_bus()
        publisher = MagicMock()
        bridge = DeliveryBridge(event_publisher=publisher)

        _run(bridge.on_task_dispatched("t1", "w1"))

        publisher.assert_called_once()
        assert publisher.call_args[0][0] == "delivery.task.dispatched"
        EventBus.reset_instance()

    def test_publisher_receives_all_lifecycle_events(self) -> None:
        _fresh_bus()
        publisher = MagicMock()
        bridge = DeliveryBridge(event_publisher=publisher)

        _run(bridge.on_task_dispatched("t1", "w1"))
        _run(bridge.on_task_completed("t1", "w1"))
        _run(bridge.on_result_delivered("t1", "w1", {"ok": True}))

        topics = [call.args[0] for call in publisher.call_args_list]
        assert "delivery.task.dispatched" in topics
        assert "delivery.task.completed" in topics
        assert "delivery.result.delivered" in topics
        EventBus.reset_instance()


# ---------------------------------------------------------------------------
# 5. Trace IDs
# ---------------------------------------------------------------------------


class TestTraceIds:
    def test_each_record_has_unique_trace_id(self) -> None:
        _fresh_bus()
        bridge = DeliveryBridge()

        r1 = _run(bridge.on_task_dispatched("t1", "w1"))
        r2 = _run(bridge.on_task_dispatched("t2", "w2"))

        assert r1.trace_id != r2.trace_id
        assert len(r1.trace_id) == 8
        EventBus.reset_instance()


# ---------------------------------------------------------------------------
# 6. EventBus unavailability
# ---------------------------------------------------------------------------


class TestEventBusUnavailable:
    def test_graceful_when_eventbus_import_fails(self) -> None:
        EventBus.reset_instance()

        import organs.D_Execution.organs.engine.event_bus as _eb_mod

        def _boom():
            raise RuntimeError("mocked unavailability")

        with patch.object(_eb_mod, "EventBus") as mock_cls:
            mock_cls.get_instance = _boom
            bridge = DeliveryBridge()
            rec = _run(bridge.on_task_dispatched("t1", "w1"))
            assert rec.status == DeliveryStatus.DISPATCHED


# ---------------------------------------------------------------------------
# 7. Dispatch metadata
# ---------------------------------------------------------------------------


class TestDispatchMetadata:
    def test_metadata_included_in_event(self) -> None:
        bus = _fresh_bus()
        lid = bus.add_listener()
        bridge = DeliveryBridge()

        _run(bridge.on_task_dispatched("t1", "w1", metadata={"priority": "high"}))

        events = bus.get_events(lid)
        dispatch = [e for e in events if e.event_type == "delivery.task.dispatched"]
        assert dispatch[0].payload["metadata"] == {"priority": "high"}
        bus.remove_listener(lid)
        EventBus.reset_instance()
