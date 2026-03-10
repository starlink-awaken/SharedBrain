"""
---
Type: Test Module
Status: ACTIVE
Version: 1.0.0
Authority: tests/AGENTS.md
Layer: L3
Summary: 'Unit tests for SSE Events API (Feature 2): EventBus singleton, BOSEvent
  dataclass, SSE /bos/events endpoint, and /bos/events/status endpoint.
  ≥15 tests covering singleton lifecycle, concurrency, and HTTP behaviour.'
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Tests ≡ SSE Events API
# 内涵 ≝ {EventBus, BOSEvent, SSE_Endpoint, Status_Endpoint}
# 外延 ≝ {t | t ∈ test_suite ∧ validates(t, SSEEventsAPI)}
# 功能 ⊢ {TestEventBus, TestBOSEvent, TestSSEEndpoint, TestConcurrency}
# =============================================================================
from __future__ import annotations

import concurrent.futures
import json
import threading
import time
import unittest

from fastapi.testclient import TestClient

# ---------------------------------------------------------------------------
# Import the app under test (bos_daemon is on sys.path via conftest.py)
# ---------------------------------------------------------------------------
from bos_daemon.api import app  # noqa: E402

# ---------------------------------------------------------------------------
# Import the EventBus/BOSEvent directly for unit tests (organs/D-Execution/organs
# is added to sys.path by conftest.py, so `engine.*` is importable directly).
# We use the full underscore-alias path per P-2-02 convention to be explicit.
# ---------------------------------------------------------------------------
from organs.D_Execution.organs.engine.event_bus import BOSEvent, EventBus  # noqa: E402

client = TestClient(app, raise_server_exceptions=True)


# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------

def _make_event(etype: str = "agent_completed", source: str = "test") -> BOSEvent:
    return BOSEvent(
        event_type=etype,
        source=source,
        payload={"detail": "pytest"},
        timestamp=time.time(),
        event_id="abc12345",
    )


# ===========================================================================
# 1. EventBus singleton lifecycle
# ===========================================================================

class TestEventBusSingleton(unittest.TestCase):
    """Singleton creation, identity, and reset."""

    def setUp(self) -> None:
        EventBus.reset_instance()

    def tearDown(self) -> None:
        EventBus.reset_instance()

    # ── T-01 ─────────────────────────────────────────────────────────────────
    def test_get_instance_returns_event_bus(self) -> None:
        """get_instance() must return an EventBus object."""
        bus = EventBus.get_instance()
        self.assertIsInstance(bus, EventBus)

    # ── T-02 ─────────────────────────────────────────────────────────────────
    def test_get_instance_is_singleton(self) -> None:
        """Two consecutive calls must return the identical object."""
        bus_a = EventBus.get_instance()
        bus_b = EventBus.get_instance()
        self.assertIs(bus_a, bus_b)

    # ── T-03 ─────────────────────────────────────────────────────────────────
    def test_reset_instance_clears_singleton(self) -> None:
        """reset_instance() must produce a fresh object on the next call."""
        bus_before = EventBus.get_instance()
        EventBus.reset_instance()
        bus_after = EventBus.get_instance()
        self.assertIsNot(bus_before, bus_after)

    # ── T-04 ─────────────────────────────────────────────────────────────────
    def test_reset_clears_listeners(self) -> None:
        """After reset, a fresh bus has zero listeners."""
        bus = EventBus.get_instance()
        bus.add_listener()
        EventBus.reset_instance()
        fresh_bus = EventBus.get_instance()
        self.assertEqual(fresh_bus.listener_count(), 0)


# ===========================================================================
# 2. BOSEvent dataclass
# ===========================================================================

class TestBOSEvent(unittest.TestCase):
    """BOSEvent field validation."""

    # ── T-05 ─────────────────────────────────────────────────────────────────
    def test_bos_event_fields_are_set(self) -> None:
        """All five fields must be stored on the dataclass."""
        ev = BOSEvent(
            event_type="task_submitted",
            source="execution_scheduler",
            payload={"task_id": "t1"},
            timestamp=1234567890.0,
            event_id="deadbeef",
        )
        self.assertEqual(ev.event_type, "task_submitted")
        self.assertEqual(ev.source, "execution_scheduler")
        self.assertEqual(ev.payload, {"task_id": "t1"})
        self.assertEqual(ev.timestamp, 1234567890.0)
        self.assertEqual(ev.event_id, "deadbeef")

    # ── T-06 ─────────────────────────────────────────────────────────────────
    def test_bos_event_event_id_non_empty(self) -> None:
        """event_id must be a non-empty string when supplied by the caller."""
        ev = _make_event()
        self.assertIsInstance(ev.event_id, str)
        self.assertTrue(len(ev.event_id) > 0)

    # ── T-07 ─────────────────────────────────────────────────────────────────
    def test_bos_event_payload_is_dict(self) -> None:
        """payload field must accept and retain arbitrary dict data."""
        payload = {"worker_id": "w42", "success": True, "extra": [1, 2, 3]}
        ev = BOSEvent(
            event_type="agent_completed",
            source="hatcher",
            payload=payload,
            timestamp=time.time(),
            event_id="0f1e2d3c",
        )
        self.assertEqual(ev.payload["worker_id"], "w42")
        self.assertEqual(ev.payload["extra"], [1, 2, 3])


# ===========================================================================
# 3. add_listener / remove_listener
# ===========================================================================

class TestListenerManagement(unittest.TestCase):
    """Listener registration and deregistration."""

    def setUp(self) -> None:
        EventBus.reset_instance()
        self.bus = EventBus.get_instance()

    def tearDown(self) -> None:
        EventBus.reset_instance()

    # ── T-08 ─────────────────────────────────────────────────────────────────
    def test_add_listener_returns_string_id(self) -> None:
        """add_listener() must return a non-empty string."""
        lid = self.bus.add_listener()
        self.assertIsInstance(lid, str)
        self.assertTrue(len(lid) > 0)

    # ── T-09 ─────────────────────────────────────────────────────────────────
    def test_add_listener_returns_unique_ids(self) -> None:
        """Each add_listener() call must return a different ID."""
        ids = {self.bus.add_listener() for _ in range(10)}
        self.assertEqual(len(ids), 10)

    # ── T-10 ─────────────────────────────────────────────────────────────────
    def test_listener_count_increments(self) -> None:
        """listener_count() must reflect the number of active listeners."""
        self.assertEqual(self.bus.listener_count(), 0)
        self.bus.add_listener()
        self.assertEqual(self.bus.listener_count(), 1)
        self.bus.add_listener()
        self.assertEqual(self.bus.listener_count(), 2)

    # ── T-11 ─────────────────────────────────────────────────────────────────
    def test_remove_listener_decrements_count(self) -> None:
        """remove_listener() must remove the listener from the registry."""
        lid = self.bus.add_listener()
        self.bus.remove_listener(lid)
        self.assertEqual(self.bus.listener_count(), 0)

    # ── T-12 ─────────────────────────────────────────────────────────────────
    def test_remove_nonexistent_listener_is_silent(self) -> None:
        """remove_listener() with unknown id must not raise."""
        try:
            self.bus.remove_listener("nonexistent-id-xyz")
        except Exception as exc:  # noqa: BLE001
            self.fail(f"remove_listener raised unexpectedly: {exc}")

    # ── T-13 ─────────────────────────────────────────────────────────────────
    def test_max_listeners_raises(self) -> None:
        """Exceeding MAX_LISTENERS must raise RuntimeError."""
        original_max = EventBus.MAX_LISTENERS
        EventBus.MAX_LISTENERS = 3
        try:
            for _ in range(3):
                self.bus.add_listener()
            with self.assertRaises(RuntimeError):
                self.bus.add_listener()
        finally:
            EventBus.MAX_LISTENERS = original_max


# ===========================================================================
# 4. publish / get_events
# ===========================================================================

class TestPublishAndGetEvents(unittest.TestCase):
    """Event broadcasting and retrieval behaviour."""

    def setUp(self) -> None:
        EventBus.reset_instance()
        self.bus = EventBus.get_instance()

    def tearDown(self) -> None:
        EventBus.reset_instance()

    # ── T-14 ─────────────────────────────────────────────────────────────────
    def test_publish_broadcasts_to_all_listeners(self) -> None:
        """A published event must appear in every listener's queue."""
        lid_a = self.bus.add_listener()
        lid_b = self.bus.add_listener()
        ev = _make_event("task_submitted")
        self.bus.publish(ev)
        events_a = self.bus.get_events(lid_a)
        events_b = self.bus.get_events(lid_b)
        self.assertEqual(len(events_a), 1)
        self.assertEqual(len(events_b), 1)
        self.assertEqual(events_a[0].event_type, "task_submitted")
        self.assertEqual(events_b[0].event_type, "task_submitted")

    # ── T-15 ─────────────────────────────────────────────────────────────────
    def test_get_events_returns_events_in_order(self) -> None:
        """Events must be returned oldest-first (FIFO)."""
        lid = self.bus.add_listener()
        for i in range(5):
            self.bus.publish(
                BOSEvent(
                    event_type=f"event_{i}",
                    source="test",
                    payload={},
                    timestamp=time.time(),
                    event_id=str(i),
                )
            )
        events = self.bus.get_events(lid, max_count=10)
        types = [e.event_type for e in events]
        self.assertEqual(types, [f"event_{i}" for i in range(5)])

    # ── T-16 ─────────────────────────────────────────────────────────────────
    def test_get_events_clears_queue(self) -> None:
        """Events returned by get_events must be consumed (not returned again)."""
        lid = self.bus.add_listener()
        self.bus.publish(_make_event())
        first = self.bus.get_events(lid)
        second = self.bus.get_events(lid)
        self.assertEqual(len(first), 1)
        self.assertEqual(len(second), 0)

    # ── T-17 ─────────────────────────────────────────────────────────────────
    def test_get_events_empty_when_no_events(self) -> None:
        """get_events() must return an empty list when the queue is empty."""
        lid = self.bus.add_listener()
        result = self.bus.get_events(lid)
        self.assertEqual(result, [])

    # ── T-18 ─────────────────────────────────────────────────────────────────
    def test_get_events_unknown_listener_returns_empty(self) -> None:
        """get_events() for an unknown listener_id must return an empty list."""
        result = self.bus.get_events("no-such-id")
        self.assertEqual(result, [])

    # ── T-19 ─────────────────────────────────────────────────────────────────
    def test_max_queue_size_drops_oldest_events(self) -> None:
        """When the queue is full, the oldest events are silently dropped."""
        original_max = EventBus.MAX_QUEUE_SIZE
        EventBus.MAX_QUEUE_SIZE = 5
        EventBus.reset_instance()
        bus = EventBus.get_instance()
        # Override the new instance's maxlen by re-adding a listener
        lid = bus.add_listener()
        # Publish MAX_QUEUE_SIZE + 3 events
        for i in range(8):
            bus.publish(
                BOSEvent(
                    event_type=f"e{i}",
                    source="test",
                    payload={},
                    timestamp=time.time(),
                    event_id=str(i),
                )
            )
        events = bus.get_events(lid, max_count=100)
        # The deque(maxlen=5) retains only the 5 most recent
        self.assertLessEqual(len(events), 5)
        # Newest events must be preserved (last 5: e3..e7)
        types = [e.event_type for e in events]
        self.assertIn("e7", types)
        EventBus.MAX_QUEUE_SIZE = original_max
        EventBus.reset_instance()

    # ── T-20 ─────────────────────────────────────────────────────────────────
    def test_get_events_respects_max_count(self) -> None:
        """get_events(max_count=N) must return at most N events per call."""
        lid = self.bus.add_listener()
        for _ in range(20):
            self.bus.publish(_make_event())
        first_batch = self.bus.get_events(lid, max_count=5)
        self.assertEqual(len(first_batch), 5)
        remaining = self.bus.get_events(lid, max_count=100)
        self.assertEqual(len(remaining), 15)


# ===========================================================================
# 5. Thread safety
# ===========================================================================

class TestThreadSafety(unittest.TestCase):
    """Concurrent publish + get_events must not corrupt state."""

    def setUp(self) -> None:
        EventBus.reset_instance()
        self.bus = EventBus.get_instance()

    def tearDown(self) -> None:
        EventBus.reset_instance()

    # ── T-21 ─────────────────────────────────────────────────────────────────
    def test_concurrent_publish_and_get_events(self) -> None:
        """100 concurrent publish threads must not cause data corruption."""
        lid = self.bus.add_listener()
        n_events = 100
        errors: list[Exception] = []

        def producer(idx: int) -> None:
            try:
                self.bus.publish(
                    BOSEvent(
                        event_type="agent_started",
                        source=f"thread_{idx}",
                        payload={"idx": idx},
                        timestamp=time.time(),
                        event_id=str(idx)[:8],
                    )
                )
            except Exception as exc:  # noqa: BLE001
                errors.append(exc)

        with concurrent.futures.ThreadPoolExecutor(max_workers=20) as pool:
            futures = [pool.submit(producer, i) for i in range(n_events)]
            concurrent.futures.wait(futures)

        self.assertEqual(errors, [], f"Thread errors: {errors}")
        collected: list[BOSEvent] = []
        # Drain in multiple passes (events may arrive in batches)
        for _ in range(10):
            collected.extend(self.bus.get_events(lid, max_count=200))
        self.assertEqual(len(collected), n_events)

    # ── T-22 ─────────────────────────────────────────────────────────────────
    def test_concurrent_add_and_remove_listeners(self) -> None:
        """Concurrent add/remove calls must not raise or corrupt state."""
        added: list[str] = []
        lock = threading.Lock()
        errors: list[Exception] = []

        def add_and_remove() -> None:
            try:
                lid = self.bus.add_listener()
                with lock:
                    added.append(lid)
                time.sleep(0.001)
                self.bus.remove_listener(lid)
            except RuntimeError:
                # MAX_LISTENERS may be hit — that's acceptable behaviour
                pass
            except Exception as exc:  # noqa: BLE001
                errors.append(exc)

        with concurrent.futures.ThreadPoolExecutor(max_workers=10) as pool:
            futures = [pool.submit(add_and_remove) for _ in range(30)]
            concurrent.futures.wait(futures)

        self.assertEqual(errors, [], f"Thread errors: {errors}")
        # After all threads complete, the bus should have no lingering listeners
        self.assertEqual(self.bus.listener_count(), 0)


# ===========================================================================
# 6. SSE HTTP endpoint tests  (TestClient)
# ===========================================================================

class TestSSEStatusEndpoint(unittest.TestCase):
    """/bos/events/status endpoint."""

    def setUp(self) -> None:
        EventBus.reset_instance()

    def tearDown(self) -> None:
        EventBus.reset_instance()

    # ── T-23 ─────────────────────────────────────────────────────────────────
    def test_sse_status_returns_200(self) -> None:
        """GET /bos/events/status must return HTTP 200."""
        response = client.get("/bos/events/status")
        self.assertEqual(response.status_code, 200)

    # ── T-24 ─────────────────────────────────────────────────────────────────
    def test_sse_status_has_listeners_and_status_fields(self) -> None:
        """Response must contain 'listeners' (int) and 'status' (str)."""
        response = client.get("/bos/events/status")
        body = response.json()
        self.assertIn("listeners", body)
        self.assertIn("status", body)
        self.assertIsInstance(body["listeners"], int)
        self.assertIsInstance(body["status"], str)

    # ── T-25 ─────────────────────────────────────────────────────────────────
    def test_sse_status_active_when_event_bus_available(self) -> None:
        """status must be 'active' when EventBus is importable."""
        response = client.get("/bos/events/status")
        self.assertEqual(response.json()["status"], "active")

    # ── T-26 ─────────────────────────────────────────────────────────────────
    def test_sse_status_listeners_is_zero_initially(self) -> None:
        """After reset, listener count reported by /status must be 0."""
        response = client.get("/bos/events/status")
        self.assertEqual(response.json()["listeners"], 0)


class TestSSEEventsEndpoint(unittest.TestCase):
    """/bos/events SSE endpoint — tested via direct async invocation.

    The SSE generator is infinite-loop based, so we MUST NOT consume it via
    TestClient's streaming context (it would hang waiting for the stream to
    close).  Instead we:
      1. Call the async endpoint function directly with a mock Request.
      2. Inspect the returned StreamingResponse's media_type / headers.
      3. For generator content tests, mock is_disconnected to return True
         immediately so the generator terminates after the first yield.
    """

    def setUp(self) -> None:
        EventBus.reset_instance()

    def tearDown(self) -> None:
        EventBus.reset_instance()

    # ── T-27 ─────────────────────────────────────────────────────────────────
    def test_sse_events_returns_streaming_response(self) -> None:
        """Endpoint must return a StreamingResponse instance."""
        import asyncio

        from fastapi.responses import StreamingResponse
        from unittest.mock import AsyncMock, MagicMock

        from bos_daemon.api import sse_events_endpoint

        mock_req = MagicMock()
        mock_req.is_disconnected = AsyncMock(return_value=False)

        response = asyncio.run(sse_events_endpoint(mock_req))
        self.assertIsInstance(response, StreamingResponse)

    # ── T-28 ─────────────────────────────────────────────────────────────────
    def test_sse_events_media_type_is_text_event_stream(self) -> None:
        """StreamingResponse must advertise media_type text/event-stream."""
        import asyncio

        from unittest.mock import AsyncMock, MagicMock

        from bos_daemon.api import sse_events_endpoint

        mock_req = MagicMock()
        mock_req.is_disconnected = AsyncMock(return_value=False)

        response = asyncio.run(sse_events_endpoint(mock_req))
        self.assertEqual(response.media_type, "text/event-stream")

    # ── T-29 ─────────────────────────────────────────────────────────────────
    def test_sse_events_first_frame_is_connected_event(self) -> None:
        """The first SSE frame yielded by the generator must be 'connected'."""
        import asyncio

        from unittest.mock import AsyncMock, MagicMock

        from bos_daemon.api import sse_events_endpoint

        # Disconnect immediately after the first loop iteration
        mock_req = MagicMock()
        mock_req.is_disconnected = AsyncMock(return_value=True)

        async def consume_first_frame() -> str:
            resp = await sse_events_endpoint(mock_req)
            async for chunk in resp.body_iterator:
                if chunk:
                    return chunk if isinstance(chunk, str) else chunk.decode()
            return ""

        first_frame = asyncio.run(consume_first_frame())
        self.assertTrue(first_frame.startswith("data: "), f"Unexpected frame: {first_frame!r}")
        payload = json.loads(first_frame[len("data: "):].rstrip())
        self.assertEqual(payload["event_type"], "connected")
        self.assertIn("listener_id", payload)
        self.assertIn("timestamp", payload)

    # ── T-30 ─────────────────────────────────────────────────────────────────
    def test_sse_events_cache_control_header(self) -> None:
        """StreamingResponse must include Cache-Control: no-cache."""
        import asyncio

        from unittest.mock import AsyncMock, MagicMock

        from bos_daemon.api import sse_events_endpoint

        mock_req = MagicMock()
        mock_req.is_disconnected = AsyncMock(return_value=False)

        response = asyncio.run(sse_events_endpoint(mock_req))
        self.assertEqual(response.headers.get("cache-control"), "no-cache")

    # ── T-31 ─────────────────────────────────────────────────────────────────
    def test_sse_generator_registers_and_removes_listener(self) -> None:
        """Running the SSE generator to completion must add then remove a listener."""
        import asyncio

        from unittest.mock import AsyncMock, MagicMock

        from bos_daemon.api import sse_events_endpoint

        bus = EventBus.get_instance()
        before = bus.listener_count()

        # Disconnect after yielding connected event
        mock_req = MagicMock()
        mock_req.is_disconnected = AsyncMock(return_value=True)

        async def run_to_completion() -> int:
            resp = await sse_events_endpoint(mock_req)
            # Consume entire (now-finite) generator
            async for _ in resp.body_iterator:
                pass
            return bus.listener_count()

        after = asyncio.run(run_to_completion())
        # Generator's finally block must have removed the listener
        self.assertEqual(after, before)


if __name__ == "__main__":
    unittest.main()
