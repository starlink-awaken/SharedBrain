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
# Test Interface Contracts ≡ Test
# 内涵 ≝ {Test, Interface, Contracts}
# 外延 ≝ {e | e ∈ D-Gateway ∧ implements(e, TestInterfaceContracts)}
# 功能 ⊢ {Test_Interface, Interface_Contracts, Contracts_Init}
# =============================================================================

"""
---
module: D-Gateway
layer: L2-Gateway
contract: InterfaceContracts
version: 1.0.0
---
Interface contract tests: verify Protocol conformance for all D-Gateway
injected dependencies, ensure concrete implementations satisfy their
declared Protocols, and verify the version-header middleware.
"""

import ast
from pathlib import Path

import pytest

from organs.D_Gateway.organs.federation_router import FederationRouter
from organs.D_Gateway.organs.interfaces import IFederationRouter, IOAuth2Server, IRateLimiter
from organs.D_Gateway.organs.oauth2_server import OAuth2Server
from organs.D_Gateway.organs.rate_limiter import RateLimiter


@pytest.fixture(autouse=True)
def _isolate_cluster_key(monkeypatch) -> None:
    monkeypatch.setenv("BOS_CLUSTER_KEY", "__TEST_ONLY__")


def test_no_module_scope_cluster_key_mutation() -> None:
    source = Path(__file__).read_text(encoding="utf-8")
    tree = ast.parse(source)
    for node in tree.body:
        if not isinstance(node, ast.Expr) or not isinstance(node.value, ast.Call):
            continue
        call = node.value
        if not isinstance(call.func, ast.Attribute) or call.func.attr != "setdefault":
            continue
        env_obj = call.func.value
        if (
            isinstance(env_obj, ast.Attribute)
            and env_obj.attr == "environ"
            and isinstance(env_obj.value, ast.Name)
            and env_obj.value.id == "os"
            and call.args
            and isinstance(call.args[0], ast.Constant)
            and call.args[0].value == "BOS_CLUSTER_KEY"
        ):
            raise AssertionError("module-scope BOS_CLUSTER_KEY mutation is forbidden")

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_oauth2() -> OAuth2Server:
    return OAuth2Server(jwt_secret="contract-test-secret-key-32-bytes!!")


def _make_rate_limiter() -> RateLimiter:
    return RateLimiter(cleanup_interval=999999)


def _make_federation_router() -> FederationRouter:
    return FederationRouter()


# ---------------------------------------------------------------------------
# 1. Protocol structural checks on concrete implementations
# ---------------------------------------------------------------------------


def test_oauth2_server_satisfies_ioauth2server_protocol():
    """OAuth2Server is structurally compatible with IOAuth2Server Protocol."""
    server = _make_oauth2()
    assert isinstance(server, IOAuth2Server)


def test_oauth2_server_has_validate_token():
    """OAuth2Server exposes validate_token method."""
    server = _make_oauth2()
    assert callable(getattr(server, "validate_token", None))


def test_oauth2_server_has_issue_token():
    """OAuth2Server exposes issue_token method."""
    server = _make_oauth2()
    assert callable(getattr(server, "issue_token", None))


def test_oauth2_server_has_list_clients():
    """OAuth2Server exposes list_clients method."""
    server = _make_oauth2()
    assert callable(getattr(server, "list_clients", None))
    # Calling it returns a list
    result = server.list_clients()
    assert isinstance(result, list)


def test_rate_limiter_satisfies_irate_limiter_protocol():
    """RateLimiter is structurally compatible with IRateLimiter Protocol."""
    limiter = _make_rate_limiter()
    assert isinstance(limiter, IRateLimiter)


def test_rate_limiter_has_is_allowed():
    """RateLimiter exposes is_allowed method."""
    limiter = _make_rate_limiter()
    assert callable(getattr(limiter, "is_allowed", None))


def test_federation_router_satisfies_ifederation_router_protocol():
    """FederationRouter is structurally compatible with IFederationRouter Protocol."""
    router = _make_federation_router()
    assert isinstance(router, IFederationRouter)


def test_federation_router_has_register_node():
    router = _make_federation_router()
    assert callable(getattr(router, "register_node", None))


def test_federation_router_has_unregister_node():
    router = _make_federation_router()
    assert callable(getattr(router, "unregister_node", None))


def test_federation_router_has_route_to_node():
    router = _make_federation_router()
    assert callable(getattr(router, "route_to_node", None))


# ---------------------------------------------------------------------------
# 2. Mock satisfying Protocol accepted by APIGateway
# ---------------------------------------------------------------------------


def test_api_gateway_accepts_mock_satisfying_ioauth2server():
    """APIGateway constructor accepts any mock that satisfies IOAuth2Server."""
    from organs.D_Gateway.organs.api_gateway import APIGateway

    class OAuth2Stub:
        def validate_token(self, token):  # noqa: ANN001
            return None

        def issue_token(self, *args, **kwargs):  # noqa: ANN002, ANN003
            return None

        def list_clients(self):
            return []

    limiter = _make_rate_limiter()

    # Should construct without error
    gw = APIGateway(oauth2_server=OAuth2Stub(), rate_limiter=limiter)
    assert gw is not None


def test_api_gateway_accepts_mock_satisfying_irate_limiter():
    """APIGateway constructor accepts any mock that satisfies IRateLimiter."""
    from organs.D_Gateway.organs.api_gateway import APIGateway

    class RateLimiterStub:
        def __init__(self) -> None:
            self._buckets = {}

        def is_allowed(self, client_ip, route_path, config):  # noqa: ANN001
            return True

    oauth2 = _make_oauth2()
    gw = APIGateway(oauth2_server=oauth2, rate_limiter=RateLimiterStub())
    assert gw is not None


# ---------------------------------------------------------------------------
# 3. FederationRouter functional contract
# ---------------------------------------------------------------------------


def test_federation_router_register_and_list_nodes():
    """register_node + list_nodes() reflect registered node count."""
    router = _make_federation_router()
    router.register_node("node1", "http://10.0.0.1:8080", capabilities=["inference"])
    router.register_node("node2", "http://10.0.0.2:8080")

    nodes = router.list_nodes()
    assert len(nodes) == 2
    node_ids = {n.node_id for n in nodes}
    assert "node1" in node_ids
    assert "node2" in node_ids


def test_federation_router_unregister_node_returns_true_when_found():
    router = _make_federation_router()
    router.register_node("nodeX", "http://10.0.0.99:8080")
    result = router.unregister_node("nodeX")
    assert result is True
    assert len(router.list_nodes()) == 0


def test_federation_router_unregister_node_returns_false_when_missing():
    router = _make_federation_router()
    result = router.unregister_node("ghost")
    assert result is False


# ---------------------------------------------------------------------------
# 4. Version header middleware (aiohttp integration)
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_version_header_present_in_api_response():
    """All API responses include X-BOS-API-Version and X-BOS-Module headers."""
    from aiohttp.test_utils import TestClient, TestServer

    from organs.D_Gateway.organs.api_gateway import APIGateway, APIResponse, APIRoute, HTTPMethod

    gw = APIGateway(
        oauth2_server=_make_oauth2(),
        rate_limiter=_make_rate_limiter(),
    )

    async def ping_handler(request):
        return APIResponse.ok({"pong": True})

    gw.register_route(
        APIRoute(
            path="/test/ping",
            methods=[HTTPMethod.GET],
            handler=ping_handler,
            auth_required=False,
            rate_limit=None,
        )
    )

    app = gw.get_app()
    async with TestClient(TestServer(app)) as client:
        resp = await client.get("/test/ping")
        assert resp.status == 200
        assert resp.headers.get("X-BOS-API-Version") == "1.0"
        assert resp.headers.get("X-BOS-Module") == "D-Gateway"
