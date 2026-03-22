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
# Test Gateway Integration ≡ Test
# 内涵 ≝ {Test, Gateway, Integration}
# 外延 ≝ {e | e ∈ D-Gateway ∧ implements(e, TestGatewayIntegration)}
# 功能 ⊢ {Test_Gateway, Gateway_Integration, Integration_Init}
# =============================================================================

"""
End-to-end integration tests for M9-Gateway (Wave 9).

Covers:
  * Fix 3  — 10 cross-domain integration tests
  * Fix 4  — 3 retry-with-backoff tests
  * Fix 5  — 3 reliability tests (circuit breaker + timeout propagation)
"""

import time
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from organs.D_Gateway.organs.api_gateway import (
    APIGateway,
    APIResponse,
    APIRoute,
    HTTPMethod,
    _sanitize_path_param,
)
from organs.D_Gateway.organs.auth_models import (
    AuthenticatedUser,
    AuthenticationError,
)
from organs.D_Gateway.organs.cross_node_router import _retry_with_backoff
from organs.D_Gateway.organs.federation_router import CBState, FederationRouter, _CircuitBreaker
from organs.D_Gateway.organs.oauth2_server import OAuth2Server
from organs.D_Gateway.organs.rate_limiter import RateLimitConfig, RateLimiter
from organs.D_Gateway.organs.ws_server import (
    WebSocketConnection,
    WSServer,
)

# ---------------------------------------------------------------------------
# Shared helpers
# ---------------------------------------------------------------------------


def _make_oauth2(
    valid_user: AuthenticatedUser | None = None,
    raise_error: bool = False,
) -> MagicMock:
    srv = MagicMock(spec=OAuth2Server)
    if raise_error:
        srv.validate_token.side_effect = AuthenticationError("bad token", code="invalid_token")
    else:
        srv.validate_token.return_value = valid_user or AuthenticatedUser(
            user_id="u1",
            username="alice",
            email="alice@example.com",
            roles=["user"],
            scopes={"read", "write"},
        )
    srv.list_clients.return_value = []
    return srv


def _make_rl(allowed: bool = True) -> MagicMock:
    rl = MagicMock(spec=RateLimiter)
    rl.is_allowed.return_value = allowed
    rl._buckets = {}
    return rl


def _make_gateway(oauth2=None, rate_limiter=None, **kw) -> APIGateway:
    return APIGateway(
        oauth2_server=oauth2 or _make_oauth2(),
        rate_limiter=rate_limiter or _make_rl(),
        cors_origins=kw.get("cors_origins", ["*"]),
    )


def _rl_config() -> RateLimitConfig:
    """Return a RateLimitConfig with a per-minute limit."""
    return RateLimitConfig(requests_per_minute=100, burst=10)


# ---------------------------------------------------------------------------
# Fix 3 — 10 End-to-End Integration Tests
# ---------------------------------------------------------------------------


class TestFullRequestFlow:
    """
    Integration-1: Full request → rate_limit → auth → route → handler flow.
    Each layer is mocked independently to verify wiring.
    """

    @pytest.mark.asyncio
    async def test_full_pipeline_ok(self):
        """Authenticated request through rate-limiter and route handler returns 200."""
        gw = _make_gateway()

        async def my_handler(req):
            return APIResponse.ok({"result": "done"})

        gw.register_route(
            APIRoute(
                path="/test/full",
                methods=[HTTPMethod.GET],
                handler=my_handler,
                auth_required=True,
                rate_limit=_rl_config(),
            )
        )

        from aiohttp.test_utils import TestClient, TestServer

        client = TestClient(TestServer(gw._app))
        await client.start_server()
        try:
            resp = await client.get("/test/full", headers={"Authorization": "Bearer tok123"})
            assert resp.status == 200
            data = await resp.json()
            assert data["success"] is True
            assert data["data"]["result"] == "done"
        finally:
            await client.close()


class TestOAuth2TokenChain:
    """Integration-2: OAuth2 token → API call → response chain."""

    @pytest.mark.asyncio
    async def test_oauth2_token_accepted_end_to_end(self):
        """Valid Bearer token is validated and request reaches handler."""
        user = AuthenticatedUser(
            user_id="u42",
            username="bob",
            email="bob@example.com",
            roles=["admin"],
            scopes={"read"},
        )
        gw = _make_gateway(oauth2=_make_oauth2(valid_user=user))

        async def handler(req):
            return APIResponse.ok({"who": "bob"})

        gw.register_route(
            APIRoute(
                path="/oauth/test",
                methods=[HTTPMethod.GET],
                handler=handler,
                auth_required=True,
            )
        )

        from aiohttp.test_utils import TestClient, TestServer

        client = TestClient(TestServer(gw._app))
        await client.start_server()
        try:
            resp = await client.get("/oauth/test", headers={"Authorization": "Bearer VALID"})
            assert resp.status == 200
            body = await resp.json()
            assert body["data"]["who"] == "bob"
        finally:
            await client.close()


class TestRateLimitExceededChain:
    """Integration-3: Rate limit exceeded → 429 response chain."""

    @pytest.mark.asyncio
    async def test_rate_limited_returns_429(self):
        gw = _make_gateway(rate_limiter=_make_rl(allowed=False))

        async def handler(req):  # pragma: no cover
            return APIResponse.ok({})

        gw.register_route(
            APIRoute(
                path="/limited",
                methods=[HTTPMethod.GET],
                handler=handler,
                auth_required=False,
                rate_limit=_rl_config(),
            )
        )

        from aiohttp.test_utils import TestClient, TestServer

        client = TestClient(TestServer(gw._app))
        await client.start_server()
        try:
            resp = await client.get("/limited")
            assert resp.status == 429
            body = await resp.json()
            assert body["success"] is False
            # Error code stored in 'code' or 'error_code'
            assert (
                body.get("code") == "rate_limit_exceeded"
                or body.get("error_code") == "RATE_LIMIT_EXCEEDED"
            )
        finally:
            await client.close()


class TestFederationRouterFailover:
    """Integration-4: Federation router failover — primary down → fallback."""

    @pytest.mark.asyncio
    async def test_primary_failure_returns_error(self):
        """When primary node is unreachable, route_to_node returns error dict."""
        http = AsyncMock()
        http.post.side_effect = ConnectionError("primary down")

        router = FederationRouter(http_client=http)
        router.register_node("primary", "http://primary:9000")

        result = await router.route_to_node("primary", {"type": "ping"})

        assert result["status"] == "error"

    @pytest.mark.asyncio
    async def test_fallback_node_available_when_primary_circuit_open(self):
        """Fallback node circuit breaker remains CLOSED while primary is OPEN."""
        http = AsyncMock()
        http.post.return_value = MagicMock(
            status_code=200, **{"json.return_value": {"status": "ok"}}
        )

        router = FederationRouter(http_client=http)
        router.register_node("n1", "http://primary:9000")
        router.register_node("n2", "http://fallback:9000")

        # Force n1 circuit breaker OPEN
        router._breakers["n1"].failure_count = _CircuitBreaker.FAILURE_THRESHOLD
        router._breakers["n1"].open_until = time.monotonic() + 60
        router._breakers["n1"]._state = CBState.OPEN

        # n1 should be blocked
        result_n1 = await router.route_to_node("n1", {"type": "ping"})
        assert result_n1["status"] == "error"

        # n2 has a closed circuit — should allow execution
        assert router._breakers["n2"].can_execute() is True


class TestHealthCheckKeys:
    """Integration-5: health_check() returns all expected top-level keys."""

    def test_health_check_has_required_keys(self):
        gw = _make_gateway()
        result = gw.health_check()

        required = {"status", "version", "uptime_seconds", "routes", "metrics", "components"}
        assert required.issubset(result.keys()), f"Missing keys: {required - result.keys()}"

    def test_health_check_metrics_has_latency_percentiles(self):
        gw = _make_gateway()
        result = gw.health_check()
        metrics = result["metrics"]

        assert "latency_p50_ms" in metrics
        assert "latency_p95_ms" in metrics
        assert "request_count" in metrics
        assert "error_count" in metrics

    def test_health_check_components_present(self):
        gw = _make_gateway()
        result = gw.health_check()
        assert "oauth2_server" in result["components"]
        assert "rate_limiter" in result["components"]


class TestMetricsIncrementLifecycle:
    """Integration-6: metrics increment correctly across full request lifecycle."""

    @pytest.mark.asyncio
    async def test_ok_request_increments_total_and_ok(self):
        gw = _make_gateway()

        async def handler(req):
            return APIResponse.ok({})

        gw.register_route(
            APIRoute(
                path="/m/ok",
                methods=[HTTPMethod.GET],
                handler=handler,
                auth_required=False,
            )
        )

        from aiohttp.test_utils import TestClient, TestServer

        client = TestClient(TestServer(gw._app))
        await client.start_server()
        try:
            await client.get("/m/ok")
            assert gw.metrics["requests_total"] == 1
            assert gw.metrics["requests_ok"] == 1
            assert gw.metrics["requests_error"] == 0
        finally:
            await client.close()

    @pytest.mark.asyncio
    async def test_error_request_increments_error_counter(self):
        gw = _make_gateway()

        async def exploding_handler(req):
            raise RuntimeError("boom")

        gw.register_route(
            APIRoute(
                path="/m/err",
                methods=[HTTPMethod.GET],
                handler=exploding_handler,
                auth_required=False,
            )
        )

        from aiohttp.test_utils import TestClient, TestServer

        client = TestClient(TestServer(gw._app))
        await client.start_server()
        try:
            resp = await client.get("/m/err")
            assert resp.status == 500
            assert gw.metrics["requests_error"] == 1
        finally:
            await client.close()

    @pytest.mark.asyncio
    async def test_rate_limited_request_increments_rate_limited_counter(self):
        gw = _make_gateway(rate_limiter=_make_rl(allowed=False))

        async def handler(req):  # pragma: no cover
            return APIResponse.ok({})

        gw.register_route(
            APIRoute(
                path="/m/rl",
                methods=[HTTPMethod.GET],
                handler=handler,
                auth_required=False,
                rate_limit=_rl_config(),
            )
        )

        from aiohttp.test_utils import TestClient, TestServer

        client = TestClient(TestServer(gw._app))
        await client.start_server()
        try:
            await client.get("/m/rl")
            assert gw.metrics["requests_rate_limited"] == 1
        finally:
            await client.close()

    def test_latency_window_populated_after_requests(self):
        """_record_latency stores values; p95 > 0 after synthetic samples."""
        gw = _make_gateway()
        for ms in range(1, 101):
            gw._record_latency(float(ms))
        assert gw._percentile(95) > 0.0
        assert gw._percentile(50) > 0.0


class TestClusterKeyMissing:
    """Integration-7: Missing BOS_CLUSTER_KEY raises ValueError at startup."""

    def test_missing_cluster_key_raises(self, monkeypatch):
        monkeypatch.delenv("BOS_CLUSTER_KEY", raising=False)
        from organs.D_Gateway.organs.api_gateway import _get_cluster_key

        with pytest.raises(ValueError, match="BOS_CLUSTER_KEY"):
            _get_cluster_key()


class TestSanitizePathParam:
    """Integration-8: sanitize_path_param blocks injection characters."""

    def test_valid_param_passes(self):
        assert _sanitize_path_param("valid-param_123") == "valid-param_123"

    def test_semicolon_injection_blocked(self):
        with pytest.raises(ValueError):
            _sanitize_path_param("value;DROP TABLE users")

    def test_null_byte_blocked(self):
        with pytest.raises(ValueError):
            _sanitize_path_param("value\x00")

    def test_space_blocked(self):
        with pytest.raises(ValueError):
            _sanitize_path_param("hello world")

    def test_shell_metachar_blocked(self):
        with pytest.raises(ValueError):
            _sanitize_path_param("$(rm -rf /)")


class TestStandardizedErrorFormat:
    """Integration-9: All error paths return standardized error envelope."""

    @pytest.mark.asyncio
    async def test_401_missing_token_has_error_envelope(self):
        gw = _make_gateway()

        async def handler(req):  # pragma: no cover
            return APIResponse.ok({})

        gw.register_route(
            APIRoute(
                path="/secure",
                methods=[HTTPMethod.GET],
                handler=handler,
                auth_required=True,
            )
        )

        from aiohttp.test_utils import TestClient, TestServer

        client = TestClient(TestServer(gw._app))
        await client.start_server()
        try:
            resp = await client.get("/secure")
            assert resp.status == 401
            body = await resp.json()
            assert body["success"] is False
            # The response must carry a machine-readable code (legacy or new key)
            assert body.get("code") or body.get("error_code")
        finally:
            await client.close()

    @pytest.mark.asyncio
    async def test_500_error_has_error_envelope(self):
        gw = _make_gateway()

        async def boom(req):
            raise RuntimeError("unexpected")

        gw.register_route(
            APIRoute(
                path="/boom",
                methods=[HTTPMethod.GET],
                handler=boom,
                auth_required=False,
            )
        )

        from aiohttp.test_utils import TestClient, TestServer

        client = TestClient(TestServer(gw._app))
        await client.start_server()
        try:
            resp = await client.get("/boom")
            assert resp.status == 500
            body = await resp.json()
            assert body["success"] is False
            assert (
                body.get("code") == "internal_error" or body.get("error_code") == "INTERNAL_ERROR"
            )
        finally:
            await client.close()

    @pytest.mark.asyncio
    async def test_401_invalid_token_has_error_envelope(self):
        gw = _make_gateway(oauth2=_make_oauth2(raise_error=True))

        async def handler(req):  # pragma: no cover
            return APIResponse.ok({})

        gw.register_route(
            APIRoute(
                path="/badtoken",
                methods=[HTTPMethod.GET],
                handler=handler,
                auth_required=True,
            )
        )

        from aiohttp.test_utils import TestClient, TestServer

        client = TestClient(TestServer(gw._app))
        await client.start_server()
        try:
            resp = await client.get("/badtoken", headers={"Authorization": "Bearer INVALID"})
            assert resp.status == 401
            body = await resp.json()
            assert body["success"] is False
            assert body.get("code") or body.get("error_code")
        finally:
            await client.close()


class TestWebSocketLifecycle:
    """Integration-10: WebSocket connection lifecycle (connect → message → disconnect)."""

    def test_register_and_cleanup_connection(self):
        """Register a connection, verify it exists, then cleanup — no errors."""
        server = WSServer(oauth2_server=_make_oauth2())

        ws_mock = MagicMock()
        ws_mock.send = AsyncMock()
        ws_mock.close = AsyncMock()

        user = AuthenticatedUser(
            user_id="ws_user",
            username="charlie",
            email="",
            roles=[],
            scopes=set(),
        )
        conn = WebSocketConnection(connection_id=1, websocket=ws_mock, user=user)
        server._register_connection(conn)

        assert 1 in server._connections

        # Cleanup
        server._cleanup_connection(1)
        assert 1 not in server._connections

    def test_stats_reflect_connection_count(self):
        server = WSServer(oauth2_server=_make_oauth2())
        user = AuthenticatedUser(
            user_id="u1",
            username="u1",
            email="",
            roles=[],
            scopes=set(),
        )
        ws = MagicMock()
        conn = WebSocketConnection(connection_id=10, websocket=ws, user=user)
        server._register_connection(conn)
        stats = server.get_stats()
        assert stats["total_connections"] >= 1


# ---------------------------------------------------------------------------
# Fix 4 — 4 Retry Logic Tests
# ---------------------------------------------------------------------------


class TestRetryWithBackoff:
    """Tests for the _retry_with_backoff() helper in cross_node_router."""

    @pytest.mark.asyncio
    async def test_retry_succeeds_on_second_attempt(self):
        """Fn raises ConnectionError on first call, succeeds on second."""
        call_count = 0

        async def flaky():
            nonlocal call_count
            call_count += 1
            if call_count == 1:
                raise ConnectionError("first attempt fails")
            return "ok"

        result = await _retry_with_backoff(flaky, max_retries=3, base_delay=0.001)
        assert result == "ok"
        assert call_count == 2

    @pytest.mark.asyncio
    async def test_retry_exhausted_raises_last_exception(self):
        """After max_retries attempts, the last exception is re-raised."""
        calls = []

        async def always_fails():
            calls.append(1)
            raise ConnectionError("always down")

        with pytest.raises(ConnectionError, match="always down"):
            await _retry_with_backoff(always_fails, max_retries=3, base_delay=0.001)

        assert len(calls) == 3

    @pytest.mark.asyncio
    async def test_timeout_error_is_retried(self):
        """TimeoutError triggers retry, not immediate propagation."""
        attempts = []

        async def timeout_once():
            attempts.append(1)
            if len(attempts) == 1:
                raise TimeoutError("slow")
            return "recovered"

        result = await _retry_with_backoff(timeout_once, max_retries=2, base_delay=0.001)
        assert result == "recovered"
        assert len(attempts) == 2

    @pytest.mark.asyncio
    async def test_backoff_delay_grows_exponentially(self):
        """Delays between attempts increase with base_delay * 2**attempt."""
        delays = []

        async def mock_sleep(secs):
            delays.append(secs)

        call_count = 0

        async def fail_twice():
            nonlocal call_count
            call_count += 1
            if call_count < 3:
                raise ConnectionError("fail")
            return "ok"

        with patch(
            "organs.D_Gateway.organs.cross_node_router.asyncio.sleep", side_effect=mock_sleep
        ):
            await _retry_with_backoff(fail_twice, max_retries=3, base_delay=0.1)

        assert len(delays) == 2
        assert abs(delays[0] - 0.1) < 1e-9  # attempt 0: 0.1 * 2^0
        assert abs(delays[1] - 0.2) < 1e-9  # attempt 1: 0.1 * 2^1


# ---------------------------------------------------------------------------
# Fix 5 — 3 Reliability Tests (circuit breaker + timeout propagation)
# ---------------------------------------------------------------------------


class TestCircuitBreakerReliability:
    """Circuit breaker opens after N failures and closes after recovery timeout."""

    def test_circuit_breaker_opens_after_threshold_failures(self):
        """After FAILURE_THRESHOLD consecutive failures the breaker trips to OPEN."""
        cb = _CircuitBreaker()
        threshold = cb.FAILURE_THRESHOLD

        for _ in range(threshold):
            assert cb.can_execute() is True
            cb.record_failure()

        # Breaker should now be OPEN
        assert cb.can_execute() is False

    def test_circuit_breaker_half_open_after_recovery_timeout(self):
        """After OPEN_DURATION_S elapses, breaker enters HALF-OPEN and allows one probe."""
        cb = _CircuitBreaker()
        # Force-open by recording failures
        for _ in range(cb.FAILURE_THRESHOLD):
            cb.record_failure()

        assert cb.can_execute() is False, "Breaker must be OPEN"

        # Manually expire the open window (simulate time passing)
        cb.open_until = time.monotonic() - 1.0
        cb._half_open_allowed = True

        # HALF-OPEN: first probe allowed
        assert cb.can_execute() is True
        # Second probe blocked (one-at-a-time constraint)
        assert cb.can_execute() is False

    def test_circuit_breaker_closes_after_successful_probe(self):
        """Successful probe in HALF-OPEN state resets breaker to CLOSED."""
        cb = _CircuitBreaker()
        for _ in range(cb.FAILURE_THRESHOLD):
            cb.record_failure()

        cb.open_until = time.monotonic() - 1.0
        cb._half_open_allowed = True

        # Probe succeeds
        assert cb.can_execute() is True
        cb.record_success()

        # Breaker should be CLOSED again
        assert cb.failure_count == 0
        assert cb.open_until == 0.0
        assert cb.can_execute() is True


class TestRequestTimeoutPropagation:
    """Request timeout errors are surfaced cleanly through the routing layer."""

    @pytest.mark.asyncio
    async def test_timeout_propagates_as_error_dict(self):
        """FederationRouter catches asyncio.TimeoutError and returns error dict."""
        http = AsyncMock()
        http.post.side_effect = TimeoutError("deadline exceeded")

        router = FederationRouter(http_client=http)
        router.register_node("slow_node", "http://slow:9000")

        result = await router.route_to_node("slow_node", {"type": "ping"})

        assert result["status"] == "error"
        # Node failure should be recorded in circuit breaker
        assert router._breakers["slow_node"].failure_count >= 1
