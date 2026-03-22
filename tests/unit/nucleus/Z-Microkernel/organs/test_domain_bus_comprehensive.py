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
# Test Domain Bus Comprehensive ≡ Test
# 内涵 ≝ {Test, Domain, Bus, Comprehensive}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestDomainBusComprehensive)}
# 功能 ⊢ {Test_Domain, Domain_Bus, Bus_Init}
# =============================================================================

"""
Comprehensive tests for DomainBus — inter-domain publish/subscribe and request/response.

Covers:
  - Publish → subscriber receives event
  - Wildcard domain subscription behaviour
  - Request/response with threading.Event synchronisation
  - Request timeout handling
  - Broadcasting to multiple domains
  - Event history / consume pattern
  - Concurrent publish thread safety
  - Filter-based subscriptions
  - Unsubscribe stops delivery
  - Multiple subscribers all receive the same event
  - handle_response completes pending future
  - Stats accuracy
"""

import asyncio
import threading

import pytest

from nucleus.Z_Microkernel.organs.domain.domain_bus import (
    DomainBus,
    Event,
    EventType,
    Response,
)

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def bus():
    """Fresh DomainBus; shutdown after test."""
    b = DomainBus(max_workers=5, default_timeout=5.0)
    yield b
    b.shutdown()


# ---------------------------------------------------------------------------
# 1. Publish → subscriber receives event
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_publish_subscriber_receives_event(bus):
    received: list[Event] = []

    def handler(event: Event):
        received.append(event)

    bus.subscribe("orders", handler)
    event = Event(
        source_domain="checkout", event_type=EventType.DOMAIN_EVENT, payload={"order_id": "O-1"}
    )
    await bus.publish("orders", event)

    assert len(received) == 1
    assert received[0].payload["order_id"] == "O-1"
    assert received[0].target_domain == "orders"


# ---------------------------------------------------------------------------
# 2. Wildcard domain — subscribing to "*" receives only "*" events
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_subscribe_wildcard_domain_only_receives_star_events(bus):
    """A subscription to domain '*' receives only events published to '*'."""
    star_received: list[Event] = []
    orders_received: list[Event] = []

    bus.subscribe("*", lambda e: star_received.append(e))
    bus.subscribe("orders", lambda e: orders_received.append(e))

    star_event = Event(source_domain="sys", payload={"all": True})
    orders_event = Event(source_domain="checkout", payload={"order": 1})

    await bus.publish("*", star_event)
    await bus.publish("orders", orders_event)

    assert len(star_received) == 1
    assert len(orders_received) == 1
    # Star subscription must NOT have received the orders event
    assert star_received[0].payload.get("all") is True


# ---------------------------------------------------------------------------
# 3. Request/response — handler resolves future
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_request_response_handler_resolves(bus):
    """Subscriber calls handle_response and request() returns the response."""

    def handler(event: Event):
        request_id = event.payload.get("request_id")
        resp = Response(success=True, data={"result": 42}, request_id=request_id)
        bus.handle_response(request_id, resp)

    bus.subscribe("calculator", handler)
    response = await bus.request("calculator", "add", {"a": 1, "b": 1}, timeout=2.0)

    assert response.success is True
    assert response.data["result"] == 42


# ---------------------------------------------------------------------------
# 4. Request timeout raises / returns timeout response
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_request_timeout_returns_error_response(bus):
    """No subscriber responds → request should timeout."""
    # No subscriber registered for "ghost-domain"
    response = await bus.request("ghost-domain", "ping", {}, timeout=0.1)

    assert response.success is False
    assert response.status_code == 504
    assert "timeout" in response.error.lower()


# ---------------------------------------------------------------------------
# 5. Publish broadcasts to multiple subscribers of same domain
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_publish_broadcasts_to_all_subscribers(bus):
    received_a: list[Event] = []
    received_b: list[Event] = []
    received_c: list[Event] = []

    bus.subscribe("notifications", lambda e: received_a.append(e))
    bus.subscribe("notifications", lambda e: received_b.append(e))
    bus.subscribe("notifications", lambda e: received_c.append(e))

    event = Event(source_domain="billing", payload={"msg": "invoice_ready"})
    await bus.publish("notifications", event)

    assert len(received_a) == 1
    assert len(received_b) == 1
    assert len(received_c) == 1


# ---------------------------------------------------------------------------
# 6. Consume / event history
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_event_history_records_published_events(bus):
    event1 = Event(source_domain="svc-A", payload={"i": 1})
    event2 = Event(source_domain="svc-B", payload={"i": 2})

    await bus.publish("logs", event1)
    await bus.publish("logs", event2)

    history = bus.get_event_history(domain="logs")
    assert len(history) == 2


@pytest.mark.asyncio
async def test_event_history_filter_by_domain(bus):
    await bus.publish("alpha", Event(source_domain="x", payload={}))
    await bus.publish("beta", Event(source_domain="y", payload={}))
    await bus.publish("alpha", Event(source_domain="z", payload={}))

    alpha_history = bus.get_event_history(domain="alpha")
    assert len(alpha_history) == 2

    beta_history = bus.get_event_history(domain="beta")
    assert len(beta_history) == 1


# ---------------------------------------------------------------------------
# 7. Concurrent publish thread safety
# ---------------------------------------------------------------------------


def test_concurrent_publish_thread_safety(bus):
    """Multiple threads publish simultaneously without corruption."""
    errors: list[Exception] = []
    publish_count = 20

    def publish_sync(i: int):
        try:
            loop = asyncio.new_event_loop()
            event = Event(source_domain=f"svc-{i}", payload={"seq": i})
            loop.run_until_complete(bus.publish("stream", event))
            loop.close()
        except Exception as exc:  # noqa: BLE001
            errors.append(exc)

    threads = [threading.Thread(target=publish_sync, args=(i,)) for i in range(publish_count)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    assert errors == [], f"Thread safety errors: {errors}"
    # All events should be recorded
    history = bus.get_event_history(domain="stream", limit=50)
    assert len(history) == publish_count


# ---------------------------------------------------------------------------
# 8. Unsubscribe stops event delivery
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_unsubscribe_stops_delivery(bus):
    received: list[Event] = []

    sub = bus.subscribe("queue", lambda e: received.append(e))
    await bus.publish("queue", Event(source_domain="p", payload={"n": 1}))
    assert len(received) == 1

    bus.unsubscribe(sub)
    await bus.publish("queue", Event(source_domain="p", payload={"n": 2}))
    assert len(received) == 1  # second event not delivered


# ---------------------------------------------------------------------------
# 9. Event filter — handler only called for matching EventType
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_event_filter_type_filtering(bus):
    commands: list[Event] = []
    queries: list[Event] = []

    bus.subscribe("svc", lambda e: commands.append(e), event_filter=EventType.COMMAND)
    bus.subscribe("svc", lambda e: queries.append(e), event_filter=EventType.QUERY)

    cmd = Event(source_domain="c", event_type=EventType.COMMAND, payload={})
    qry = Event(source_domain="q", event_type=EventType.QUERY, payload={})

    await bus.publish("svc", cmd)
    await bus.publish("svc", qry)

    assert len(commands) == 1
    assert len(queries) == 1
    # COMMAND event should NOT appear in queries list
    assert commands[0].event_type == EventType.COMMAND
    assert queries[0].event_type == EventType.QUERY


# ---------------------------------------------------------------------------
# 10. Async handler invocation
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_async_handler_is_invoked(bus):
    received: list[str] = []

    async def async_handler(event: Event):
        received.append(event.payload.get("tag"))

    bus.subscribe("async-domain", async_handler)
    await bus.publish("async-domain", Event(source_domain="x", payload={"tag": "hello"}))

    assert received == ["hello"]


# ---------------------------------------------------------------------------
# 11. handle_response only affects the matching request
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_handle_response_does_not_affect_other_futures(bus):
    """Calling handle_response with an unknown ID is a no-op."""
    # Should not raise
    bus.handle_response("non-existent-id", Response(success=True, data="noop"))
    # Bus should still be running fine
    assert bus.is_running() is True


# ---------------------------------------------------------------------------
# 12. Stats accuracy
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_stats_reflect_subscriptions(bus):
    bus.register_domain("d1")
    bus.register_domain("d2")
    bus.subscribe("d1", lambda e: None)
    bus.subscribe("d1", lambda e: None)
    bus.subscribe("d2", lambda e: None)

    stats = bus.get_stats()
    assert stats["registered_domains"] >= 2
    assert stats["total_subscriptions"] >= 3
