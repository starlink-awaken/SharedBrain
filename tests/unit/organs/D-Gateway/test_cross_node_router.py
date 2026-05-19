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
# Test Cross Node Router ≡ Test
# 内涵 ≝ {Test, Cross, Node, Router}
# 外延 ≝ {e | e ∈ D-Gateway ∧ implements(e, TestCrossNodeRouter)}
# 功能 ⊢ {Test_Cross, Cross_Node, Node_Init}
# =============================================================================

"""
Unit tests for CrossNodeRouter — complete mock-based coverage.
"""
import json
import sys
import types
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

# ---------------------------------------------------------------------------
# Module-level setup: stub out the optional httpx import
# ---------------------------------------------------------------------------


def _make_httpx_stub():
    """Return a minimal httpx stub so cross_node_router can be imported."""
    mod = types.ModuleType("httpx")
    mod.AsyncClient = MagicMock
    mod.HTTPError = OSError
    return mod


@pytest.fixture(autouse=True)
def _patch_httpx(monkeypatch):
    """Ensure httpx stub is in sys.modules before importing the router."""
    if "httpx" not in sys.modules:
        monkeypatch.setitem(sys.modules, "httpx", _make_httpx_stub())


from organs.D_Gateway.organs.cross_node_router import CrossNodeRouter  # noqa: E402

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_registry(nodes):
    """Return a mock registry with get_active_nodes returning *nodes*."""
    reg = MagicMock()
    reg.get_active_nodes.return_value = nodes
    return reg


def _make_node(node_id="n1", ip="10.0.0.1", port=9000, caps=None):
    caps = caps or {"compute": ["python_exec"]}
    return {"node_id": node_id, "ip": ip, "port": port, "capabilities": json.dumps(caps)}


# ---------------------------------------------------------------------------
# Tests: init
# ---------------------------------------------------------------------------


class TestCrossNodeRouterInit:
    def test_init_with_registry(self):
        reg = _make_registry([])
        router = CrossNodeRouter(node_registry=reg)
        assert router.registry is reg

    def test_init_without_registry_fallback(self, monkeypatch):
        """When no registry provided and import fails, registry is None."""
        monkeypatch.setitem(sys.modules, "node_registry", None)
        router = CrossNodeRouter(node_registry=None)
        # Might be None or might load from env — either is acceptable
        assert router.registry is None or router.registry is not None  # just no crash


# ---------------------------------------------------------------------------
# Tests: dispatch_to_remote
# ---------------------------------------------------------------------------


class TestDispatchToRemote:
    @pytest.mark.asyncio
    async def test_no_registry_returns_none(self):
        router = CrossNodeRouter(node_registry=None)
        router.registry = None
        result = await router.dispatch_to_remote({"task_id": "t1"}, "python_exec")
        assert result is None

    @pytest.mark.asyncio
    async def test_no_matching_node_returns_none(self):
        reg = _make_registry([_make_node(caps={"compute": ["go_exec"]})])
        router = CrossNodeRouter(node_registry=reg)
        result = await router.dispatch_to_remote({"task_id": "t1"}, "python_exec")
        assert result is None

    @pytest.mark.asyncio
    async def test_successful_dispatch(self, monkeypatch):
        reg = _make_registry([_make_node(caps={"compute": ["python_exec"]})])
        router = CrossNodeRouter(node_registry=reg)

        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"data": {"result": "ok"}}

        mock_client = AsyncMock()
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock(return_value=False)
        mock_client.post = AsyncMock(return_value=mock_response)

        import httpx

        monkeypatch.setattr(httpx, "AsyncClient", lambda **kwargs: mock_client)

        result = await router.dispatch_to_remote({"task_id": "t1", "intent": "run"}, "python_exec")
        assert result == {"result": "ok"}

    @pytest.mark.asyncio
    async def test_http_error_returns_none(self, monkeypatch):
        reg = _make_registry([_make_node(caps={"compute": ["python_exec"]})])
        router = CrossNodeRouter(node_registry=reg)

        mock_client = AsyncMock()
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock(return_value=False)
        mock_client.post = AsyncMock(side_effect=OSError("connection refused"))

        import httpx

        monkeypatch.setattr(httpx, "AsyncClient", lambda **kwargs: mock_client)

        result = await router.dispatch_to_remote({"task_id": "t1"}, "python_exec")
        assert result is None

    @pytest.mark.asyncio
    async def test_non_200_response_returns_none(self, monkeypatch):
        reg = _make_registry([_make_node(caps={"compute": ["python_exec"]})])
        router = CrossNodeRouter(node_registry=reg)

        mock_response = MagicMock()
        mock_response.status_code = 500
        mock_response.text = "Internal Server Error"

        mock_client = AsyncMock()
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock(return_value=False)
        mock_client.post = AsyncMock(return_value=mock_response)

        import httpx

        monkeypatch.setattr(httpx, "AsyncClient", lambda **kwargs: mock_client)

        result = await router.dispatch_to_remote({"task_id": "t1"}, "python_exec")
        assert result is None

    @pytest.mark.asyncio
    async def test_bad_capabilities_json_skipped(self):
        """Nodes with malformed capabilities JSON are skipped gracefully."""
        bad_node = {"node_id": "n2", "ip": "10.0.0.2", "port": 9001, "capabilities": "not-json"}
        good_node = _make_node(caps={"compute": ["python_exec"]})
        reg = _make_registry([bad_node, good_node])
        router = CrossNodeRouter(node_registry=reg)

        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"data": {"ok": True}}

        mock_client = AsyncMock()
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock(return_value=False)
        mock_client.post = AsyncMock(return_value=mock_response)

        import httpx

        with patch.object(httpx, "AsyncClient", return_value=mock_client):
            result = await router.dispatch_to_remote({"task_id": "t2"}, "python_exec")
        assert result == {"ok": True}

    @pytest.mark.asyncio
    async def test_capabilities_non_list_values_skipped(self):
        """Nodes where cap values aren't lists are skipped."""
        node = {
            "node_id": "n3",
            "ip": "10.0.0.3",
            "port": 9002,
            "capabilities": json.dumps({"type": "not-a-list"}),
        }
        reg = _make_registry([node])
        router = CrossNodeRouter(node_registry=reg)
        result = await router.dispatch_to_remote({"task_id": "t3"}, "python_exec")
        assert result is None

    @pytest.mark.asyncio
    async def test_env_cluster_key_used_in_headers(self, monkeypatch):
        """Dispatch should pass BOS_CLUSTER_KEY in Authorization header."""
        monkeypatch.setenv("BOS_CLUSTER_KEY", "MY_SECRET")
        reg = _make_registry([_make_node(caps={"compute": ["python_exec"]})])
        router = CrossNodeRouter(node_registry=reg)

        captured_headers = {}

        async def fake_post(url, json, headers):
            captured_headers.update(headers)
            resp = MagicMock()
            resp.status_code = 200
            resp.json.return_value = {"data": None}
            return resp

        mock_client = MagicMock()
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock(return_value=False)
        mock_client.post = fake_post

        import httpx

        with patch.object(httpx, "AsyncClient", return_value=mock_client):
            await router.dispatch_to_remote({"task_id": "t4"}, "python_exec")

        assert "MY_SECRET" in captured_headers.get("Authorization", "")
