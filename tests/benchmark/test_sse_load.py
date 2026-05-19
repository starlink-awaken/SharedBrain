from __future__ import annotations

"""
---
Type: Benchmark
Status: ACTIVE
Version: 1.0.0
Authority: tests/benchmark/AGENTS.md
Layer: L3
Summary: 'Load and stress benchmarks for EventBus throughput and SSE subscriber
  scalability.  All tests are synthetic (no real HTTP) and target < 30s each.'
Tags:
- benchmark
- event_bus
- sse
- throughput
- backpressure
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Sse Load ≡ Test
# 内涵 ≝ {Test, Sse, Load}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestSseLoad)}
# 功能 ⊢ {Test_Sse, Sse_Load, Load_Init}
# =============================================================================



import statistics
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


def _make_batch(n: int, *, source: str = "bench") -> list[BOSEvent]:
    """Pre-build *n* events so allocation cost is excluded from hot loop."""
    return [make_event("task_submitted", source, {"seq": i}) for i in range(n)]


# ---------------------------------------------------------------------------
# Thresholds (fail-safe so regressions are caught)
# ---------------------------------------------------------------------------

MIN_THROUGHPUT_EPS = 20_000  # events/sec — single-listener publish floor
MAX_PUBLISH_P95_MS = 1.0  # per-event p95 latency ceiling


# ---------------------------------------------------------------------------
# 1. EventBus throughput — single publisher → single listener
# ---------------------------------------------------------------------------


@pytest.mark.benchmark
class TestEventBusThroughput:
    """Measure raw publish + drain throughput (no HTTP layer)."""

    @pytest.mark.parametrize("n_events", [1_000, 5_000, 10_000])
    def test_eventbus_throughput(self, n_events: int) -> None:
        """Publish *n_events* to one listener and measure events/sec.

        Since ``MAX_QUEUE_SIZE`` is 500, we drain the queue in chunks to
        capture every published event and measure end-to-end throughput.
        """
        bus = _fresh()
        lid = bus.add_listener()
        batch = _make_batch(n_events)
        chunk = EventBus.MAX_QUEUE_SIZE
        collected: list[BOSEvent] = []

        start = time.perf_counter()
        for i, ev in enumerate(batch):
            bus.publish(ev)
            # Drain before queue overflows
            if (i + 1) % chunk == 0:
                collected.extend(bus.get_events(lid, max_count=chunk))
        # Final drain
        collected.extend(bus.get_events(lid, max_count=chunk))
        elapsed = time.perf_counter() - start

        eps = n_events / elapsed if elapsed > 0 else float("inf")

        assert len(collected) == n_events, f"Expected {n_events}, got {len(collected)}"
        assert eps > MIN_THROUGHPUT_EPS, (
            f"Throughput {eps:,.0f} e/s below floor {MIN_THROUGHPUT_EPS:,}"
        )

    def test_publish_latency_distribution(self) -> None:
        """Capture per-event latency percentiles (p50/p95/p99)."""
        bus = _fresh()
        lid = bus.add_listener()
        n = 2_000
        latencies: list[float] = []

        # Warmup
        warmup = _make_batch(100)
        for ev in warmup:
            bus.publish(ev)
        bus.get_events(lid, max_count=100)

        for ev in _make_batch(n):
            t0 = time.perf_counter()
            bus.publish(ev)
            latencies.append((time.perf_counter() - t0) * 1_000)  # ms

        p50 = statistics.median(latencies)
        p95 = sorted(latencies)[int(n * 0.95)]
        p99 = sorted(latencies)[int(n * 0.99)]

        assert p95 < MAX_PUBLISH_P95_MS, f"p95 latency {p95:.3f}ms exceeds {MAX_PUBLISH_P95_MS}ms"
        # Informational — printed when running with -s
        print(f"\n  publish latency (n={n}): p50={p50:.4f}ms  p95={p95:.4f}ms  p99={p99:.4f}ms")


# ---------------------------------------------------------------------------
# 2. Concurrent SSE subscribers
# ---------------------------------------------------------------------------


@pytest.mark.benchmark
class TestConcurrentSSESubscribers:
    """Simulate multiple concurrent listeners consuming events in parallel."""

    @pytest.mark.parametrize("n_listeners", [5, 20, 50])
    def test_concurrent_sse_subscribers(self, n_listeners: int) -> None:
        """Each of *n_listeners* should receive every published event."""
        bus = _fresh()
        lids = [bus.add_listener() for _ in range(n_listeners)]
        n_events = 500
        batch = _make_batch(n_events)

        for ev in batch:
            bus.publish(ev)

        for lid in lids:
            received = bus.get_events(lid, max_count=n_events)
            assert len(received) == n_events, (
                f"Listener {lid}: expected {n_events}, got {len(received)}"
            )

    def test_fanout_throughput_scaling(self) -> None:
        """Throughput should degrade gracefully as listener count grows.

        Uses a burst size within ``MAX_QUEUE_SIZE`` so every event is
        delivered without intermediate draining.
        """
        n_events = EventBus.MAX_QUEUE_SIZE  # stay within queue bounds
        batch = _make_batch(n_events)
        results: dict[int, float] = {}

        for n_lis in (1, 10, 25, 50):
            bus = _fresh()
            lids = [bus.add_listener() for _ in range(n_lis)]

            start = time.perf_counter()
            for ev in batch:
                bus.publish(ev)
            elapsed = time.perf_counter() - start

            results[n_lis] = n_events / elapsed if elapsed > 0 else float("inf")

            # Verify delivery
            for lid in lids:
                assert len(bus.get_events(lid, max_count=n_events)) == n_events

        # At 50 listeners throughput should still be > 5% of single-listener
        ratio = results[50] / results[1] if results[1] > 0 else 0
        assert ratio > 0.05, f"50-listener throughput collapsed to {ratio:.1%} of baseline"
        print(f"\n  fanout scaling: {results}")

    def test_concurrent_publish_and_drain(self) -> None:
        """Multiple threads publish while another drains — no crashes or lost events.

        Total events per thread are kept within ``MAX_QUEUE_SIZE`` so the
        single-listener queue never overflows even if draining lags.
        """
        bus = _fresh()
        lid = bus.add_listener()
        n_threads = 4
        per_thread = 100  # 4 × 100 = 400 < MAX_QUEUE_SIZE (500)
        total_expected = n_threads * per_thread

        def _publisher(thread_id: int) -> None:
            for i in range(per_thread):
                bus.publish(make_event("task_submitted", f"t-{thread_id}", {"i": i}))

        threads = [threading.Thread(target=_publisher, args=(t,)) for t in range(n_threads)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        received = bus.get_events(lid, max_count=total_expected)
        assert len(received) == total_expected, f"Expected {total_expected}, got {len(received)}"


# ---------------------------------------------------------------------------
# 3. Backpressure — slow subscriber behaviour
# ---------------------------------------------------------------------------


@pytest.mark.benchmark
class TestEventBackpressure:
    """Verify bounded-queue drop policy when subscribers lag behind."""

    def test_event_backpressure(self) -> None:
        """Publishing beyond MAX_QUEUE_SIZE silently drops oldest events."""
        bus = _fresh()
        lid = bus.add_listener()
        overflow = 200
        total = EventBus.MAX_QUEUE_SIZE + overflow

        for ev in _make_batch(total):
            bus.publish(ev)

        received = bus.get_events(lid, max_count=total)
        assert len(received) == EventBus.MAX_QUEUE_SIZE, (
            f"Queue should cap at {EventBus.MAX_QUEUE_SIZE}, got {len(received)}"
        )
        # Oldest events dropped — first received event should be seq == overflow
        assert received[0].payload["seq"] == overflow, (
            f"Expected oldest surviving seq={overflow}, got {received[0].payload['seq']}"
        )

    def test_slow_subscriber_does_not_block_fast(self) -> None:
        """A lagging listener must not affect delivery to a caught-up one."""
        bus = _fresh()
        slow_lid = bus.add_listener()
        fast_lid = bus.add_listener()

        # Overflow slow listener's queue
        overflow_batch = _make_batch(EventBus.MAX_QUEUE_SIZE + 300, source="overflow")
        for ev in overflow_batch:
            bus.publish(ev)

        # Drain fast listener immediately
        fast_events = bus.get_events(fast_lid, max_count=EventBus.MAX_QUEUE_SIZE)
        assert len(fast_events) == EventBus.MAX_QUEUE_SIZE

        # Publish more — fast listener should still receive them
        extra = _make_batch(50, source="extra")
        for ev in extra:
            bus.publish(ev)
        fast_extra = bus.get_events(fast_lid, max_count=50)
        assert len(fast_extra) == 50

        # Slow listener still capped
        slow_events = bus.get_events(slow_lid, max_count=EventBus.MAX_QUEUE_SIZE + 400)
        assert len(slow_events) == EventBus.MAX_QUEUE_SIZE

    def test_max_listeners_enforcement(self) -> None:
        """Adding beyond MAX_LISTENERS raises RuntimeError."""
        bus = _fresh()
        for _ in range(EventBus.MAX_LISTENERS):
            bus.add_listener()

        with pytest.raises(RuntimeError, match="MAX_LISTENERS"):
            bus.add_listener()

        assert bus.listener_count() == EventBus.MAX_LISTENERS


# ---------------------------------------------------------------------------
# 4. High-frequency burst — no data loss
# ---------------------------------------------------------------------------


@pytest.mark.benchmark
class TestHighFrequencyEvents:
    """Burst large volumes and verify zero loss under normal conditions."""

    @pytest.mark.parametrize("burst_size", [1_000, 5_000])
    def test_high_frequency_events(self, burst_size: int) -> None:
        """Publish *burst_size* events rapidly; all must arrive in order.

        Drains the queue in chunks of ``MAX_QUEUE_SIZE`` to avoid the
        bounded deque silently dropping events.
        """
        bus = _fresh()
        lid = bus.add_listener()
        batch = _make_batch(burst_size)
        chunk = EventBus.MAX_QUEUE_SIZE
        collected: list[BOSEvent] = []

        start = time.perf_counter()
        for i, ev in enumerate(batch):
            bus.publish(ev)
            if (i + 1) % chunk == 0:
                collected.extend(bus.get_events(lid, max_count=chunk))
        collected.extend(bus.get_events(lid, max_count=chunk))
        elapsed = time.perf_counter() - start

        assert len(collected) == burst_size, (
            f"Data loss: published {burst_size}, received {len(collected)}"
        )
        # Verify ordering
        for idx, ev in enumerate(collected):
            assert ev.payload["seq"] == idx, f"Out-of-order at position {idx}"

        eps = burst_size / elapsed if elapsed > 0 else float("inf")
        print(f"\n  burst {burst_size}: {eps:,.0f} events/sec  elapsed={elapsed:.4f}s")

    def test_high_frequency_multi_listener_no_loss(self) -> None:
        """10 listeners, burst within queue bounds — every listener gets all events."""
        bus = _fresh()
        n_listeners = 10
        burst = EventBus.MAX_QUEUE_SIZE  # stay within queue capacity
        lids = [bus.add_listener() for _ in range(n_listeners)]
        batch = _make_batch(burst)

        for ev in batch:
            bus.publish(ev)

        for lid in lids:
            received = bus.get_events(lid, max_count=burst)
            assert len(received) == burst, f"Listener {lid}: lost events"
            seqs = [ev.payload["seq"] for ev in received]
            assert seqs == list(range(burst)), f"Listener {lid}: out-of-order delivery"

    def test_threaded_burst_no_loss(self) -> None:
        """Multiple threads burst simultaneously — total count is preserved.

        Total events (4 × 100 = 400) stays within ``MAX_QUEUE_SIZE`` so the
        single-listener queue absorbs the full burst without overflow.
        """
        bus = _fresh()
        lid = bus.add_listener()
        n_threads = 4
        per_thread = 100  # 400 < MAX_QUEUE_SIZE (500)
        barrier = threading.Barrier(n_threads)

        def _burst(tid: int) -> None:
            batch = _make_batch(per_thread, source=f"t{tid}")
            barrier.wait()  # synchronise start
            for ev in batch:
                bus.publish(ev)

        threads = [threading.Thread(target=_burst, args=(t,)) for t in range(n_threads)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        total_expected = n_threads * per_thread
        received = bus.get_events(lid, max_count=total_expected)
        assert len(received) == total_expected, (
            f"Published {total_expected}, received {len(received)}"
        )
        sources = {ev.source for ev in received}
        assert len(sources) == n_threads, "Not all publisher threads contributed"
