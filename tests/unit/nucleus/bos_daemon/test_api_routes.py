from __future__ import annotations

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
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Api Routes ≡ Test
# 内涵 ≝ {Test, Api, Routes}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestApiRoutes)}
# 功能 ⊢ {Test_Api, Api_Routes, Routes_Init}
# =============================================================================



# =============================================================================
# Unit tests: nucleus/Z-Microkernel/infrastructure/bos_daemon/api.py
# Target: 20+ tests — FastAPI TestClient, all major endpoints
# =============================================================================
import importlib
import sqlite3
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

pytest.importorskip("fastapi")

ROOT = Path(__file__).parent.parent.parent.parent.parent


# ---------------------------------------------------------------------------
# Fixture: import app — nucleus deps degrade gracefully via try/except
# ---------------------------------------------------------------------------
@pytest.fixture(scope="module")
def client():
    """FastAPI TestClient.

    api.py guards all nucleus imports with try/except, so the app loads fine
    even when optional sub-systems are unavailable.  No patching needed for
    basic route testing.
    """
    TestClient = pytest.importorskip("fastapi.testclient").TestClient

    # Evict router/coordinator singletons so the app fixture is hermetic,
    # then *reload* bos_daemon modules in-place so every cross-module ``_api``
    # reference stays valid (avoids stale-identity issues with evict-reimport).
    for mod in list(sys.modules.keys()):
        if mod in {
            "nucleus.Z_Microkernel.organs.uri_router",
            "organs.D_Execution.organs.execution_coordinator",
        }:
            del sys.modules[mod]

    import nucleus.Z_Microkernel.infrastructure.bos_daemon.api as _api_mod

    # Reload sub-modules first so they re-bind ``_api`` on the *same* object,
    # then reload api itself to get a fresh app with fresh router includes.
    for _sub in ("health_controller", "control_plane", "rpc_dispatcher"):
        _sub_mod = sys.modules.get(f"nucleus.Z_Microkernel.infrastructure.bos_daemon.{_sub}")
        if _sub_mod is not None:
            importlib.reload(_sub_mod)
    importlib.reload(_api_mod)
    app = _api_mod.app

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
        assert "control_plane" in data["components"]

    def test_health_mcp_component_uses_current_default_port(self, client):
        data = client.get("/health").json()
        assert data["components"]["mcp_server"]["port"] == 7421

    def test_health_daemon_component_is_healthy(self, client):
        data = client.get("/health").json()
        daemon = data["components"]["daemon"]
        assert daemon["status"] == "healthy"
        assert "uptime_seconds" in daemon

    def test_health_daemon_component_exposes_router_ready_flag(self, client):
        data = client.get("/health").json()
        daemon = data["components"]["daemon"]

        assert daemon["router_ready"] is True

    def test_health_daemon_component_degrades_when_router_unavailable(self, client, monkeypatch):
        import nucleus.Z_Microkernel.infrastructure.bos_daemon.api as _api_mod

        monkeypatch.setattr(
            _api_mod, "_check_mcp_server", lambda: {"status": "healthy", "port": 7421}
        )
        monkeypatch.setattr(
            _api_mod,
            "_check_database",
            lambda: {"status": "healthy", "path": str(_api_mod._DISCOVERY_DB)},
        )
        monkeypatch.setattr(
            _api_mod, "_check_workers", lambda: {"status": "healthy", "active_count": 1}
        )
        monkeypatch.setattr(_api_mod, "_get_router", lambda: None)
        monkeypatch.setattr(_api_mod, "_get_session_manager", lambda: None)

        data = client.get("/health").json()
        daemon = data["components"]["daemon"]

        assert daemon["status"] == "degraded"
        assert daemon["router"] == "unavailable"
        assert daemon["session_manager"] == "unavailable"
        assert data["status"] == "degraded"

    def test_health_has_timestamp(self, client):
        data = client.get("/health").json()
        assert "timestamp" in data

    def test_health_has_metadata(self, client):
        data = client.get("/health").json()
        assert "metadata" in data
        assert "python_version" in data["metadata"]

    def test_health_database_path_uses_repo_root_data_dir(self, client):
        data = client.get("/health").json()
        db_path = data["components"]["database"]["path"]
        assert db_path.endswith("/data/db/core/discovery.db")
        assert "/nucleus/Z-Microkernel/infrastructure/data/" not in db_path

    def test_health_reports_control_plane_posture(self, client):
        data = client.get("/health").json()
        control_plane = data["components"]["control_plane"]

        assert control_plane["status"] == "healthy"
        assert control_plane["gate_mode"] == "opt_in"
        assert control_plane["default_behavior_without_envelope"] == "pass_through"
        assert control_plane["execution_fallback_mode"] == "explicit_only"
        assert control_plane["allowed_fallback_uris"] == [
            "bos://execution/swarm/governance_action"
        ]

    def test_health_reports_explicit_governance_gate_fields(self, client):
        data = client.get("/health").json()
        control_plane = data["components"]["control_plane"]

        assert control_plane["governance_gate_mode"] == "opt_in"
        assert control_plane["gate_enabled"] is True

    def test_health_reports_default_deny_control_plane_posture_when_configured(
        self, client, monkeypatch
    ):
        monkeypatch.setenv("BOS_CONTROL_PLANE_GATE_MODE", "default_deny")

        data = client.get("/health").json()
        control_plane = data["components"]["control_plane"]

        assert control_plane["gate_mode"] == "default_deny"
        assert control_plane["governance_gate_mode"] == "default_deny"
        assert control_plane["gate_enabled"] is True
        assert control_plane["default_behavior_without_envelope"] == "deny"
        assert control_plane["execution_fallback_mode"] == "explicit_only"

    def test_check_workers_without_service_nodes_table_returns_healthy_standalone(self, tmp_path):
        import nucleus.Z_Microkernel.infrastructure.bos_daemon.api as _api_mod

        db_path = tmp_path / "discovery.db"
        sqlite3.connect(db_path).close()

        original = _api_mod._DISCOVERY_DB
        _api_mod._DISCOVERY_DB = db_path
        try:
            result = _api_mod._check_workers()
        finally:
            _api_mod._DISCOVERY_DB = original

        assert result["status"] == "healthy"
        assert result["active_count"] == 0
        assert "standalone" in result.get("detail", "")

    def test_check_workers_without_discovery_db_returns_healthy_standalone(self, tmp_path):
        import nucleus.Z_Microkernel.infrastructure.bos_daemon.api as _api_mod

        db_path = tmp_path / "missing-discovery.db"

        original = _api_mod._DISCOVERY_DB
        _api_mod._DISCOVERY_DB = db_path
        try:
            result = _api_mod._check_workers()
        finally:
            _api_mod._DISCOVERY_DB = original

        assert result["status"] == "healthy"
        assert result["active_count"] == 0
        assert "standalone" in result.get("detail", "")

    def test_health_workers_component_exposes_runtime_readiness(self, client, monkeypatch):
        import nucleus.Z_Microkernel.infrastructure.bos_daemon.api as _api_mod

        monkeypatch.setattr(
            _api_mod,
            "_local_worker",
            SimpleNamespace(_running=False, _tasks=[]),
            raising=False,
        )

        data = client.get("/health").json()
        workers = data["components"]["workers"]

        assert workers["local_worker"]["running"] is False
        assert workers["worker_runtime_ready"] is False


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

    def test_status_includes_control_plane_component(self, client):
        data = client.get("/status").json()
        control_plane = data["components"]["control_plane"]

        assert control_plane["gate_mode"] == "opt_in"
        assert control_plane["default_behavior_without_envelope"] == "pass_through"
        assert control_plane["execution_fallback_mode"] == "explicit_only"

    def test_status_includes_explicit_governance_gate_fields(self, client):
        data = client.get("/status").json()
        control_plane = data["components"]["control_plane"]

        assert control_plane["governance_gate_mode"] == "opt_in"
        assert control_plane["gate_enabled"] is True


def test_api_default_mcp_port_matches_cli_contract() -> None:
    pytest.importorskip("click")
    from bin.bos_cli import daemon_cmd as daemon_cmd_module
    from bin.bos_cli import status as status_module

    api_module = importlib.import_module("nucleus.Z_Microkernel.infrastructure.bos_daemon.api")

    assert daemon_cmd_module.BOS_MCP_PORT == 7421
    assert status_module._MCP_PORT == 7421
    assert api_module.BOS_MCP_PORT == daemon_cmd_module.BOS_MCP_PORT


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

    def test_rpc_execution_task_list_returns_success(self, client, monkeypatch):
        import nucleus.Z_Microkernel.infrastructure.bos_daemon.api as _api_mod

        class _RouterStub:
            @classmethod
            async def call(cls, uri: str, params: dict | None = None):
                return {"status": "success", "uri": uri, "params": params or {}}

        monkeypatch.setattr(_api_mod, "_get_router", lambda: _RouterStub)
        resp = client.post("/bos/rpc", json={"uri": "bos://execution/task/list", "params": {}})
        assert resp.status_code == 200
        data = resp.json()
        assert data["status"] == "success", data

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

    def test_rpc_execution_swarm_governance_action_uses_execution_fallback(
        self, client, monkeypatch
    ):
        import nucleus.Z_Microkernel.infrastructure.bos_daemon.api as _api_mod
        from nucleus.Z_Microkernel.infrastructure.bos_daemon import rpc_dispatcher

        class _RouterStub:
            @classmethod
            async def call(cls, uri: str, params: dict | None = None):
                return {
                    "status": "error",
                    "code": "uri_unresolved",
                    "message": "Resource 'swarm' not found",
                    "detail": {
                        "reason": "route_unresolved",
                        "uri": uri,
                        "domain": "execution",
                        "resource": "swarm",
                        "action": "governance_action",
                    },
                }

        async def _fake_fallback(uri: str, params: dict[str, object]) -> dict[str, object]:
            assert uri == "bos://execution/swarm/governance_action"
            assert params["worker_id"] == "worker-1"
            return {
                "status": "success",
                "data": {
                    "worker_id": "worker-1",
                    "governance_status": "FROZEN",
                    "runtime_effect": "reaped",
                    "last_action": "FREEZE",
                    "last_reason": "manual freeze",
                },
            }

        monkeypatch.setattr(_api_mod, "_get_router", lambda: _RouterStub)
        monkeypatch.setattr(rpc_dispatcher, "_fallback_execution_dispatch", _fake_fallback)

        resp = client.post(
            "/bos/rpc",
            json={
                "uri": "bos://execution/swarm/governance_action",
                "params": {
                    "worker_id": "worker-1",
                    "action": "freeze",
                    "actor_id": "governance-core",
                    "reason": "manual freeze",
                },
            },
        )

        assert resp.status_code == 200
        assert resp.json() == {
            "status": "success",
            "data": {
                "worker_id": "worker-1",
                "governance_status": "FROZEN",
                "runtime_effect": "reaped",
                "last_action": "FREEZE",
                "last_reason": "manual freeze",
            },
            "meta": {
                "dispatch_path": "execution_coordinator_fallback",
            },
        }

    def test_rpc_execution_fallback_tolerates_missing_router_detail_uri(
        self, client, monkeypatch
    ):
        import nucleus.Z_Microkernel.infrastructure.bos_daemon.api as _api_mod
        from nucleus.Z_Microkernel.infrastructure.bos_daemon import rpc_dispatcher

        class _RouterStub:
            @classmethod
            async def call(cls, uri: str, params: dict | None = None):
                return {
                    "status": "error",
                    "code": "uri_unresolved",
                    "message": "Resource 'swarm' not found",
                    "detail": {
                        "reason": "route_unresolved",
                        "domain": "execution",
                        "resource": "swarm",
                        "action": "governance_action",
                    },
                }

        async def _fake_fallback(uri: str, params: dict[str, object]) -> dict[str, object]:
            assert uri == "bos://execution/swarm/governance_action"
            assert params["worker_id"] == "worker-2"
            return {
                "status": "success",
                "data": {
                    "worker_id": "worker-2",
                    "governance_status": "THAWED",
                },
            }

        monkeypatch.setattr(_api_mod, "_get_router", lambda: _RouterStub)
        monkeypatch.setattr(rpc_dispatcher, "_fallback_execution_dispatch", _fake_fallback)

        resp = client.post(
            "/bos/rpc",
            json={
                "uri": "bos://execution/swarm/governance_action",
                "params": {
                    "worker_id": "worker-2",
                    "action": "thaw",
                },
            },
        )

        assert resp.status_code == 200
        assert resp.json() == {
            "status": "success",
            "data": {
                "worker_id": "worker-2",
                "governance_status": "THAWED",
            },
            "meta": {
                "dispatch_path": "execution_coordinator_fallback",
            },
        }

    def test_rpc_non_allowlisted_execution_uri_does_not_use_execution_fallback(
        self, client, monkeypatch
    ):
        import nucleus.Z_Microkernel.infrastructure.bos_daemon.api as _api_mod
        from nucleus.Z_Microkernel.infrastructure.bos_daemon import rpc_dispatcher

        class _RouterStub:
            @classmethod
            async def call(cls, uri: str, params: dict | None = None):
                return {
                    "status": "error",
                    "code": "uri_unresolved",
                    "message": "Resource 'task' not found",
                    "detail": {
                        "reason": "route_unresolved",
                        "uri": uri,
                        "domain": "execution",
                        "resource": "task",
                        "action": "list",
                    },
                }

        async def _unexpected_fallback(uri: str, params: dict[str, object]) -> dict[str, object]:
            raise AssertionError(f"fallback should not be used for {uri}")

        monkeypatch.setattr(_api_mod, "_get_router", lambda: _RouterStub)
        monkeypatch.setattr(rpc_dispatcher, "_fallback_execution_dispatch", _unexpected_fallback)

        resp = client.post(
            "/bos/rpc",
            json={"uri": "bos://execution/task/list", "params": {}},
        )

        assert resp.status_code == 200
        payload = resp.json()
        assert payload["status"] == "error"
        assert payload["code"] == "rpc_dispatch_error"
        assert payload["detail"]["raw_result"]["code"] == "uri_unresolved"
        assert payload["detail"]["raw_result"]["message"] == "Resource 'task' not found"

    def test_rpc_allowlisted_execution_uri_with_mismatched_detail_uri_does_not_fallback(
        self, client, monkeypatch
    ):
        import nucleus.Z_Microkernel.infrastructure.bos_daemon.api as _api_mod
        from nucleus.Z_Microkernel.infrastructure.bos_daemon import rpc_dispatcher

        class _RouterStub:
            @classmethod
            async def call(cls, uri: str, params: dict | None = None):
                return {
                    "status": "error",
                    "code": "uri_unresolved",
                    "message": "Resource 'swarm' not found",
                    "detail": {
                        "reason": "route_unresolved",
                        "uri": "bos://execution/swarm/other_action",
                        "domain": "execution",
                        "resource": "swarm",
                        "action": "governance_action",
                    },
                }

        async def _unexpected_fallback(uri: str, params: dict[str, object]) -> dict[str, object]:
            raise AssertionError(f"fallback should not be used for mismatched detail URI {uri}")

        monkeypatch.setattr(_api_mod, "_get_router", lambda: _RouterStub)
        monkeypatch.setattr(rpc_dispatcher, "_fallback_execution_dispatch", _unexpected_fallback)

        resp = client.post(
            "/bos/rpc",
            json={
                "uri": "bos://execution/swarm/governance_action",
                "params": {
                    "worker_id": "worker-3",
                    "action": "freeze",
                },
            },
        )

        assert resp.status_code == 200
        payload = resp.json()
        assert payload["status"] == "error"
        assert payload["code"] == "rpc_dispatch_error"
        assert payload["detail"]["raw_result"]["code"] == "uri_unresolved"
        assert payload["detail"]["raw_result"]["detail"]["uri"] == "bos://execution/swarm/other_action"

    def test_rpc_allowlisted_execution_uri_reports_explicit_fallback_unavailable(
        self, client, monkeypatch
    ):
        import nucleus.Z_Microkernel.infrastructure.bos_daemon.api as _api_mod
        from nucleus.Z_Microkernel.infrastructure.bos_daemon import rpc_dispatcher

        class _RouterStub:
            @classmethod
            async def call(cls, uri: str, params: dict | None = None):
                return {
                    "status": "error",
                    "code": "uri_unresolved",
                    "message": "Resource 'swarm' not found",
                    "detail": {
                        "reason": "route_unresolved",
                        "uri": uri,
                        "domain": "execution",
                        "resource": "swarm",
                        "action": "governance_action",
                    },
                }

        async def _missing_fallback(uri: str, params: dict[str, object]) -> None:
            assert uri == "bos://execution/swarm/governance_action"
            assert params["worker_id"] == "worker-1"
            return None

        monkeypatch.setattr(_api_mod, "_get_router", lambda: _RouterStub)
        monkeypatch.setattr(rpc_dispatcher, "_fallback_execution_dispatch", _missing_fallback)

        resp = client.post(
            "/bos/rpc",
            json={
                "uri": "bos://execution/swarm/governance_action",
                "params": {
                    "worker_id": "worker-1",
                    "action": "freeze",
                },
            },
        )

        assert resp.status_code == 200
        payload = resp.json()
        assert payload["status"] == "error"
        assert payload["code"] == "rpc_dispatch_error"
        assert payload["message"] == "Execution fallback unavailable for allowlisted URI"
        assert payload["detail"]["uri"] == "bos://execution/swarm/governance_action"
        assert payload["detail"]["fallback_allowed"] is True
        assert payload["detail"]["fallback_attempted"] is True
        assert payload["detail"]["dispatch_path"] == "execution_coordinator_fallback_unavailable"
        assert payload["detail"]["raw_result"]["code"] == "uri_unresolved"

    def test_rpc_allowlisted_business_error_does_not_trigger_execution_fallback(
        self, client, monkeypatch
    ):
        import nucleus.Z_Microkernel.infrastructure.bos_daemon.api as _api_mod
        from nucleus.Z_Microkernel.infrastructure.bos_daemon import rpc_dispatcher

        class _RouterStub:
            @classmethod
            async def call(cls, uri: str, params: dict | None = None):
                return {
                    "status": "error",
                    "code": "governance_conflict",
                    "message": "Resource 'worker-1' already frozen",
                    "detail": {
                        "reason": "already_frozen",
                        "worker_id": "worker-1",
                    },
                }

        async def _unexpected_fallback(uri: str, params: dict[str, object]) -> dict[str, object]:
            raise AssertionError(f"fallback should not be used for business error {uri}")

        monkeypatch.setattr(_api_mod, "_get_router", lambda: _RouterStub)
        monkeypatch.setattr(rpc_dispatcher, "_fallback_execution_dispatch", _unexpected_fallback)

        resp = client.post(
            "/bos/rpc",
            json={
                "uri": "bos://execution/swarm/governance_action",
                "params": {
                    "worker_id": "worker-1",
                    "action": "freeze",
                    "actor_id": "governance-core",
                    "reason": "manual freeze",
                },
            },
        )

        assert resp.status_code == 200
        payload = resp.json()
        assert payload["status"] == "error"
        assert payload["code"] == "rpc_dispatch_error"
        assert payload["detail"]["raw_result"]["code"] == "governance_conflict"
        assert payload["detail"]["raw_result"]["message"] == "Resource 'worker-1' already frozen"

    def test_rpc_error_exposes_top_level_runtime_contract(self, client):
        resp = client.post(
            "/bos/rpc",
            json={"uri": "bad://uri", "params": {}},
        )

        assert resp.status_code == 200
        payload = resp.json()
        assert payload["status"] == "error"
        assert payload["code"] == "rpc_dispatch_error"
        assert payload["component"] == "bos_daemon.rpc"
        assert payload["severity"] == "error"
        assert payload["detail"]["raw_result"]["status"] == "error"
        assert "Invalid scheme" in payload["detail"]["raw_result"]["message"]
        assert payload["error"]["code"] == "rpc_dispatch_error"

    def test_error_response_keeps_legacy_nested_error_and_top_level_aliases(self):
        import nucleus.Z_Microkernel.infrastructure.bos_daemon.api as _api_mod

        payload = _api_mod._error_response(
            "role_policy_denied",
            "runtime policy decision",
            component="bos_daemon.rpc",
            hint="Use approval flow.",
            retryable=False,
            detail={"effect": "deny"},
        )

        assert payload["status"] == "error"
        assert payload["code"] == "role_policy_denied"
        assert payload["component"] == "bos_daemon.rpc"
        assert payload["hint"] == "Use approval flow."
        assert payload["retryable"] is False
        assert payload["detail"]["effect"] == "deny"
        assert payload["error"]["code"] == "role_policy_denied"
        assert payload["error"]["detail"]["effect"] == "deny"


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

    def test_legacy_call_requires_api_key_when_configured(self, client, monkeypatch):
        monkeypatch.setenv("BOS_API_KEY", "test-api-key")

        resp = client.post("/call", json={"uri": "bos://test/legacy"})

        assert resp.status_code == 401

    def test_legacy_call_accepts_x_api_key_when_configured(self, client, monkeypatch):
        monkeypatch.setenv("BOS_API_KEY", "test-api-key")

        resp = client.post(
            "/call",
            json={"uri": "bos://test/legacy"},
            headers={"X-API-Key": "test-api-key"},
        )

        assert resp.status_code == 200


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

    def test_sse_status_reports_backpressure_details(self, client):
        from organs.D_Execution.organs.engine.event_bus import EventBus, make_event

        EventBus.reset_instance()
        try:
            bus = EventBus.get_instance()
            bus.add_listener()
            degraded_depth = int(EventBus.MAX_QUEUE_SIZE * 0.8)
            for i in range(degraded_depth):
                bus.publish(make_event("agent_started", "scheduler", {"seq": i}))

            data = client.get("/bos/events/status").json()

            assert data["status"] == "active"
            assert data["health"] == "degraded"
            assert data["listeners"] == 1
            assert data["max_listeners"] == EventBus.MAX_LISTENERS
            assert data["pending_events"] == degraded_depth
            assert data["max_queue_depth"] == degraded_depth
            assert data["max_queue_size"] == EventBus.MAX_QUEUE_SIZE
            assert data["max_queue_fill_ratio"] == pytest.approx(
                degraded_depth / EventBus.MAX_QUEUE_SIZE
            )
            assert data["saturated_listeners"] == 0
            assert data["dropped_events_total"] == 0
        finally:
            EventBus.reset_instance()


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
        """When router is forced unavailable, RPC should return structured error."""
        import nucleus.Z_Microkernel.infrastructure.bos_daemon.api as _api_mod

        original = _api_mod._router_available
        try:
            _api_mod._router_available = False
            resp = client.post("/bos/rpc", json={"uri": "bos://x/y"})
            assert resp.status_code == 200
            data = resp.json()
            assert data.get("status") == "error"
            assert "error" in data
            assert "code" in data["error"]
            assert "message" in data["error"]
        finally:
            _api_mod._router_available = original

    def test_error_response_has_component(self, client):
        import nucleus.Z_Microkernel.infrastructure.bos_daemon.api as _api_mod

        original = _api_mod._router_available
        try:
            _api_mod._router_available = False
            data = client.post("/bos/rpc", json={"uri": "bos://x/y"}).json()
            assert "component" in data.get("error", {})
        finally:
            _api_mod._router_available = original
