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
# Test Federation Router ≡ Test
# 内涵 ≝ {Test, Federation, Router}
# 外延 ≝ {e | e ∈ D-Gateway ∧ implements(e, TestFederationRouter)}
# 功能 ⊢ {Test_Federation, Federation_Router, Router_Init}
# =============================================================================

"""
Comprehensive tests for FederationRouter — HTTP-based cross-node routing with circuit breaker.

Covers:
  - Node registration and discovery
  - Circuit breaker: opens after N failures, blocks, resets after timeout, resets on success
  - Routing to healthy/unhealthy nodes
  - Concurrent routing thread safety
  - Health check endpoint behaviour
  - Serialisation helper
"""

import asyncio
import importlib.util
import time
from importlib import import_module
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

import pytest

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

ensure_project_root_on_sys_path()

from organs.D_Gateway.organs.federation_router import (
    FederationRouter,
    _CircuitBreaker,
)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_mock_http(status: str = "ok", json_return: dict | None = None):
    """Return an async HTTP client double."""
    response_data = json_return or {"status": status}

    mock_resp = MagicMock()
    mock_resp.json.return_value = response_data

    client = MagicMock()
    client.post = AsyncMock(return_value=mock_resp)
    client.get = AsyncMock(return_value=mock_resp)
    return client


# ---------------------------------------------------------------------------
# 1. Node registration and discovery
# ---------------------------------------------------------------------------


class TestNodeRegistration:
    def test_register_single_node(self):
        router = FederationRouter()
        router.register_node("node-A", "http://a:8080", ["nlp"])
        nodes = router.list_nodes()
        assert len(nodes) == 1
        assert nodes[0].node_id == "node-A"
        assert nodes[0].endpoint == "http://a:8080"
        assert "nlp" in nodes[0].capabilities

    def test_register_multiple_nodes(self):
        router = FederationRouter()
        router.register_node("node-A", "http://a:8080", ["nlp"])
        router.register_node("node-B", "http://b:8080", ["vision"])
        router.register_node("node-C", "http://c:8080", ["code"])
        assert len(router.list_nodes()) == 3

    def test_register_updates_existing_node(self):
        """Re-registering the same node_id updates the endpoint."""
        router = FederationRouter()
        router.register_node("node-A", "http://old:8080", ["nlp"])
        router.register_node("node-A", "http://new:9090", ["nlp", "vision"])
        nodes = router.list_nodes()
        assert len(nodes) == 1
        assert nodes[0].endpoint == "http://new:9090"
        assert "vision" in nodes[0].capabilities

    def test_unregister_node_removes_it(self):
        router = FederationRouter()
        router.register_node("node-X", "http://x:8080")
        removed = router.unregister_node("node-X")
        assert removed is True
        assert len(router.list_nodes()) == 0

    def test_unregister_unknown_node_returns_false(self):
        router = FederationRouter()
        assert router.unregister_node("ghost") is False

    def test_endpoint_trailing_slash_stripped(self):
        """Endpoints stored without trailing slash."""
        router = FederationRouter()
        router.register_node("node-A", "http://a:8080/")
        assert router.list_nodes()[0].endpoint == "http://a:8080"


# ---------------------------------------------------------------------------
# 2. Circuit-breaker unit tests (_CircuitBreaker)
# ---------------------------------------------------------------------------


class TestCircuitBreaker:
    def test_new_breaker_can_execute(self):
        cb = _CircuitBreaker()
        assert cb.can_execute() is True

    def test_opens_after_failure_threshold(self):
        cb = _CircuitBreaker()
        for _ in range(cb.FAILURE_THRESHOLD):
            cb.record_failure()
        assert cb.can_execute() is False

    def test_open_duration_blocks_execution(self):
        cb = _CircuitBreaker(OPEN_DURATION_S=60.0)
        for _ in range(cb.FAILURE_THRESHOLD):
            cb.record_failure()
        # Well within the 60s open window
        assert cb.can_execute() is False

    def test_resets_after_open_duration(self):
        cb = _CircuitBreaker(OPEN_DURATION_S=0.0)
        for _ in range(cb.FAILURE_THRESHOLD):
            cb.record_failure()
        # open_until is in the past → should allow execution again
        time.sleep(0.01)
        assert cb.can_execute() is True

    def test_record_success_resets_failure_count(self):
        cb = _CircuitBreaker()
        cb.record_failure()
        cb.record_failure()
        cb.record_success()
        assert cb.failure_count == 0
        assert cb.open_until == 0.0
        assert cb.can_execute() is True

    def test_partial_failures_below_threshold_still_allows(self):
        cb = _CircuitBreaker()
        for _ in range(cb.FAILURE_THRESHOLD - 1):
            cb.record_failure()
        assert cb.can_execute() is True


# ---------------------------------------------------------------------------
# 3. Routing tests
# ---------------------------------------------------------------------------


class TestRouting:
    @pytest.mark.asyncio
    async def test_route_to_healthy_node_returns_receipt(self):
        http = _make_mock_http(json_return={"status": "accepted", "envelope_id": "e-001"})
        router = FederationRouter(http_client=http)
        router.register_node("node-A", "http://a:8080")
        result = await router.route_to_node("node-A", {"type": "TASK", "id": "e-001"})
        assert result["status"] == "accepted"
        http.post.assert_awaited_once()

    @pytest.mark.asyncio
    async def test_route_to_unknown_node_returns_error(self):
        router = FederationRouter()
        result = await router.route_to_node("ghost", {"id": "e-002"})
        assert result["status"] == "error"
        assert "Unknown node" in result["error"]

    @pytest.mark.asyncio
    async def test_route_skips_open_circuit_breaker(self):
        """Node with open circuit breaker returns error without HTTP call."""
        http = _make_mock_http()
        router = FederationRouter(http_client=http)
        router.register_node("node-A", "http://a:8080")
        # Force open
        cb = router._breakers["node-A"]
        for _ in range(cb.FAILURE_THRESHOLD):
            cb.record_failure()

        result = await router.route_to_node("node-A", {})
        assert result["status"] == "error"
        assert "Circuit breaker OPEN" in result["error"]
        http.post.assert_not_awaited()

    @pytest.mark.asyncio
    async def test_failed_route_increments_breaker(self):
        http = MagicMock()
        http.post = AsyncMock(side_effect=ConnectionError("refused"))
        router = FederationRouter(http_client=http)
        router.register_node("node-A", "http://a:8080")

        for _ in range(5):
            await router.route_to_node("node-A", {})

        # After 5 consecutive failures circuit should be open
        cb = router._breakers["node-A"]
        assert cb.can_execute() is False

    @pytest.mark.asyncio
    async def test_successful_route_resets_breaker_failure_count(self):
        http = _make_mock_http(json_return={"status": "ok"})
        router = FederationRouter(http_client=http)
        router.register_node("node-A", "http://a:8080")
        # Simulate 2 prior failures
        router._breakers["node-A"].record_failure()
        router._breakers["node-A"].record_failure()

        await router.route_to_node("node-A", {})
        assert router._breakers["node-A"].failure_count == 0


# ---------------------------------------------------------------------------
# 4. Health-check
# ---------------------------------------------------------------------------


class TestHealthCheck:
    @pytest.mark.asyncio
    async def test_health_check_returns_true_on_200(self):
        http = _make_mock_http(json_return={"status": "healthy"})
        router = FederationRouter(http_client=http)
        router.register_node("node-A", "http://a:8080")
        assert await router.health_check("node-A") is True
        http.get.assert_awaited_once_with("http://a:8080/health", timeout=router._timeout)

    @pytest.mark.asyncio
    async def test_health_check_returns_false_for_unknown_node(self):
        router = FederationRouter()
        assert await router.health_check("ghost") is False

    @pytest.mark.asyncio
    async def test_health_check_returns_false_on_connection_error(self):
        http = MagicMock()
        http.get = AsyncMock(side_effect=OSError("timeout"))
        router = FederationRouter(http_client=http)
        router.register_node("node-A", "http://a:8080")
        assert await router.health_check("node-A") is False


# ---------------------------------------------------------------------------
# 5. Serialisation helper
# ---------------------------------------------------------------------------


class TestSerialise:
    def test_serialise_dict_passthrough(self):
        payload = {"id": "e1", "type": "TASK"}
        result = FederationRouter._serialise(payload)
        assert result == payload

    def test_serialise_object_with_public_attrs(self):
        class Env:
            def __init__(self):
                self.id = "e1"
                self.type = "TASK"
                self._private = "hidden"

        result = FederationRouter._serialise(Env())
        assert result["id"] == "e1"
        assert result["type"] == "TASK"
        assert "_private" not in result

    def test_serialise_other_falls_back_to_str(self):
        # Primitives are now wrapped as {"value": <original>} (typed, not stringified).
        result = FederationRouter._serialise(42)
        assert result == {"value": 42}

    def test_serialise_primitive_str(self):
        assert FederationRouter._serialise("hello") == {"value": "hello"}

    def test_serialise_unknown_type_raises(self):
        import pytest

        class _Opaque:
            pass  # no __dict__-equivalent relevant here

        # The _Opaque class *has* __dict__, so it will take the __dict__ branch.
        # Use a truly opaque object via __slots__ to exercise the TypeError branch.
        class _Slotted:
            __slots__ = ()

        with pytest.raises(TypeError, match="cannot serialise"):
            FederationRouter._serialise(_Slotted())


# ---------------------------------------------------------------------------
# 6. Concurrent routing thread safety
# ---------------------------------------------------------------------------


class TestConcurrentRouting:
    def test_concurrent_register_unregister_no_race(self):
        """Hammer registration concurrently without crashing."""
        import threading

        router = FederationRouter()
        errors = []

        def worker(i):
            try:
                node_id = f"node-{i}"
                router.register_node(node_id, f"http://h{i}:8080")
                router.list_nodes()
                router.unregister_node(node_id)
            except Exception as exc:  # noqa: BLE001
                errors.append(exc)

        threads = [threading.Thread(target=worker, args=(i,)) for i in range(30)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        assert errors == [], f"Thread-safety errors: {errors}"

    @pytest.mark.asyncio
    async def test_concurrent_routing_multiple_nodes(self):
        """Concurrently route to multiple nodes; all succeed."""
        http = _make_mock_http(json_return={"status": "accepted"})
        router = FederationRouter(http_client=http)
        for i in range(5):
            router.register_node(f"node-{i}", f"http://h{i}:8080")

        tasks = [router.route_to_node(f"node-{i}", {"id": f"e-{i}"}) for i in range(5)]
        results = await asyncio.gather(*tasks)
        assert all(r["status"] == "accepted" for r in results)


# ---------------------------------------------------------------------------
# 7. router_health_check method
# ---------------------------------------------------------------------------


class TestRouterHealthCheck:
    def test_health_check_healthy_no_nodes(self):
        """Empty router returns healthy status."""
        router = FederationRouter()
        result = router.router_health_check()
        assert result["status"] == "healthy"
        assert result["nodes_registered"] == 0
        assert result["circuit_breakers"] == {}
        assert result["redis_available"] is None

    def test_health_check_healthy_with_closed_breaker(self):
        """Router with a closed circuit breaker returns healthy."""
        router = FederationRouter()
        router.register_node("node-a", "http://host:8080")
        result = router.router_health_check()
        assert result["status"] == "healthy"
        assert result["circuit_breakers"]["node-a"] == "closed"

    def test_health_check_degraded_when_breaker_open(self):
        """Router with an open circuit breaker returns degraded."""
        router = FederationRouter()
        router.register_node("node-b", "http://host:8080")
        # Trip the breaker
        cb = router._breakers["node-b"]
        cb.open_until = time.monotonic() + 30.0
        result = router.router_health_check()
        assert result["status"] == "degraded"
        assert result["circuit_breakers"]["node-b"] == "open"

    def test_health_check_half_open_state(self):
        """Breaker whose open_until has passed shows as half-open."""
        router = FederationRouter()
        router.register_node("node-c", "http://host:8080")
        cb = router._breakers["node-c"]
        cb.open_until = time.monotonic() - 1.0  # already expired
        result = router.router_health_check()
        assert result["circuit_breakers"]["node-c"] == "half-open"

    def test_health_check_redis_available_true(self):
        """When message_queue.is_available is True, redis_available is True."""
        router = FederationRouter()
        mq = MagicMock()
        mq.is_available = True
        router._message_queue = mq
        result = router.router_health_check()
        assert result["redis_available"] is True

    def test_health_check_redis_available_false(self):
        """When message_queue.is_available is False, redis_available is False."""
        router = FederationRouter()
        mq = MagicMock()
        mq.is_available = False
        router._message_queue = mq
        result = router.router_health_check()
        assert result["redis_available"] is False
