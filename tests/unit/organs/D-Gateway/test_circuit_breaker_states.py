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
# Test Circuit Breaker States ≡ Test
# 内涵 ≝ {Test, Circuit, Breaker, States}
# 外延 ≝ {e | e ∈ D-Gateway ∧ implements(e, TestCircuitBreakerStates)}
# 功能 ⊢ {Test_Circuit, Circuit_Breaker, Breaker_Init}
# =============================================================================

"""
---
module: D-Gateway
layer: L2-Gateway
contract: CircuitBreakerStates
version: 1.0.0
---
Comprehensive state-transition tests for the _CircuitBreaker class used by
FederationRouter — covers CLOSED → OPEN → HALF-OPEN → CLOSED cycle, thread
safety, and FederationRouter integration with an open circuit.
"""

import threading
import time
from unittest.mock import AsyncMock, MagicMock

import pytest

from organs.D_Gateway.organs.federation_router import (
    FederationRouter,
    _CircuitBreaker,
)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_mock_http(status: str = "ok", json_return: dict | None = None):
    response_data = json_return or {"status": status}
    mock_resp = MagicMock()
    mock_resp.json.return_value = response_data
    client = MagicMock()
    client.post = AsyncMock(return_value=mock_resp)
    client.get = AsyncMock(return_value=mock_resp)
    return client


def _open_breaker(cb: _CircuitBreaker, *, threshold: int | None = None) -> None:
    """Trip the circuit breaker by recording enough failures."""
    n = threshold if threshold is not None else cb.FAILURE_THRESHOLD
    for _ in range(n):
        cb.record_failure()


# ---------------------------------------------------------------------------
# 1. Initial state — CLOSED
# ---------------------------------------------------------------------------


def test_circuit_breaker_starts_closed():
    """A new _CircuitBreaker starts in CLOSED state: can_execute() is True."""
    cb = _CircuitBreaker()
    assert cb.can_execute() is True


def test_circuit_breaker_starts_with_zero_failures():
    cb = _CircuitBreaker()
    assert cb.failure_count == 0


# ---------------------------------------------------------------------------
# 2. CLOSED → OPEN transition
# ---------------------------------------------------------------------------


def test_circuit_breaker_opens_after_threshold_failures():
    """After FAILURE_THRESHOLD failures, can_execute() returns False (OPEN)."""
    cb = _CircuitBreaker()
    # One fewer than threshold — still closed
    for _ in range(cb.FAILURE_THRESHOLD - 1):
        cb.record_failure()
    assert cb.can_execute() is True  # Still CLOSED

    cb.record_failure()  # hits threshold
    assert cb.can_execute() is False  # Now OPEN


def test_circuit_breaker_open_blocks_all_calls():
    """While OPEN, every call to can_execute() returns False."""
    cb = _CircuitBreaker()
    _open_breaker(cb)
    for _ in range(10):
        assert cb.can_execute() is False


def test_record_failure_increments_failure_count():
    cb = _CircuitBreaker()
    cb.record_failure()
    assert cb.failure_count == 1
    cb.record_failure()
    assert cb.failure_count == 2


def test_record_failure_sets_open_until_when_threshold_reached():
    cb = _CircuitBreaker()
    before = time.monotonic()
    _open_breaker(cb)
    # open_until should be ≈ now + OPEN_DURATION_S
    assert cb.open_until > before
    assert cb.open_until >= before + cb.OPEN_DURATION_S - 0.1


# ---------------------------------------------------------------------------
# 3. OPEN → HALF-OPEN transition
# ---------------------------------------------------------------------------


def test_circuit_breaker_enters_half_open_after_timeout():
    """After open_until expires, the next can_execute() returns True (HALF-OPEN probe)."""
    cb = _CircuitBreaker()
    _open_breaker(cb)
    # Simulate time passing beyond the open window
    cb.open_until = time.monotonic() - 1.0  # already expired
    assert cb.can_execute() is True  # HALF-OPEN probe allowed


def test_circuit_breaker_half_open_only_one_probe():
    """Only one probe is allowed in HALF-OPEN; subsequent calls return False."""
    cb = _CircuitBreaker()
    _open_breaker(cb)
    cb.open_until = time.monotonic() - 1.0

    first = cb.can_execute()  # probe allowed
    second = cb.can_execute()  # already probing
    assert first is True
    assert second is False


# ---------------------------------------------------------------------------
# 4. HALF-OPEN → CLOSED (success)
# ---------------------------------------------------------------------------


def test_circuit_breaker_half_open_success_closes():
    """A successful call in HALF-OPEN resets the breaker to CLOSED."""
    cb = _CircuitBreaker()
    _open_breaker(cb)
    cb.open_until = time.monotonic() - 1.0
    cb.can_execute()  # enter HALF-OPEN probe
    cb.record_success()

    assert cb.failure_count == 0
    assert cb.open_until == 0.0
    assert cb.can_execute() is True  # CLOSED again


def test_record_success_resets_failure_count():
    cb = _CircuitBreaker()
    cb.record_failure()
    cb.record_failure()
    cb.record_success()
    assert cb.failure_count == 0


# ---------------------------------------------------------------------------
# 5. HALF-OPEN → OPEN (failure)
# ---------------------------------------------------------------------------


def test_circuit_breaker_half_open_failure_reopens():
    """A failed probe in HALF-OPEN trips the breaker back to OPEN."""
    cb = _CircuitBreaker(FAILURE_THRESHOLD=1)  # trip immediately
    _open_breaker(cb, threshold=1)
    cb.open_until = time.monotonic() - 1.0  # expired → HALF-OPEN
    cb.can_execute()  # take the probe
    cb.record_failure()  # fail the probe

    # Should be OPEN again
    # open_until re-set in the future
    assert cb.open_until > time.monotonic() - 0.1


# ---------------------------------------------------------------------------
# 6. Thread safety
# ---------------------------------------------------------------------------


def test_circuit_breaker_concurrent_failures_no_corruption():
    """Multiple threads recording failures concurrently do not corrupt state."""
    cb = _CircuitBreaker(FAILURE_THRESHOLD=20)

    def _fail_many():
        for _ in range(100):
            cb.record_failure()

    threads = [threading.Thread(target=_fail_many) for _ in range(10)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    # After 1000 total failures, circuit must be OPEN
    assert cb.can_execute() is False


# ---------------------------------------------------------------------------
# 7. FederationRouter integration
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_federation_router_open_circuit_returns_error_immediately():
    """route_to_node with OPEN circuit returns error dict without HTTP call."""
    http = _make_mock_http()
    router = FederationRouter(http_client=http)
    router.register_node("node1", "http://10.0.0.1:8080")

    # Trip the circuit breaker
    cb = router._breakers["node1"]
    _open_breaker(cb)

    result = await router.route_to_node("node1", {"msg": "hello"})

    assert result["status"] == "error"
    assert "circuit" in result["error"].lower() or "node1" in result["error"]
    # HTTP client was NOT called
    http.post.assert_not_called()


@pytest.mark.asyncio
async def test_federation_router_unknown_node_returns_error():
    """route_to_node with unknown node_id returns error dict."""
    router = FederationRouter()
    result = await router.route_to_node("ghost_node", {"payload": "data"})
    assert result["status"] == "error"
    assert "ghost_node" in result["error"]


@pytest.mark.asyncio
async def test_federation_router_multiple_nodes_independent_circuits():
    """One OPEN circuit does not block routing to another node."""
    http = _make_mock_http(status="ok", json_return={"status": "ok"})
    router = FederationRouter(http_client=http)
    router.register_node("nodeA", "http://10.0.0.1:8080")
    router.register_node("nodeB", "http://10.0.0.2:8080")

    # Open circuit for nodeA only
    cb_a = router._breakers["nodeA"]
    _open_breaker(cb_a)

    result_a = await router.route_to_node("nodeA", {"test": 1})
    result_b = await router.route_to_node("nodeB", {"test": 1})

    assert result_a["status"] == "error"  # blocked
    assert result_b["status"] == "ok"  # allowed


@pytest.mark.asyncio
async def test_federation_router_records_failure_on_connection_error():
    """ConnectionError during routing increments the breaker failure count."""
    http = MagicMock()
    http.post = AsyncMock(side_effect=OSError("connection refused"))
    router = FederationRouter(http_client=http, max_retries=1)
    router.register_node("nodeX", "http://10.0.0.99:9999")
    cb = router._breakers["nodeX"]

    await router.route_to_node("nodeX", {})
    assert cb.failure_count == 1


@pytest.mark.asyncio
async def test_federation_router_records_success_resets_breaker():
    """Successful routing resets the breaker failure count to 0."""
    http = _make_mock_http(status="ok")
    router = FederationRouter(http_client=http)
    router.register_node("nodeY", "http://10.0.0.2:8080")
    cb = router._breakers["nodeY"]

    # Accumulate some failures (not enough to trip)
    cb.failure_count = 3

    await router.route_to_node("nodeY", {"data": "x"})
    assert cb.failure_count == 0
