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
# Test Chaos Fault Injection ≡ Test
# 内涵 ≝ {Test, Chaos, Fault, Injection}
# 外延 ≝ {e | e ∈ D-Gateway ∧ implements(e, TestChaosFaultInjection)}
# 功能 ⊢ {Test_Chaos, Chaos_Fault, Fault_Init}
# =============================================================================

"""
---
module: D-Gateway
layer: L2-Gateway
contract: ChaosFaultInjection
version: 1.0.0
---
Chaos / fault-injection tests: rate-limiter exhaustion, OAuth2 error tokens,
all-nodes-open federation, retry exhaustion, gateway error handling,
and health-check degraded conditions.
"""

import time
from unittest.mock import AsyncMock, MagicMock

import pytest

from organs.D_Gateway.organs.auth_models import (
    TokenExpiredError,
    TokenRevokedError,
)
from organs.D_Gateway.organs.federation_router import FederationRouter, _CircuitBreaker
from organs.D_Gateway.organs.oauth2_server import OAuth2Server
from organs.D_Gateway.organs.rate_limiter import RateLimitConfig, RateLimiter, TokenBucket

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_fresh_oauth2() -> OAuth2Server:
    return OAuth2Server(jwt_secret="test-secret-key-for-chaos-tests-32!!")

def _open_breaker(cb: _CircuitBreaker) -> None:
    for _ in range(cb.FAILURE_THRESHOLD):
        cb.record_failure()

# ---------------------------------------------------------------------------
# 1. Rate limiter — 429 when bucket exhausted
# ---------------------------------------------------------------------------

def test_rate_limiter_returns_false_when_bucket_exhausted():
    """is_allowed() returns False when the token bucket is empty."""
    limiter = RateLimiter(cleanup_interval=999999)
    config = RateLimitConfig(requests_per_second=2, burst=0)

    ip = "192.168.1.1"
    path = "/api/limited"

    # Drain the bucket (capacity = 2 + burst=0 = 2)
    results = [limiter.is_allowed(ip, path, config) for _ in range(10)]

    # At least some requests must be denied once bucket empties
    assert False in results

def test_rate_limiter_token_bucket_consume_returns_false_when_empty():
    """TokenBucket.consume() returns False when tokens < 1."""
    bucket = TokenBucket(capacity=3, tokens=0.0, refill_rate=0.001)
    assert bucket.consume() is False

def test_rate_limiter_token_bucket_consume_succeeds_with_tokens():
    """TokenBucket.consume() returns True when tokens are available."""
    bucket = TokenBucket(capacity=5, tokens=5.0, refill_rate=1.0)
    assert bucket.consume() is True
    assert bucket.consume() is True

def test_rate_limiter_cleanup_expired_removes_stale_entries():
    """_cleanup_old_buckets() removes buckets idle longer than TTL."""
    limiter = RateLimiter(cleanup_interval=999999)
    config = RateLimitConfig(requests_per_minute=60)
    limiter.is_allowed("10.0.0.1", "/path", config)

    # Manually age the bucket to simulate idle timeout
    key = "10.0.0.1:/path"
    assert key in limiter._buckets
    bucket = limiter._buckets[key]
    bucket.last_refill = time.time() - 4000  # older than 3600s TTL

    limiter._cleanup_old_buckets()
    assert key not in limiter._buckets

def test_rate_limiter_concurrent_requests_dont_corrupt_state():
    """Multiple concurrent threads using the same IP do not corrupt bucket state."""
    import threading

    limiter = RateLimiter(cleanup_interval=999999)
    config = RateLimitConfig(requests_per_minute=1000, burst=50)
    results = []
    lock = threading.Lock()

    def hammer():
        for _ in range(50):
            r = limiter.is_allowed("172.16.0.1", "/concurrent", config)
            with lock:
                results.append(r)

    threads = [threading.Thread(target=hammer) for _ in range(10)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    # No exceptions; bucket state is valid (some True, possibly some False)
    assert len(results) == 500
    # All results must be bool
    assert all(isinstance(r, bool) for r in results)

# ---------------------------------------------------------------------------
# 2. OAuth2 — expired and revoked tokens
# ---------------------------------------------------------------------------

def test_oauth2_validate_expired_token_raises_token_expired():
    """validate_token raises TokenExpiredError for an expired token."""
    try:
        import jwt as pyjwt
    except ImportError:
        pytest.skip("PyJWT not installed")

    import datetime

    now = datetime.datetime.now(datetime.UTC)

    server = _make_fresh_oauth2()
    secret = server._jwt_secret
    # Issue a token already expired
    expired_payload = {
        "sub": "user1",
        "iss": "sharedbrain-gateway",
        "aud": "bos-api",
        "exp": now - datetime.timedelta(hours=1),
        "iat": now - datetime.timedelta(hours=2),
    }
    token = pyjwt.encode(expired_payload, secret, algorithm="HS256")

    with pytest.raises(TokenExpiredError):
        server.validate_token(token)

def test_oauth2_validate_revoked_token_raises_token_revoked():
    """validate_token raises TokenRevokedError for revoked tokens."""
    try:
        import jwt as pyjwt
    except ImportError:
        pytest.skip("PyJWT not installed")

    import datetime

    now = datetime.datetime.now(datetime.UTC)

    server = _make_fresh_oauth2()
    secret = server._jwt_secret
    payload = {
        "sub": "user2",
        "iss": "sharedbrain-gateway",
        "aud": "bos-api",
        "exp": now + datetime.timedelta(hours=1),
        "iat": now,
    }
    token = pyjwt.encode(payload, secret, algorithm="HS256")

    # Revoke the token
    server._revoked_tokens.add(token)

    with pytest.raises(TokenRevokedError):
        server.validate_token(token)

# ---------------------------------------------------------------------------
# 3. FederationRouter — all nodes OPEN
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_federation_router_all_nodes_open_returns_error():
    """When every registered node has an OPEN circuit, all routes return error dicts."""
    http = MagicMock()
    http.post = AsyncMock(return_value=MagicMock(json=lambda: {"status": "ok"}))
    router = FederationRouter(http_client=http)

    node_ids = ["n1", "n2", "n3"]
    for nid in node_ids:
        router.register_node(nid, f"http://10.0.0.{node_ids.index(nid)}:8080")
        _open_breaker(router._breakers[nid])

    for nid in node_ids:
        result = await router.route_to_node(nid, {"msg": "test"})
        assert result["status"] == "error"

    # HTTP was never called
    http.post.assert_not_called()

@pytest.mark.asyncio
async def test_federation_router_invalid_node_id_returns_error():
    """route_to_node with an unregistered node_id returns a structured error dict."""
    router = FederationRouter()
    result = await router.route_to_node("nonexistent_node", {"data": "x"})
    assert result["status"] == "error"
    assert "nonexistent_node" in result["error"]

# ---------------------------------------------------------------------------
# 4. CrossNodeRouter — retry exhaustion
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_retry_with_backoff_exhausts_retries_and_raises():
    """_retry_with_backoff raises the last error after max_retries attempts."""
    from organs.D_Gateway.organs.cross_node_router import _retry_with_backoff

    call_count = {"n": 0}

    async def flaky():
        call_count["n"] += 1
        raise ConnectionError("network down")

    with pytest.raises(ConnectionError, match="network down"):
        await _retry_with_backoff(flaky, max_retries=3, base_delay=0.001)

    assert call_count["n"] == 3

@pytest.mark.asyncio
async def test_retry_with_backoff_succeeds_on_second_attempt():
    """_retry_with_backoff returns the value when fn succeeds on retry."""
    from organs.D_Gateway.organs.cross_node_router import _retry_with_backoff

    call_count = {"n": 0}

    async def succeed_second():
        call_count["n"] += 1
        if call_count["n"] < 2:
            raise ConnectionError("transient")
        return {"ok": True}

    result = await _retry_with_backoff(succeed_second, max_retries=3, base_delay=0.001)
    assert result == {"ok": True}
    assert call_count["n"] == 2

# ---------------------------------------------------------------------------
# 5. APIGateway — error handling under degraded conditions
# ---------------------------------------------------------------------------

def test_api_gateway_health_check_with_no_nodes_returns_valid_dict():
    """health_check() when federation router has no nodes still returns valid structure."""
    import os

    os.environ.setdefault("BOS_CLUSTER_KEY", "__TEST_ONLY__")
    from organs.D_Gateway.organs.api_gateway import APIGateway
    from organs.D_Gateway.organs.oauth2_server import OAuth2Server
    from organs.D_Gateway.organs.rate_limiter import RateLimiter

    gw = APIGateway(
        oauth2_server=OAuth2Server(jwt_secret="test-key-with-32-bytes-minimum!!"),
        rate_limiter=RateLimiter(cleanup_interval=999999),
    )

    result = gw.health_check()
    assert "status" in result
    assert result["status"] in ("ok", "degraded")
    assert "components" in result
    assert "version" in result

def test_api_gateway_health_check_oauth2_raises_records_degraded():
    """health_check() when oauth2_server.list_clients raises returns degraded/error gracefully."""
    import os

    os.environ.setdefault("BOS_CLUSTER_KEY", "__TEST_ONLY__")
    from organs.D_Gateway.organs.api_gateway import APIGateway
    from organs.D_Gateway.organs.rate_limiter import RateLimiter

    class BadOAuth2Stub:
        def validate_token(self, token):  # noqa: ANN001
            return None

        def issue_token(self, *args, **kwargs):  # noqa: ANN002, ANN003
            return None

        def list_clients(self):
            raise RuntimeError("oauth2 unavailable")

    gw = APIGateway(
        oauth2_server=BadOAuth2Stub(),
        rate_limiter=RateLimiter(cleanup_interval=999999),
    )

    result = gw.health_check()
    # Must not raise; should reflect degraded state
    assert "status" in result
    assert result["components"]["oauth2_server"] != "ok"

# ---------------------------------------------------------------------------
# 6. FederationRouter health — no nodes
# ---------------------------------------------------------------------------

def test_federation_router_health_check_no_nodes():
    """router_health_check() with no registered nodes returns healthy dict."""
    router = FederationRouter()
    result = router.router_health_check()
    assert result["status"] == "healthy"
    assert result["nodes_registered"] == 0
    assert result["circuit_breakers"] == {}

def test_federation_router_health_check_with_open_node_is_degraded():
    """router_health_check() with one OPEN circuit returns degraded status."""
    router = FederationRouter()
    router.register_node("nodeZ", "http://10.0.0.99:8080")
    _open_breaker(router._breakers["nodeZ"])

    result = router.router_health_check()
    assert result["status"] == "degraded"
    assert result["circuit_breakers"]["nodeZ"] == "open"
