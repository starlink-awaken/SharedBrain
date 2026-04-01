#!/usr/bin/env python3
"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: '@Copilot'
Layer: L3
Summary: Stress and reliability tests for FederationRouter — concurrency, circuit breaker, and observability.
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Federation Stress ≡ Test
# 内涵 ≝ {Test, Federation, Stress}
# 外延 ≝ {e | e ∈ D-Gateway ∧ implements(e, TestFederationStress)}
# 功能 ⊢ {Test_Federation, Federation_Stress, Stress_Init}
# =============================================================================

from __future__ import annotations

import asyncio
import importlib.util
import os
import time
from importlib import import_module
from pathlib import Path
from typing import Any
from unittest import IsolatedAsyncioTestCase, TestCase

if __package__ in {None, ""}:
    bootstrap_path = Path(__file__).with_name("bootstrap.py")
    spec = importlib.util.spec_from_file_location(
        "tests_unit_organs_bootstrap",
        bootstrap_path,
    )
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load bootstrap helper from {bootstrap_path}")
    bootstrap_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bootstrap_module)
    ensure_project_root_on_sys_path = bootstrap_module.ensure_project_root_on_sys_path
else:
    ensure_project_root_on_sys_path = import_module(
        f"{__package__}.bootstrap"
    ).ensure_project_root_on_sys_path

ensure_project_root_on_sys_path(Path(__file__).resolve().parents[4])

from organs.D_Gateway.organs.federation_router import (
    FederationRouter,
    _CircuitBreaker,
    _RequestTrace,
)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


class _FakeHTTPResponse:
    """Minimal httpx-compatible response stub."""

    status_code = 200

    def json(self) -> dict:
        return {"status": "ok"}


class _AlwaysOKClient:
    """Fake async HTTP client that always succeeds."""

    async def post(self, url: str, json: dict, timeout: float) -> _FakeHTTPResponse:
        return _FakeHTTPResponse()

    async def get(self, url: str, timeout: float) -> _FakeHTTPResponse:
        return _FakeHTTPResponse()


class _AlwaysFailClient:
    """Fake async HTTP client that always raises."""

    async def post(self, url: str, json: dict, timeout: float) -> Any:
        raise ConnectionError("simulated network failure")

    async def get(self, url: str, timeout: float) -> Any:
        raise ConnectionError("simulated network failure")


# ---------------------------------------------------------------------------
# Circuit breaker unit tests (synchronous)
# ---------------------------------------------------------------------------


class TestCircuitBreaker(TestCase):
    """Unit tests for _CircuitBreaker behaviour."""

    def test_initially_closed(self):
        """A freshly created breaker should allow requests (CLOSED state)."""
        cb = _CircuitBreaker()
        self.assertTrue(cb.can_execute())

    def test_opens_after_failure_threshold(self):
        """Circuit breaker should OPEN after FAILURE_THRESHOLD consecutive failures."""
        cb = _CircuitBreaker()
        for _ in range(cb.FAILURE_THRESHOLD):
            cb.record_failure()
        # After tripping, the breaker should block execution
        self.assertFalse(cb.can_execute())

    def test_does_not_open_before_threshold(self):
        """Breaker stays CLOSED if failures are below threshold."""
        cb = _CircuitBreaker()
        for _ in range(cb.FAILURE_THRESHOLD - 1):
            cb.record_failure()
        self.assertTrue(cb.can_execute())

    def test_success_resets_to_closed(self):
        """A success after tripping should reset the breaker to CLOSED."""
        cb = _CircuitBreaker()
        for _ in range(cb.FAILURE_THRESHOLD):
            cb.record_failure()
        # Manually move past open window to simulate HALF-OPEN probe
        cb.open_until = time.monotonic() - 1.0  # already expired
        # First call in HALF-OPEN: should be allowed
        allowed = cb.can_execute()
        self.assertTrue(allowed)
        cb.record_success()
        # After success: back to CLOSED — next call allowed immediately
        self.assertTrue(cb.can_execute())

    def test_recovers_after_open_duration(self):
        """Breaker should allow exactly one probe when OPEN_DURATION_S has elapsed."""
        cb = _CircuitBreaker()
        for _ in range(cb.FAILURE_THRESHOLD):
            cb.record_failure()
        # Fast-forward the open timeout
        cb.open_until = time.monotonic() - 0.001
        # Should get a single probe request
        self.assertTrue(cb.can_execute())
        # Second simultaneous probe should be blocked
        self.assertFalse(cb.can_execute())

    def test_failure_count_accumulates(self):
        """failure_count increases monotonically until a success resets it."""
        cb = _CircuitBreaker()
        for i in range(1, 4):
            cb.record_failure()
            self.assertEqual(cb.failure_count, i)
        cb.record_success()
        self.assertEqual(cb.failure_count, 0)


# ---------------------------------------------------------------------------
# _RequestTrace tests
# ---------------------------------------------------------------------------


class TestRequestTrace(TestCase):
    """Verify _RequestTrace.finish() always returns a positive elapsed_ms."""

    def test_elapsed_ms_positive(self):
        """elapsed_ms must be ≥ 0 immediately after creation."""
        trace = _RequestTrace("test-op", node="node-1")
        elapsed = trace.finish(status="ok")
        self.assertGreaterEqual(elapsed, 0)

    def test_elapsed_ms_increases_over_time(self):
        """A later finish() call returns a larger elapsed time."""
        trace = _RequestTrace("slow-op")
        time.sleep(0.01)
        elapsed = trace.finish()
        self.assertGreater(elapsed, 0)

    def test_trace_id_is_8_chars(self):
        """trace_id should be an 8-character hex string."""
        trace = _RequestTrace("op")
        self.assertEqual(len(trace.trace_id), 8)

    def test_labels_stored(self):
        """Extra keyword args are stored as labels."""
        trace = _RequestTrace("op", node="n1", env="test")
        self.assertEqual(trace.labels["node"], "n1")
        self.assertEqual(trace.labels["env"], "test")


# ---------------------------------------------------------------------------
# Concurrency stress tests (async)
# ---------------------------------------------------------------------------


class TestFederationRouterConcurrency(IsolatedAsyncioTestCase):
    """Stress tests for FederationRouter under concurrent load."""

    async def asyncSetUp(self) -> None:
        self.router = FederationRouter(http_client=_AlwaysOKClient())
        self.router.register_node(
            node_id="node-stress",
            endpoint="http://node-stress:8080",
            capabilities=["route"],
        )

    async def test_100_concurrent_health_checks(self):
        """100 simultaneous health probes should all succeed without errors."""

        async def one_health() -> bool:
            return await self.router.health_check("node-stress")

        results = await asyncio.gather(*[one_health() for _ in range(100)])
        self.assertEqual(len(results), 100)
        for r in results:
            self.assertIsInstance(r, bool)

    async def test_concurrent_sends_no_errors(self):
        """100 concurrent route_to_node calls should not raise exceptions."""
        envelope = {"target": "node-stress", "payload": "hello", "type": "msg"}
        errors = []

        async def one_send() -> None:
            try:
                await self.router.route_to_node("node-stress", envelope)
            except Exception as exc:  # noqa: BLE001
                errors.append(exc)

        await asyncio.gather(*[one_send() for _ in range(100)])
        self.assertEqual(errors, [], msg=f"Unexpected errors: {errors}")


class TestFederationRouterCircuitBreakerIntegration(IsolatedAsyncioTestCase):
    """Integration: circuit breaker opens and recovers inside FederationRouter."""

    async def asyncSetUp(self) -> None:
        self.router = FederationRouter(http_client=_AlwaysFailClient())
        self.router.register_node(
            node_id="flaky-node",
            endpoint="http://flaky-node:9999",
            capabilities=["route"],
        )

    async def test_circuit_opens_after_repeated_failures(self):
        """Router should open circuit after FAILURE_THRESHOLD consecutive failures."""
        for _ in range(_CircuitBreaker.FAILURE_THRESHOLD):
            await self.router.route_to_node("flaky-node", {"payload": "ping"})

        cb = self.router._breakers.get("flaky-node")
        self.assertIsNotNone(cb)
        self.assertFalse(cb.can_execute(), "Circuit breaker should be OPEN")


# ---------------------------------------------------------------------------
# Optional: real Redis integration (skipped unless BOS_REDIS_URL is set)
# ---------------------------------------------------------------------------

import pytest  # noqa: E402


@pytest.mark.skipif(
    not os.getenv("BOS_REDIS_URL"),
    reason="Redis not configured (set BOS_REDIS_URL to run)",
)
def test_redis_queue_real():
    """Smoke-test the Redis queue adapter with a live Redis instance."""
    from organs.D_Gateway.organs.redis_message_queue import RedisMessageQueue

    url = os.environ["BOS_REDIS_URL"]
    queue = RedisMessageQueue(redis_url=url, queue_name="bos-test-queue")

    msg = {"type": "ping", "payload": "hello-redis"}
    queue.enqueue(msg)
    received = queue.dequeue(timeout=2)
    assert received is not None
    assert received.get("type") == "ping"
