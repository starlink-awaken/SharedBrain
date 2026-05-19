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
# Test Api Gateway Extended ≡ Test
# 内涵 ≝ {Test, Api, Gateway, Extended}
# 外延 ≝ {e | e ∈ D-Gateway ∧ implements(e, TestApiGatewayExtended)}
# 功能 ⊢ {Test_Api, Api_Gateway, Gateway_Init}
# =============================================================================

"""
Additional unit tests for api_gateway.py — covering metrics, health_check,
route registration, handler dispatch, CORS, token extraction, and OpenAPI spec.
"""
from unittest.mock import AsyncMock, MagicMock

import pytest
from aiohttp.test_utils import TestClient, TestServer

from organs.D_Gateway.organs.api_gateway import (
    APIGateway,
    APIResponse,
    APIRoute,
    HTTPMethod,
)
from organs.D_Gateway.organs.auth_models import AuthenticatedUser, AuthenticationError
from organs.D_Gateway.organs.oauth2_server import OAuth2Server
from organs.D_Gateway.organs.rate_limiter import RateLimitConfig, RateLimiter

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_oauth2():
    srv = MagicMock(spec=OAuth2Server)
    srv.validate_token.return_value = AuthenticatedUser(
        user_id="user1", username="alice", email="", roles=[], scopes={"read"}
    )
    srv.list_clients.return_value = []
    return srv


def _make_rate_limiter(allowed: bool = True):
    rl = MagicMock(spec=RateLimiter)
    rl.is_allowed.return_value = allowed
    rl._buckets = {}
    return rl


def _make_gateway(**kwargs):
    return APIGateway(
        oauth2_server=kwargs.get("oauth2", _make_oauth2()),
        rate_limiter=kwargs.get("rate_limiter", _make_rate_limiter()),
        cors_origins=kwargs.get("cors_origins", ["https://example.com"]),
    )


# ---------------------------------------------------------------------------
# APIResponse
# ---------------------------------------------------------------------------


class TestAPIResponse:
    def test_ok_response(self):
        r = APIResponse.ok({"key": "val"})
        assert r.status_code == 200
        assert r.body["data"] == {"key": "val"}
        assert r.body["success"] is True

    def test_error_response(self):
        r = APIResponse.error("Something broke", status_code=500, code="internal")
        assert r.status_code == 500
        assert r.body["code"] == "internal"
        assert r.body["success"] is False

    def test_to_aiohttp_response(self):
        r = APIResponse.ok({"v": 1})
        resp = r.to_aiohttp_response()
        assert resp.status == 200

    def test_error_to_aiohttp_response(self):
        r = APIResponse.error("oops", status_code=400)
        resp = r.to_aiohttp_response()
        assert resp.status == 400


# ---------------------------------------------------------------------------
# APIRoute.match
# ---------------------------------------------------------------------------


class TestAPIRoute:
    def test_simple_path_match(self):
        route = APIRoute(
            path="/api/v1/users",
            methods=[HTTPMethod.GET],
            handler=AsyncMock(),
        )
        assert route.match("/api/v1/users") == {}

    def test_path_with_param_match(self):
        route = APIRoute(
            path="/api/v1/users/{user_id}",
            methods=[HTTPMethod.GET],
            handler=AsyncMock(),
        )
        assert route.match("/api/v1/users/42") == {"user_id": "42"}

    def test_path_no_match(self):
        route = APIRoute(
            path="/api/v1/users",
            methods=[HTTPMethod.GET],
            handler=AsyncMock(),
        )
        assert route.match("/api/v1/tasks") is None


# ---------------------------------------------------------------------------
# APIGateway — initialisation & health_check
# ---------------------------------------------------------------------------


class TestAPIGatewayInit:
    def test_metrics_initialized(self):
        gw = _make_gateway()
        assert gw.metrics["requests_total"] == 0
        assert "requests_ok" in gw.metrics
        assert "requests_error" in gw.metrics
        assert "requests_rate_limited" in gw.metrics

    def test_default_routes_registered(self):
        gw = _make_gateway()
        paths = list(gw._routes.keys())
        assert "/api/v1/handshake" in paths
        assert "/api/v1/tasks/dispatch" in paths

    def test_health_check_ok(self):
        gw = _make_gateway()
        h = gw.health_check()
        assert h["status"] == "ok"
        assert h["routes"] >= 2
        assert isinstance(h["metrics"], dict)
        assert "oauth2_server" in h["components"]
        assert "rate_limiter" in h["components"]

    def test_health_check_reflects_metrics(self):
        gw = _make_gateway()
        gw.metrics["requests_total"] = 5
        h = gw.health_check()
        assert h["metrics"]["requests_total"] == 5


# ---------------------------------------------------------------------------
# APIGateway — register_route
# ---------------------------------------------------------------------------


class TestRegisterRoute:
    def test_register_custom_route(self):
        gw = _make_gateway()
        route = APIRoute(
            path="/api/v1/custom",
            methods=[HTTPMethod.GET],
            handler=AsyncMock(),
            auth_required=False,
        )
        gw.register_route(route)
        assert "/api/v1/custom" in gw._routes

    def test_get_app_returns_application(self):
        gw = _make_gateway()
        from aiohttp import web

        assert isinstance(gw.get_app(), web.Application)


# ---------------------------------------------------------------------------
# APIGateway — _extract_token
# ---------------------------------------------------------------------------


class TestExtractToken:
    def test_valid_bearer_token(self):
        gw = _make_gateway()
        req = MagicMock()
        req.headers = MagicMock()
        req.headers.get.return_value = "Bearer my_token_123"
        assert gw._extract_token(req) == "my_token_123"

    def test_missing_authorization_header(self):
        gw = _make_gateway()
        req = MagicMock()
        req.headers = MagicMock()
        req.headers.get.return_value = ""
        assert gw._extract_token(req) is None

    def test_non_bearer_scheme(self):
        gw = _make_gateway()
        req = MagicMock()
        req.headers = MagicMock()
        req.headers.get.return_value = "Basic abc123"
        assert gw._extract_token(req) is None


# ---------------------------------------------------------------------------
# APIGateway — CORS headers
# ---------------------------------------------------------------------------


class TestCORSHeaders:
    def test_single_origin(self):
        gw = APIGateway(
            oauth2_server=_make_oauth2(),
            rate_limiter=_make_rate_limiter(),
            cors_origins=["https://myapp.com"],
        )
        headers = gw._get_cors_headers()
        assert headers["Access-Control-Allow-Origin"] == "https://myapp.com"

    def test_multiple_origins_returns_wildcard(self):
        gw = APIGateway(
            oauth2_server=_make_oauth2(),
            rate_limiter=_make_rate_limiter(),
            cors_origins=["https://a.com", "https://b.com"],
        )
        headers = gw._get_cors_headers()
        assert headers["Access-Control-Allow-Origin"] == "*"

    def test_cors_headers_include_methods(self):
        gw = _make_gateway()
        headers = gw._get_cors_headers()
        assert "Access-Control-Allow-Methods" in headers


# ---------------------------------------------------------------------------
# APIGateway — OpenAPI spec
# ---------------------------------------------------------------------------


class TestOpenAPISpec:
    def test_openapi_version(self):
        gw = _make_gateway()
        spec = gw.get_openapi_spec()
        assert spec["openapi"] == "3.0.0"

    def test_openapi_has_paths(self):
        gw = _make_gateway()
        spec = gw.get_openapi_spec()
        assert "/api/v1/handshake" in spec["paths"]

    def test_openapi_security_schemes(self):
        gw = _make_gateway()
        spec = gw.get_openapi_spec()
        assert "BearerAuth" in spec["components"]["securitySchemes"]


# ---------------------------------------------------------------------------
# APIGateway — handler dispatch (full aiohttp test client)
# ---------------------------------------------------------------------------


class TestHandlerDispatch:
    @pytest.mark.asyncio
    async def test_auth_required_missing_token_returns_401(self):
        gw = _make_gateway()
        handler = AsyncMock(return_value=APIResponse.ok({"x": 1}))
        gw.register_route(
            APIRoute(
                path="/api/v1/protected",
                methods=[HTTPMethod.GET],
                handler=handler,
                auth_required=True,
            )
        )
        async with TestClient(TestServer(gw.get_app())) as client:
            resp = await client.get("/api/v1/protected")
            assert resp.status == 401

    @pytest.mark.asyncio
    async def test_auth_required_valid_token_calls_handler(self):
        oauth = _make_oauth2()
        gw = APIGateway(oauth2_server=oauth, rate_limiter=_make_rate_limiter())
        handler = AsyncMock(return_value=APIResponse.ok({"result": "ok"}))
        gw.register_route(
            APIRoute(
                path="/api/v1/secure",
                methods=[HTTPMethod.GET],
                handler=handler,
                auth_required=True,
            )
        )
        async with TestClient(TestServer(gw.get_app())) as client:
            resp = await client.get("/api/v1/secure", headers={"Authorization": "Bearer valid"})
            assert resp.status == 200
            handler.assert_awaited_once()

    @pytest.mark.asyncio
    async def test_rate_limit_exceeded_returns_429(self):
        rl = _make_rate_limiter(allowed=False)
        gw = APIGateway(oauth2_server=_make_oauth2(), rate_limiter=rl)
        config = RateLimitConfig(requests_per_minute=1)
        handler = AsyncMock(return_value=APIResponse.ok({}))
        gw.register_route(
            APIRoute(
                path="/api/v1/limited",
                methods=[HTTPMethod.GET],
                handler=handler,
                auth_required=False,
                rate_limit=config,
            )
        )
        async with TestClient(TestServer(gw.get_app())) as client:
            resp = await client.get("/api/v1/limited")
            assert resp.status == 429
        assert gw.metrics["requests_rate_limited"] == 1

    @pytest.mark.asyncio
    async def test_no_auth_route_succeeds(self):
        gw = _make_gateway()
        handler = AsyncMock(return_value=APIResponse.ok({"ok": True}))
        gw.register_route(
            APIRoute(
                path="/api/v1/public",
                methods=[HTTPMethod.GET],
                handler=handler,
                auth_required=False,
            )
        )
        async with TestClient(TestServer(gw.get_app())) as client:
            resp = await client.get("/api/v1/public")
            assert resp.status == 200

    @pytest.mark.asyncio
    async def test_handler_exception_returns_500(self):
        gw = _make_gateway()
        handler = AsyncMock(side_effect=RuntimeError("unexpected"))
        gw.register_route(
            APIRoute(
                path="/api/v1/broken",
                methods=[HTTPMethod.GET],
                handler=handler,
                auth_required=False,
            )
        )
        async with TestClient(TestServer(gw.get_app())) as client:
            resp = await client.get("/api/v1/broken")
            assert resp.status == 500
        assert gw.metrics["requests_error"] == 1

    @pytest.mark.asyncio
    async def test_metrics_ok_incremented(self):
        gw = _make_gateway()
        handler = AsyncMock(return_value=APIResponse.ok({}))
        gw.register_route(
            APIRoute(
                path="/api/v1/counted",
                methods=[HTTPMethod.GET],
                handler=handler,
                auth_required=False,
            )
        )
        async with TestClient(TestServer(gw.get_app())) as client:
            await client.get("/api/v1/counted")
        assert gw.metrics["requests_total"] == 1
        assert gw.metrics["requests_ok"] == 1

    @pytest.mark.asyncio
    async def test_insufficient_scope_returns_403(self):
        oauth = _make_oauth2()
        # User has only "read" scope
        gw = APIGateway(oauth2_server=oauth, rate_limiter=_make_rate_limiter())
        handler = AsyncMock(return_value=APIResponse.ok({}))
        gw.register_route(
            APIRoute(
                path="/api/v1/admin_only",
                methods=[HTTPMethod.GET],
                handler=handler,
                auth_required=True,
                scopes={"admin"},  # requires admin, user only has read
            )
        )
        async with TestClient(TestServer(gw.get_app())) as client:
            resp = await client.get("/api/v1/admin_only", headers={"Authorization": "Bearer tok"})
            assert resp.status == 403
        assert gw.metrics["requests_forbidden"] == 1

    @pytest.mark.asyncio
    async def test_invalid_token_returns_401(self):
        oauth = _make_oauth2()
        oauth.validate_token.side_effect = AuthenticationError("bad token", code="invalid_token")
        gw = APIGateway(oauth2_server=oauth, rate_limiter=_make_rate_limiter())
        handler = AsyncMock(return_value=APIResponse.ok({}))
        gw.register_route(
            APIRoute(
                path="/api/v1/guarded",
                methods=[HTTPMethod.GET],
                handler=handler,
                auth_required=True,
            )
        )
        async with TestClient(TestServer(gw.get_app())) as client:
            resp = await client.get("/api/v1/guarded", headers={"Authorization": "Bearer bad"})
            assert resp.status == 401
        assert gw.metrics["auth_token_invalid"] == 1

    @pytest.mark.asyncio
    async def test_post_with_json_body(self):
        gw = _make_gateway()
        captured = {}

        async def handler(req):
            captured["body"] = req.body
            return APIResponse.ok({"received": True})

        gw.register_route(
            APIRoute(
                path="/api/v1/post_test",
                methods=[HTTPMethod.POST],
                handler=handler,
                auth_required=False,
            )
        )
        async with TestClient(TestServer(gw.get_app())) as client:
            resp = await client.post(
                "/api/v1/post_test",
                json={"key": "value"},
                headers={"Content-Type": "application/json"},
            )
            assert resp.status == 200
        assert captured.get("body") == {"key": "value"}

    @pytest.mark.asyncio
    async def test_task_dispatch_handler_valid_key(self, monkeypatch):
        monkeypatch.setenv("BOS_CLUSTER_KEY", "SECRET123")
        gw = _make_gateway()
        async with TestClient(TestServer(gw.get_app())) as client:
            resp = await client.post(
                "/api/v1/tasks/dispatch",
                json={"task_id": "t1", "intent": "run"},
                headers={"Authorization": "Bearer SECRET123"},
            )
            assert resp.status == 200

    @pytest.mark.asyncio
    async def test_task_dispatch_handler_invalid_key(self, monkeypatch):
        monkeypatch.setenv("BOS_CLUSTER_KEY", "SECRET123")
        gw = _make_gateway()
        async with TestClient(TestServer(gw.get_app())) as client:
            resp = await client.post(
                "/api/v1/tasks/dispatch",
                json={"task_id": "t1"},
                headers={"Authorization": "Bearer WRONG"},
            )
            assert resp.status == 401

    @pytest.mark.asyncio
    async def test_fact_graph_query_handler_uses_lazy_fact_graph_loader(self, monkeypatch):
        monkeypatch.setenv("BOS_CLUSTER_KEY", "SECRET123")

        class FakeFactGraph:
            def query_subgraph(self, entity: str, max_depth: int):
                assert entity == "root"
                assert max_depth == 1
                return {"nodes": [{"id": entity}], "edges": []}

        class FakeFactGraphModule:
            FactGraph = FakeFactGraph

        monkeypatch.setattr(
            "organs.D_Gateway.organs.api_handlers_mixin.importlib.import_module",
            lambda _name: FakeFactGraphModule,
        )

        gw = _make_gateway()
        async with TestClient(TestServer(gw.get_app())) as client:
            resp = await client.get(
                "/api/v1/memory/fact_graph?entity=root",
                headers={"Authorization": "Bearer SECRET123"},
            )
            assert resp.status == 200
            body = await resp.json()

        assert body["data"] == {"nodes": [{"id": "root"}], "edges": []}

    @pytest.mark.asyncio
    async def test_cors_options_returns_200(self):
        gw = _make_gateway()
        async with TestClient(TestServer(gw.get_app())) as client:
            resp = await client.options("/api/v1/handshake")
            assert resp.status == 200
