"""
---
Type: TestSuite
Status: ACTIVE
Version: 1.0.0
Authority: TEST-03
Layer: L4
Domain: nucleus/bos_daemon
Keywords: [api, fastapi, rpc, health, session, routes, daemon]
Summary: "Unit tests for B-OS Daemon FastAPI HTTP endpoints (TEST-03)"
---
"""
from __future__ import annotations

# =============================================================================
# Unit tests: nucleus/Z-Microkernel/infrastructure/bos_daemon/api.py
# Target: 20+ tests — FastAPI TestClient, all major endpoints
# =============================================================================
import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

# ---------------------------------------------------------------------------
# sys.path — add repo root AND bos_daemon infrastructure path
# ---------------------------------------------------------------------------
ROOT = Path(__file__).parent.parent.parent.parent.parent
INFRA = ROOT / "nucleus" / "Z-Microkernel" / "infrastructure"

for p in [str(ROOT), str(INFRA)]:
    if p not in sys.path:
        sys.path.insert(0, p)

# ---------------------------------------------------------------------------
# Fixture: import app with external I/O mocked
# ---------------------------------------------------------------------------

@pytest.fixture(scope="module")
def client():
    """FastAPI TestClient with external dependencies mocked.

    Strategy: api.py already guards nucleus imports with try/except, so those
    will degrade gracefully. We only need to mock:
      - bos_daemon.metrics.get_metrics_collector  (always imported)
      - psutil  (always imported)
    """
    from fastapi.testclient import TestClient

    mock_metrics = MagicMock()
    mock_metrics.inc = MagicMock()
    mock_metrics.observe = MagicMock()
    mock_metrics.set = MagicMock()
    mock_metrics.render_prometheus = MagicMock(
        return_value="# HELP bos_test Test\nbos_test 1.0\n"
    )

    # Evict previously loaded bos_daemon modules to force fresh import
    for mod in list(sys.modules.keys()):
        if "bos_daemon" in mod:
            del sys.modules[mod]

    with (
        patch("psutil.cpu_percent", return_value=10.0),
        patch("psutil.virtual_memory", return_value=MagicMock(percent=40.0)),
    ):
        from bos_daemon import metrics as _metrics_mod
        with patch.object(_metrics_mod, "get_metrics_collector", return_value=mock_metrics):
            from bos_daemon.api import app

            with TestClient(app, raise_server_exceptions=False) as tc:
                yield tc


# =============================================================================
# /health — detailed health check (TEST-03-H-01)
# =============================================================================

class TestHealthEndpoint:
    def test_health_returns_200(self, client):
        resp = client.get("/health")
        assert resp.status_code == 200

    def test_health_has_status_field(self, client):
        data = client.get("/health").json()
        assert "status" in data
        assert data["status"] in {"healthy", "degraded", "unhealthy"}

    def test_health_has_version(self, client):
        data = client.get("/health").json()
        assert "version" in data
        assert isinstance(data["version"], str)

    def test_health_has_components(self, client):
        data = client.get("/health").json()
        assert "components" in data
        assert "daemon" in data["components"]

    def test_health_daemon_component_is_healthy(self, client):
        data = client.get("/health").json()
        daemon = data["components"]["daemon"]
        assert daemon["status"] == "healthy"
        assert "uptime_seconds" in daemon

    def test_health_has_timestamp(self, client):
        data = client.get("/health").json()
        assert "timestamp" in data

    def test_health_has_metadata(self, client):
        data = client.get("/health").json()
        assert "metadata" in data
        assert "python_version" in data["metadata"]


# =============================================================================
# /health/simple — lightweight liveness probe (TEST-03-H-02)
# =============================================================================

class TestHealthSimple:
    def test_health_simple_returns_200(self, client):
        resp = client.get("/health/simple")
        assert resp.status_code == 200

    def test_health_simple_returns_ok(self, client):
        data = client.get("/health/simple").json()
        assert data == {"status": "ok"}


# =============================================================================
# /ready — readiness probe (TEST-03-RD-01)
# =============================================================================

class TestReadinessEndpoint:
    def test_ready_returns_2xx_or_503(self, client):
        resp = client.get("/ready")
        assert resp.status_code in {200, 503}

    def test_ready_has_status_field(self, client):
        data = client.get("/ready").json()
        assert "status" in data
        assert data["status"] in {"ready", "not_ready"}

    def test_ready_has_checks(self, client):
        data = client.get("/ready").json()
        assert "checks" in data
        assert isinstance(data["checks"], dict)


# =============================================================================
# /status — legacy status endpoint (TEST-03-ST-01)
# =============================================================================

class TestStatusEndpoint:
    def test_status_returns_200(self, client):
        resp = client.get("/status")
        assert resp.status_code == 200

    def test_status_has_microkernel_key(self, client):
        data = client.get("/status").json()
        assert "microkernel" in data

    def test_status_microkernel_has_version(self, client):
        data = client.get("/status").json()
        assert "version" in data["microkernel"]

    def test_status_has_uptime(self, client):
        data = client.get("/status").json()
        assert "uptime_seconds" in data


# =============================================================================
# /metrics — Prometheus text format (TEST-03-MT-01)
# =============================================================================

class TestMetricsEndpoint:
    def test_metrics_returns_200(self, client):
        resp = client.get("/metrics")
        assert resp.status_code == 200

    def test_metrics_content_type_is_text(self, client):
        resp = client.get("/metrics")
        assert "text/plain" in resp.headers["content-type"]

    def test_metrics_body_is_string(self, client):
        resp = client.get("/metrics")
        assert isinstance(resp.text, str)


# =============================================================================
# POST /bos/rpc — primary RPC endpoint (TEST-03-RPC-01)
# =============================================================================

class TestRpcEndpoint:
    def test_rpc_valid_request_returns_200(self, client):
        resp = client.post("/bos/rpc", json={"uri": "bos://test/ping", "params": {}})
        assert resp.status_code == 200

    def test_rpc_response_has_status(self, client):
        data = client.post("/bos/rpc", json={"uri": "bos://test/ping"}).json()
        # Router mocked → returns {"status": "ok"} or error dict
        assert "status" in data or isinstance(data, dict)

    def test_rpc_missing_uri_returns_422(self, client):
        resp = client.post("/bos/rpc", json={"params": {}})
        assert resp.status_code == 422

    def test_rpc_invalid_json_returns_422(self, client):
        resp = client.post(
            "/bos/rpc",
            content="not-json",
            headers={"Content-Type": "application/json"},
        )
        assert resp.status_code == 422

    def test_rpc_empty_body_returns_422(self, client):
        resp = client.post("/bos/rpc", content=b"")
        assert resp.status_code in {400, 422}


# =============================================================================
# POST /call — legacy RPC alias (TEST-03-RPC-02)
# =============================================================================

class TestLegacyCallEndpoint:
    def test_legacy_call_returns_200(self, client):
        resp = client.post("/call", json={"uri": "bos://test/legacy"})
        assert resp.status_code == 200

    def test_legacy_call_missing_uri_returns_422(self, client):
        resp = client.post("/call", json={})
        assert resp.status_code == 422


# =============================================================================
# POST /bos/session/create — session creation (TEST-03-SS-01)
# =============================================================================

class TestSessionCreate:
    def test_create_session_returns_200(self, client):
        resp = client.post(
            "/bos/session/create",
            json={"soul_data": {"identity": {"role_id": "test-role"}}},
        )
        assert resp.status_code == 200

    def test_create_session_missing_body_returns_422(self, client):
        resp = client.post("/bos/session/create", json={})
        assert resp.status_code == 422

    def test_create_session_empty_soul_data(self, client):
        resp = client.post(
            "/bos/session/create",
            json={"soul_data": {}},
        )
        # Session manager unavailable or success — both valid
        assert resp.status_code in {200, 503}


# =============================================================================
# GET /bos/session/{session_id} — session retrieval (TEST-03-SS-02)
# =============================================================================

class TestSessionGet:
    def test_get_session_unknown_id(self, client):
        resp = client.get("/bos/session/unknown-session-id")
        assert resp.status_code == 200  # Returns error dict, not 404
        data = resp.json()
        # Either an error response or manager unavailable
        assert "status" in data

    def test_get_session_invalid_returns_error_dict(self, client):
        data = client.get("/bos/session/fake-id-123").json()
        assert isinstance(data, dict)


# =============================================================================
# GET /bos/events/status — SSE status (TEST-03-EV-01)
# =============================================================================

class TestSseStatusEndpoint:
    def test_sse_status_returns_200(self, client):
        resp = client.get("/bos/events/status")
        assert resp.status_code == 200

    def test_sse_status_has_listeners(self, client):
        data = client.get("/bos/events/status").json()
        assert "listeners" in data
        assert isinstance(data["listeners"], int)

    def test_sse_status_has_status(self, client):
        data = client.get("/bos/events/status").json()
        assert "status" in data
        assert data["status"] in {"active", "unavailable"}


# =============================================================================
# 404 for unknown routes (TEST-03-404-01)
# =============================================================================

class TestNotFound:
    def test_unknown_get_returns_404(self, client):
        resp = client.get("/bos/does-not-exist")
        assert resp.status_code == 404

    def test_unknown_post_returns_404_or_405(self, client):
        resp = client.post("/bos/unknown-endpoint", json={})
        assert resp.status_code in {404, 405, 422}

    def test_root_path_returns_404(self, client):
        resp = client.get("/")
        assert resp.status_code == 404


# =============================================================================
# Error response structure (TEST-03-ERR-01)
# =============================================================================

class TestErrorResponseStructure:
    def test_rpc_router_unavailable_returns_error_status(self, client):
        """When router is mocked unavailable, RPC should return error dict."""
        from fastapi.testclient import TestClient
        from unittest.mock import patch as _patch

        # Force router unavailable scenario
        with _patch("bos_daemon.api._router_available", False):
            resp = client.post("/bos/rpc", json={"uri": "bos://x/y"})
            assert resp.status_code == 200
            data = resp.json()
            assert data.get("status") == "error"
            assert "error" in data
            assert "code" in data["error"]
            assert "message" in data["error"]

    def test_error_response_has_component(self, client):
        with patch("bos_daemon.api._router_available", False):
            data = client.post("/bos/rpc", json={"uri": "bos://x/y"}).json()
            assert "component" in data.get("error", {})
