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
# Test Sse Endpoint ≡ Test
# 内涵 ≝ {Test, Sse, Endpoint}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestSseEndpoint)}
# 功能 ⊢ {Test_Sse, Sse_Endpoint, Endpoint_Init}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: test
# status: active
# ---
"""Unit tests for the /events/stream SSE endpoint in bos_daemon.

Covers:
- Content-type is text/event-stream
- Events are emitted in SSE format (data: ...\\n\\n)
- Heartbeat is sent after the configured interval
- Listener cleanup on disconnect
- Filter by task_id works

Uses direct async generator testing to avoid TestClient streaming hangs.
"""


import json
import time
from typing import Any
from unittest.mock import patch

import pytest

from organs.D_Execution.organs.engine.event_bus import BOSEvent, EventBus

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_bos_event(
    event_type: str = "agent_started",
    source: str = "test",
    payload: dict[str, Any] | None = None,
) -> BOSEvent:
    return BOSEvent(
        event_type=event_type,
        source=source,
        payload=payload or {},
        timestamp=time.time(),
        event_id="abcd1234",
    )


class _FakeRequest:
    """Minimal Request stand-in for SSE generator tests."""

    def __init__(self, disconnect_after: int = 999) -> None:
        self._call_count = 0
        self._disconnect_after = disconnect_after

    async def is_disconnected(self) -> bool:
        self._call_count += 1
        return self._call_count > self._disconnect_after


@pytest.fixture(autouse=True)
def _reset_event_bus():
    EventBus.reset_instance()
    yield
    EventBus.reset_instance()


def _patch_loader():
    return patch(
        "nucleus.Z_Microkernel.infrastructure.bos_daemon.event_interface._load_event_bus_class",
        return_value=EventBus,
    )


async def _collect_frames(gen, max_frames: int = 10) -> list[str]:
    """Collect up to max_frames SSE text frames from an async generator."""
    frames: list[str] = []
    async for frame in gen:
        frames.append(frame)
        if len(frames) >= max_frames:
            break
    return frames


def _get_sse_stream_endpoint():
    from nucleus.Z_Microkernel.infrastructure.bos_daemon.api import (
        sse_events_stream_endpoint,
    )

    return sse_events_stream_endpoint


# ---------------------------------------------------------------------------
# 1. Content-type — verified via StreamingResponse attributes
# ---------------------------------------------------------------------------


class TestSSEContentType:
    @pytest.mark.asyncio
    async def test_returns_event_stream_content_type(self) -> None:
        """The StreamingResponse must have media_type=text/event-stream."""
        with _patch_loader():
            endpoint = _get_sse_stream_endpoint()
            request = _FakeRequest(disconnect_after=1)
            response = await endpoint(request=request, filter=None)
            assert response.media_type == "text/event-stream"
            assert response.headers.get("cache-control") == "no-cache"


# ---------------------------------------------------------------------------
# 2. SSE frame format
# ---------------------------------------------------------------------------


class TestSSEFormat:
    @pytest.mark.asyncio
    async def test_connected_handshake_is_first_frame(self) -> None:
        """The first SSE frame must be a 'connected' handshake."""
        with _patch_loader():
            endpoint = _get_sse_stream_endpoint()
            request = _FakeRequest(disconnect_after=1)
            response = await endpoint(request=request, filter=None)

            frames = await _collect_frames(response.body_iterator, max_frames=1)
            assert len(frames) >= 1
            first = frames[0]
            assert first.startswith("data: ")
            assert first.endswith("\n\n")
            payload = json.loads(first[len("data: ") : -2])
            assert payload["event_type"] == "connected"
            assert "listener_id" in payload
            assert "timestamp" in payload

    @pytest.mark.asyncio
    async def test_published_events_arrive_as_sse_data_frames(self) -> None:
        """Events published to EventBus appear as 'data: {json}\\n\\n' frames."""
        bus = EventBus.get_instance()

        ev = _make_bos_event("agent_completed", "hatcher", {"task_id": "t-42"})

        with _patch_loader():
            endpoint = _get_sse_stream_endpoint()
            request = _FakeRequest(disconnect_after=2)
            response = await endpoint(request=request, filter=None)

            gen = response.body_iterator
            first = await gen.__anext__()  # connected
            assert "connected" in first

            bus.publish(ev)

            second = await gen.__anext__()
            assert second.startswith("data: ")
            body = json.loads(second[len("data: ") : -2])
            assert body["event_type"] == "agent_completed"
            assert body["payload"]["task_id"] == "t-42"


# ---------------------------------------------------------------------------
# 3. Backpressure visibility
# ---------------------------------------------------------------------------


class TestSSEBackpressureStats:
    def test_snapshot_reports_queue_depth_and_fill_ratio(self) -> None:
        """EventBus snapshot must surface queue depth and fill ratio."""
        bus = EventBus.get_instance()
        bus.add_listener()

        for i in range(5):
            bus.publish(_make_bos_event("agent_started", "test", {"seq": i}))

        snapshot = bus.snapshot()

        assert snapshot["listeners"] == 1
        assert snapshot["max_listeners"] == EventBus.MAX_LISTENERS
        assert snapshot["pending_events"] == 5
        assert snapshot["max_queue_depth"] == 5
        assert snapshot["max_queue_size"] == EventBus.MAX_QUEUE_SIZE
        assert snapshot["max_queue_fill_ratio"] == pytest.approx(5 / EventBus.MAX_QUEUE_SIZE)
        assert snapshot["saturated_listeners"] == 0
        assert snapshot["dropped_events_total"] == 0

    def test_snapshot_tracks_dropped_events_after_listener_overflow(self) -> None:
        """EventBus snapshot must count dropped deliveries once queues overflow."""
        bus = EventBus.get_instance()
        bus.add_listener()

        overflow = EventBus.MAX_QUEUE_SIZE + 10
        for i in range(overflow):
            bus.publish(_make_bos_event("agent_started", "test", {"seq": i}))

        snapshot = bus.snapshot()

        assert snapshot["listeners"] == 1
        assert snapshot["pending_events"] == EventBus.MAX_QUEUE_SIZE
        assert snapshot["max_queue_depth"] == EventBus.MAX_QUEUE_SIZE
        assert snapshot["max_queue_fill_ratio"] == 1.0
        assert snapshot["saturated_listeners"] == 1
        assert snapshot["dropped_events_total"] == 10


# ---------------------------------------------------------------------------
# 4. Heartbeat
# ---------------------------------------------------------------------------


class TestSSEHeartbeat:
    @pytest.mark.asyncio
    async def test_heartbeat_emitted_after_interval(self) -> None:
        """A ':heartbeat\\n\\n' comment must appear after the interval elapses."""
        with (
            _patch_loader(),
            patch(
                "nucleus.Z_Microkernel.infrastructure.bos_daemon.api._SSE_HEARTBEAT_INTERVAL",
                0.0,
            ),
            patch(
                "nucleus.Z_Microkernel.infrastructure.bos_daemon.api._SSE_POLL_INTERVAL",
                0.001,
            ),
        ):
            endpoint = _get_sse_stream_endpoint()
            request = _FakeRequest(disconnect_after=5)
            response = await endpoint(request=request, filter=None)

            frames = await _collect_frames(response.body_iterator, max_frames=5)
            assert any(":heartbeat" in f for f in frames), (
                f"Expected heartbeat frame, got: {frames}"
            )


# ---------------------------------------------------------------------------
# 5. Listener cleanup on disconnect
# ---------------------------------------------------------------------------


class TestListenerCleanup:
    @pytest.mark.asyncio
    async def test_listener_removed_after_disconnect(self) -> None:
        """After is_disconnected returns True, the listener must be cleaned up."""
        bus = EventBus.get_instance()
        before = bus.listener_count()

        with _patch_loader():
            endpoint = _get_sse_stream_endpoint()
            request = _FakeRequest(disconnect_after=1)
            response = await endpoint(request=request, filter=None)

            # Drain the generator to completion (disconnect_after=1)
            await _collect_frames(response.body_iterator, max_frames=20)

        assert bus.listener_count() == before


# ---------------------------------------------------------------------------
# 6. Task-ID filter
# ---------------------------------------------------------------------------


class TestSSEFilter:
    @pytest.mark.asyncio
    async def test_filter_includes_matching_task_id(self) -> None:
        """Events matching ?filter=<task_id> must pass through."""
        bus = EventBus.get_instance()

        with _patch_loader():
            endpoint = _get_sse_stream_endpoint()
            request = _FakeRequest(disconnect_after=3)
            response = await endpoint(request=request, filter="t-match")
            gen = response.body_iterator

            first = await gen.__anext__()  # connected frame
            assert "connected" in first

            bus.publish(_make_bos_event("step_started", "worker", {"task_id": "t-match"}))

            second = await gen.__anext__()
            body = json.loads(second[len("data: ") : -2])
            assert body["payload"]["task_id"] == "t-match"

    @pytest.mark.asyncio
    async def test_filter_excludes_non_matching_task_id(self) -> None:
        """Events whose task_id does not match the filter must be dropped."""
        bus = EventBus.get_instance()

        with (
            _patch_loader(),
            patch(
                "nucleus.Z_Microkernel.infrastructure.bos_daemon.api._SSE_HEARTBEAT_INTERVAL",
                0.0,
            ),
            patch(
                "nucleus.Z_Microkernel.infrastructure.bos_daemon.api._SSE_POLL_INTERVAL",
                0.001,
            ),
        ):
            endpoint = _get_sse_stream_endpoint()
            request = _FakeRequest(disconnect_after=5)
            response = await endpoint(request=request, filter="t-want")
            gen = response.body_iterator

            first = await gen.__anext__()  # connected
            assert "connected" in first

            bus.publish(_make_bos_event("step_started", "worker", {"task_id": "t-other"}))

            frames = await _collect_frames(gen, max_frames=5)
            data_frames = [f for f in frames if f.startswith("data: ") and "step_started" in f]
            assert len(data_frames) == 0, f"Filtered-out event leaked through: {data_frames}"
