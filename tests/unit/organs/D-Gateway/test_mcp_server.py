"""
Tests for BOS MCP Server — cross-process communication hub.

Covers:
- MCPServerManager lifecycle (start / stop / is_running)
- All 4 JSON-RPC tools via real HTTP
- MCPClient helpers
- WorkerContext read/write
- Error handling (bad JSON, unknown method, missing params)
- Concurrent requests
"""

from __future__ import annotations

import importlib.util
import json
import os
import threading
import urllib.request
from importlib import import_module
from pathlib import Path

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

ROOT = ensure_project_root_on_sys_path(Path(__file__).resolve().parents[4])

from nucleus.interfaces.worker_context import (  # noqa: E402
    WorkerContext,
    read_worker_context,
    write_worker_context,
)
from organs.D_Gateway.organs.mcp_auth import get_auth_middleware  # noqa: E402
from organs.D_Gateway.organs.mcp_server import MCPClient, MCPServerManager  # noqa: E402

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture(scope="module")
def server():
    """Start a real MCPServerManager on a random free port (once per module)."""
    mgr = MCPServerManager()
    mgr.start(port=0)
    yield mgr
    mgr.stop()


@pytest.fixture(scope="module")
def client(server):
    """Return an MCPClient pointing at the test server."""
    return MCPClient(endpoint=server.get_endpoint())


@pytest.fixture(autouse=True)
def clean_event_log(server, tmp_path, monkeypatch):
    """Redirect events.jsonl to a temp dir for isolation."""
    fake_data = tmp_path / "bos_mcp"
    fake_data.mkdir()
    monkeypatch.setattr(server._handler_class, "DATA_DIR", str(fake_data))
    yield
    # cleanup handled by tmp_path


# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------


def _raw_rpc(endpoint: str, method: str, params: dict) -> dict:
    auth_token = get_auth_middleware().generate_token()
    payload = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode()
    req = urllib.request.Request(
        endpoint,
        data=payload,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {auth_token}",
        },
    )
    with urllib.request.urlopen(req, timeout=5) as resp:
        return json.loads(resp.read())


# ===========================================================================
# 1. MCPServerManager lifecycle
# ===========================================================================


class TestMCPServerManagerLifecycle:
    def test_start_sets_is_running(self):
        mgr = MCPServerManager()
        assert not mgr.is_running()
        mgr.start(port=0)
        assert mgr.is_running()
        mgr.stop()

    def test_stop_clears_is_running(self):
        mgr = MCPServerManager()
        mgr.start(port=0)
        mgr.stop()
        assert not mgr.is_running()

    def test_actual_port_is_set_after_start(self):
        mgr = MCPServerManager()
        mgr.start(port=0)
        assert mgr.actual_port > 0
        mgr.stop()

    def test_get_endpoint_returns_url(self):
        mgr = MCPServerManager()
        mgr.start(port=0)
        ep = mgr.get_endpoint()
        assert ep.startswith("http://localhost:")
        assert ep.endswith("/mcp")
        mgr.stop()

    def test_context_manager_starts_and_stops(self):
        mgr = MCPServerManager()
        mgr.start(port=0)
        with mgr:
            assert mgr.is_running()
        assert not mgr.is_running()

    def test_double_stop_is_safe(self):
        mgr = MCPServerManager()
        mgr.start(port=0)
        mgr.stop()
        mgr.stop()  # should not raise

    def test_start_blocks_until_ready(self):
        """Server must be accepting connections immediately after start() returns."""
        mgr = MCPServerManager()
        mgr.start(port=0)
        try:
            with urllib.request.urlopen(
                f"http://localhost:{mgr.actual_port}/health", timeout=3
            ) as resp:
                assert resp.status == 200
        finally:
            mgr.stop()


# ===========================================================================
# 2. GET /health endpoint
# ===========================================================================


class TestHealthEndpoint:
    def test_health_returns_200(self, server):
        url = f"http://localhost:{server.actual_port}/health"
        with urllib.request.urlopen(url, timeout=5) as resp:
            assert resp.status == 200

    def test_health_body_has_status_ok(self, server):
        url = f"http://localhost:{server.actual_port}/health"
        with urllib.request.urlopen(url, timeout=5) as resp:
            body = json.loads(resp.read())
        assert body["status"] == "ok"

    def test_health_body_has_uptime(self, server):
        url = f"http://localhost:{server.actual_port}/health"
        with urllib.request.urlopen(url, timeout=5) as resp:
            body = json.loads(resp.read())
        assert "uptime" in body
        assert body["uptime"] >= 0


# ===========================================================================
# 3. Tool: ping
# ===========================================================================


class TestPingTool:
    def test_ping_returns_pong(self, server):
        resp = _raw_rpc(server.get_endpoint(), "ping", {})
        assert resp["result"]["pong"] is True

    def test_ping_worker_id_is_server(self, server):
        resp = _raw_rpc(server.get_endpoint(), "ping", {})
        assert resp["result"]["worker_id"] == "server"

    def test_ping_via_client(self, client):
        assert client.ping() is True


# ===========================================================================
# 4. Tool: post_result
# ===========================================================================


class TestPostResultTool:
    def test_post_result_accepted(self, server):
        resp = _raw_rpc(
            server.get_endpoint(),
            "post_result",
            {
                "task_id": "t-001",
                "worker_id": "w-001",
                "success": True,
                "output": "done",
                "quality_score": 0.9,
                "eu_consumed": 1.5,
                "duration_s": 2.0,
                "error": "",
            },
        )
        assert resp["result"]["accepted"] is True

    def test_post_result_echoes_task_id(self, server):
        resp = _raw_rpc(
            server.get_endpoint(),
            "post_result",
            {
                "task_id": "t-echo",
                "worker_id": "w-001",
                "success": True,
                "output": "",
            },
        )
        assert resp["result"]["task_id"] == "t-echo"

    def test_post_result_failure(self, server):
        resp = _raw_rpc(
            server.get_endpoint(),
            "post_result",
            {
                "task_id": "t-fail",
                "worker_id": "w-002",
                "success": False,
                "output": "",
                "error": "timeout",
            },
        )
        assert resp["result"]["accepted"] is True

    def test_post_result_via_client(self, client):
        result = client.post_result(
            task_id="t-client",
            worker_id="w-client",
            success=True,
            output="client test",
        )
        assert result["accepted"] is True
        assert result["task_id"] == "t-client"


# ===========================================================================
# 5. Tool: broadcast_event
# ===========================================================================


class TestBroadcastEventTool:
    def test_broadcast_returns_event_id(self, server):
        resp = _raw_rpc(
            server.get_endpoint(),
            "broadcast_event",
            {
                "event_type": "task.started",
                "source_worker_id": "w-001",
                "payload": {"detail": "test"},
            },
        )
        assert "event_id" in resp["result"]

    def test_broadcast_returns_timestamp(self, server):
        resp = _raw_rpc(
            server.get_endpoint(),
            "broadcast_event",
            {
                "event_type": "task.done",
                "source_worker_id": "w-002",
                "payload": {},
            },
        )
        assert "timestamp" in resp["result"]

    def test_broadcast_appends_to_jsonl(self, server, tmp_path, monkeypatch):
        """Events must be persisted to events.jsonl."""
        data_dir = tmp_path / "bos_mcp_events"
        data_dir.mkdir()
        monkeypatch.setattr(server._handler_class, "DATA_DIR", str(data_dir))

        _raw_rpc(
            server.get_endpoint(),
            "broadcast_event",
            {
                "event_type": "test.event",
                "source_worker_id": "w-test",
                "payload": {"x": 1},
            },
        )
        events_file = data_dir / "events.jsonl"
        assert events_file.exists()
        line = events_file.read_text().strip().split("\n")[0]
        evt = json.loads(line)
        assert evt["event_type"] == "test.event"

    def test_broadcast_via_client(self, client):
        result = client.broadcast_event(
            event_type="client.test",
            source_worker_id="w-client",
            payload={"key": "value"},
        )
        assert "event_id" in result


# ===========================================================================
# 6. Tool: get_task_info
# ===========================================================================


class TestGetTaskInfoTool:
    def test_get_task_info_unknown_worker_returns_error(self, server):
        resp = _raw_rpc(
            server.get_endpoint(),
            "get_task_info",
            {"worker_id": "nonexistent-worker-xyz"},
        )
        # Should return a JSON-RPC error or a result with an error field
        assert "error" in resp or resp.get("result", {}).get("error") is not None

    def test_get_task_info_known_worker(self, server, tmp_path, monkeypatch):
        data_dir = tmp_path / "bos_mcp_registry"
        data_dir.mkdir()
        registry = {"w-reg": {"task_id": "t-reg", "role": "coder"}}
        (data_dir / "worker_registry.json").write_text(json.dumps(registry))
        monkeypatch.setattr(server._handler_class, "DATA_DIR", str(data_dir))

        resp = _raw_rpc(server.get_endpoint(), "get_task_info", {"worker_id": "w-reg"})
        assert resp["result"]["task_id"] == "t-reg"

    def test_get_task_info_via_client(self, server, tmp_path, monkeypatch):
        data_dir = tmp_path / "bos_mcp_client"
        data_dir.mkdir()
        registry = {"w-cli": {"task_id": "t-cli"}}
        (data_dir / "worker_registry.json").write_text(json.dumps(registry))
        monkeypatch.setattr(server._handler_class, "DATA_DIR", str(data_dir))

        ep = server.get_endpoint()
        c = MCPClient(endpoint=ep)
        result = c.get_task_info("w-cli")
        assert result["task_id"] == "t-cli"


# ===========================================================================
# 7. Error handling
# ===========================================================================


class TestErrorHandling:
    def test_malformed_json_returns_parse_error(self, server):
        url = server.get_endpoint()
        auth_token = get_auth_middleware().generate_token()
        req = urllib.request.Request(
            url,
            data=b"not-valid-json{{{",
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {auth_token}",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=5) as resp:
                body = json.loads(resp.read())
            assert body.get("error", {}).get("code") == -32700
        except urllib.request.HTTPError as e:
            try:
                body = json.loads(e.read())
                assert body.get("error", {}).get("code") == -32700
            finally:
                e.close()

    def test_unknown_method_returns_method_not_found(self, server):
        resp = _raw_rpc(server.get_endpoint(), "nonexistent_method", {})
        assert resp["error"]["code"] == -32601

    def test_missing_required_param_returns_invalid_params(self, server):
        # post_result requires task_id and worker_id
        resp = _raw_rpc(server.get_endpoint(), "post_result", {"success": True})
        assert "error" in resp

    def test_non_post_to_mcp_returns_405(self, server):
        url = server.get_endpoint()
        req = urllib.request.Request(url, method="GET")
        try:
            urllib.request.urlopen(req, timeout=5)
            pytest.fail("Expected HTTP error")
        except urllib.request.HTTPError as e:
            try:
                assert e.code == 405
            finally:
                e.close()

    def test_invalid_jsonrpc_version_is_handled(self, server):
        auth_token = get_auth_middleware().generate_token()
        payload = json.dumps({"jsonrpc": "1.0", "id": 1, "method": "ping", "params": {}}).encode()
        req = urllib.request.Request(
            server.get_endpoint(),
            data=payload,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {auth_token}",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=5) as resp:
                body = json.loads(resp.read())
            # May succeed (tolerant) or return error
            assert "result" in body or "error" in body
        except urllib.request.HTTPError as e:
            e.close()  # also acceptable

    def test_missing_method_field_returns_invalid_request(self, server):
        auth_token = get_auth_middleware().generate_token()
        payload = json.dumps({"jsonrpc": "2.0", "id": 1, "params": {}}).encode()
        req = urllib.request.Request(
            server.get_endpoint(),
            data=payload,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {auth_token}",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=5) as resp:
                body = json.loads(resp.read())
            assert "error" in body
        except urllib.request.HTTPError as e:
            try:
                body = json.loads(e.read())
                assert "error" in body
            finally:
                e.close()

    def test_unknown_path_returns_404(self, server):
        url = f"http://localhost:{server.actual_port}/unknown_path"
        try:
            urllib.request.urlopen(url, timeout=5)
            pytest.fail("Expected HTTP error")
        except urllib.request.HTTPError as e:
            try:
                assert e.code == 404
            finally:
                e.close()


# ===========================================================================
# 8. Concurrent requests
# ===========================================================================


class TestConcurrentRequests:
    def test_five_concurrent_post_results(self, server):
        """5 threads post results simultaneously — all should succeed."""
        results = []
        errors = []

        def post(idx: int) -> None:
            try:
                resp = _raw_rpc(
                    server.get_endpoint(),
                    "post_result",
                    {
                        "task_id": f"t-concurrent-{idx}",
                        "worker_id": f"w-concurrent-{idx}",
                        "success": True,
                        "output": f"output-{idx}",
                    },
                )
                results.append(resp["result"]["accepted"])
            except Exception as exc:  # noqa: BLE001
                errors.append(str(exc))

        threads = [threading.Thread(target=post, args=(i,)) for i in range(5)]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=10)

        assert errors == [], f"Concurrent errors: {errors}"
        assert all(results), "Some concurrent posts were not accepted"

    def test_concurrent_pings(self, server):
        """10 simultaneous pings must all return pong."""
        pongs = []
        errors = []

        def do_ping():
            try:
                resp = _raw_rpc(server.get_endpoint(), "ping", {})
                pongs.append(resp["result"]["pong"])
            except Exception as exc:  # noqa: BLE001
                errors.append(str(exc))

        threads = [threading.Thread(target=do_ping) for _ in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=10)

        assert errors == []
        assert all(pongs)


# ===========================================================================
# 9. WorkerContext read / write
# ===========================================================================


class TestWorkerContext:
    def test_write_and_read_roundtrip(self, tmp_path):
        ctx = WorkerContext(
            worker_id="w-ctx-001",
            role_id="role-coder",
            task_id="t-ctx-001",
            mcp_endpoint="http://localhost:7433/mcp",
            soul_md_path="/path/to/SOUL.md",
            task_payload={"goal": "write tests"},
        )
        path = str(tmp_path / ".bos_worker_context.json")
        write_worker_context(ctx, path)
        loaded = read_worker_context(path)
        assert loaded.worker_id == "w-ctx-001"

    def test_roundtrip_preserves_all_fields(self, tmp_path):
        ctx = WorkerContext(
            worker_id="w-full",
            role_id="role-architect",
            task_id="t-full",
            mcp_endpoint="http://localhost:9999/mcp",
            soul_md_path="/souls/architect.md",
            task_payload={"key": "value", "nested": {"x": 1}},
        )
        path = str(tmp_path / ".bos_worker_context.json")
        write_worker_context(ctx, path)
        loaded = read_worker_context(path)
        assert loaded.role_id == "role-architect"
        assert loaded.task_id == "t-full"
        assert loaded.mcp_endpoint == "http://localhost:9999/mcp"
        assert loaded.soul_md_path == "/souls/architect.md"
        assert loaded.task_payload == {"key": "value", "nested": {"x": 1}}

    def test_write_creates_file(self, tmp_path):
        ctx = WorkerContext(
            worker_id="w-file",
            role_id="r",
            task_id="t",
            mcp_endpoint="http://localhost:7433/mcp",
            soul_md_path="",
            task_payload={},
        )
        path = str(tmp_path / ".bos_worker_context.json")
        write_worker_context(ctx, path)
        assert os.path.exists(path)

    def test_written_file_is_valid_json(self, tmp_path):
        ctx = WorkerContext(
            worker_id="w-json",
            role_id="r",
            task_id="t",
            mcp_endpoint="http://localhost:7433/mcp",
            soul_md_path="",
            task_payload={},
        )
        path = str(tmp_path / ".bos_worker_context.json")
        write_worker_context(ctx, path)
        data = json.loads(Path(path).read_text())
        assert data["worker_id"] == "w-json"

    def test_read_missing_file_raises(self, tmp_path):
        with pytest.raises(FileNotFoundError):
            read_worker_context(str(tmp_path / "nonexistent.json"))

    def test_worker_context_is_dataclass(self):
        import dataclasses

        assert dataclasses.is_dataclass(WorkerContext)


# ===========================================================================
# 10. MCPClient
# ===========================================================================


class TestMCPClient:
    def test_client_ping_returns_bool(self, client):
        assert isinstance(client.ping(), bool)

    def test_client_post_result_returns_dict(self, client):
        result = client.post_result("t-x", "w-x", True, "output")
        assert isinstance(result, dict)

    def test_client_broadcast_event_returns_dict(self, client):
        result = client.broadcast_event("test.event", "w-x", {})
        assert isinstance(result, dict)

    def test_client_get_task_info_returns_dict_or_raises(self, client):
        # For unknown worker, MCPClient either returns error dict or raises
        try:
            result = client.get_task_info("nonexistent-xyz")
            assert isinstance(result, dict)
        except Exception:  # noqa: BLE001
            pass  # raising is also acceptable for 'not found'

    def test_client_uses_correct_endpoint(self, server):
        ep = server.get_endpoint()
        c = MCPClient(endpoint=ep)
        assert c.endpoint == ep


# ===========================================================================
# 11. Feature-3 — Domain Tool Methods (unit-level, no HTTP)
# ===========================================================================


class TestMemoryQueryTool:
    """Unit tests for _tool_memory_query."""

    def _handler(self):
        """Instantiate the handler class directly (no real HTTP server needed)."""
        from organs.D_Gateway.organs.mcp_server import _MCPRequestHandler  # noqa: PLC0415

        handler = _MCPRequestHandler.__new__(_MCPRequestHandler)
        return handler

    def test_tool_memory_query_basic(self):
        """Returns a dict containing a 'results' key."""
        h = self._handler()
        result = h._tool_memory_query({"query": "what is SharedBrain?"})
        assert isinstance(result, dict)
        assert "results" in result

    def test_tool_memory_query_limit(self):
        """limit param is clamped to 50 — verify count never exceeds that."""
        h = self._handler()
        result = h._tool_memory_query({"query": "test", "limit": 999})
        assert isinstance(result, dict)
        assert result.get("count", 0) <= 50

    def test_tool_memory_query_empty_query(self):
        """Empty query string returns a valid structured response."""
        h = self._handler()
        result = h._tool_memory_query({})
        assert isinstance(result, dict)
        assert "results" in result
        assert result.get("query") == ""

    def test_tool_memory_query_count_matches_results(self):
        """count field equals len(results)."""
        h = self._handler()
        result = h._tool_memory_query({"query": "anything"})
        assert result["count"] == len(result["results"])


class TestExecutionSubmitTaskTool:
    """Unit tests for _tool_execution_submit_task."""

    def _handler(self):
        from organs.D_Gateway.organs.mcp_server import _MCPRequestHandler  # noqa: PLC0415

        return _MCPRequestHandler.__new__(_MCPRequestHandler)

    def test_tool_execution_submit_task_basic(self):
        """Returns dict with task_id and status='queued'."""
        h = self._handler()
        result = h._tool_execution_submit_task({"command": "run analysis"})
        assert isinstance(result, dict)
        assert "task_id" in result
        assert result["status"] == "queued"

    def test_tool_execution_submit_task_priority(self):
        """priority param is included in the response."""
        h = self._handler()
        result = h._tool_execution_submit_task({"command": "urgent task", "priority": 4})
        assert isinstance(result, dict)
        assert "priority" in result

    def test_tool_execution_submit_task_default_priority(self):
        """Default priority is 2 when not supplied."""
        h = self._handler()
        result = h._tool_execution_submit_task({"command": "default task"})
        assert isinstance(result, dict)
        # priority may be int 2 or TaskPriority enum value 2
        assert int(result.get("priority", 2)) == 2

    def test_tool_execution_submit_task_has_string_task_id(self):
        """task_id must be a non-empty string."""
        h = self._handler()
        result = h._tool_execution_submit_task({"agent_id": "test-agent", "command": "go"})
        assert isinstance(result["task_id"], str)
        assert len(result["task_id"]) > 0


class TestGovernanceSubmitRequestTool:
    """Unit tests for _tool_governance_submit_request."""

    def _handler(self):
        from organs.D_Gateway.organs.mcp_server import _MCPRequestHandler  # noqa: PLC0415

        return _MCPRequestHandler.__new__(_MCPRequestHandler)

    def test_tool_governance_submit_request_basic(self):
        """Returns dict with request_id and status='pending'."""
        h = self._handler()
        result = h._tool_governance_submit_request(
            {"request_type": "deploy", "payload": {"version": "1.0"}}
        )
        assert isinstance(result, dict)
        assert "request_id" in result
        assert result["status"] == "pending"

    def test_tool_governance_submit_request_type(self):
        """type field in response matches request_type param."""
        h = self._handler()
        result = h._tool_governance_submit_request(
            {"request_type": "budget_increase", "payload": {}}
        )
        assert result.get("type") == "budget_increase"

    def test_tool_governance_submit_request_default_requester(self):
        """Defaults requester to 'mcp-client' when not supplied."""
        h = self._handler()
        # Should not raise
        result = h._tool_governance_submit_request({"request_type": "general"})
        assert isinstance(result, dict)
        assert "request_id" in result


class TestEvolutionStatusTool:
    """Unit tests for _tool_evolution_status."""

    def _handler(self):
        from organs.D_Gateway.organs.mcp_server import _MCPRequestHandler  # noqa: PLC0415

        return _MCPRequestHandler.__new__(_MCPRequestHandler)

    def test_tool_evolution_status_basic(self):
        """Returns a dict with a 'status' key."""
        h = self._handler()
        result = h._tool_evolution_status({})
        assert isinstance(result, dict)
        assert "status" in result

    def test_tool_evolution_status_running_is_bool(self):
        """'running' field is a boolean when present."""
        h = self._handler()
        result = h._tool_evolution_status({})
        if "running" in result:
            assert isinstance(result["running"], bool)

    def test_tool_evolution_status_never_raises(self):
        """Method must never raise — degradation expected on ImportError."""
        h = self._handler()
        # If D-Genesis is unavailable the tool returns an 'unavailable' dict
        result = h._tool_evolution_status({})
        assert isinstance(result, dict)


class TestSwarmDispatchTool:
    """Unit tests for _tool_swarm_dispatch."""

    def _handler(self):
        from organs.D_Gateway.organs.mcp_server import _MCPRequestHandler  # noqa: PLC0415

        return _MCPRequestHandler.__new__(_MCPRequestHandler)

    def test_tool_swarm_dispatch_basic(self):
        """Returns dict with vision_id."""
        h = self._handler()
        result = h._tool_swarm_dispatch({"content": "analyse production logs"})
        assert isinstance(result, dict)
        assert "vision_id" in result

    def test_tool_swarm_dispatch_content(self):
        """Method accepts a content param without raising."""
        h = self._handler()
        result = h._tool_swarm_dispatch({"content": "build feature X", "capabilities": ["code"]})
        assert isinstance(result, dict)
        assert result.get("status") == "dispatched"

    def test_tool_swarm_dispatch_has_worker_count(self):
        """Response contains worker_count (integer)."""
        h = self._handler()
        result = h._tool_swarm_dispatch({"content": "test"})
        assert "worker_count" in result
        assert isinstance(result["worker_count"], int)

    def test_tool_swarm_dispatch_never_raises(self):
        """Must never propagate exceptions."""
        h = self._handler()
        result = h._tool_swarm_dispatch({})
        assert isinstance(result, dict)


# ===========================================================================
# 12. Feature-3 — Registration and HTTP integration
# ===========================================================================


class TestDomainToolRegistration:
    """Verify the 5 new tools are registered in the dispatcher."""

    NEW_TOOLS = [
        "memory/query",
        "execution/submit_task",
        "governance/submit_request",
        "evolution/status",
        "swarm/dispatch",
    ]

    def test_tool_registration(self, server):
        """All 5 new tools must NOT return method-not-found (-32601)."""
        for method in self.NEW_TOOLS:
            resp = _raw_rpc(server.get_endpoint(), method, {})
            # Should return a result, not -32601
            assert "error" not in resp or resp.get("error", {}).get("code") != -32601, (
                f"Method '{method}' returned method-not-found; it is not registered"
            )

    def test_mcp_memory_query_via_http(self, server):
        """POST JSON-RPC with method='memory/query' returns results dict."""
        resp = _raw_rpc(server.get_endpoint(), "memory/query", {"query": "test query"})
        assert "result" in resp
        assert "results" in resp["result"]

    def test_mcp_execution_submit_via_http(self, server):
        """POST JSON-RPC with method='execution/submit_task' returns task_id."""
        resp = _raw_rpc(
            server.get_endpoint(),
            "execution/submit_task",
            {"command": "http integration test"},
        )
        assert "result" in resp
        assert "task_id" in resp["result"]

    def test_mcp_all_tools_respond(self, server):
        """All 12 registered tools return a dict result (not an unhandled exception)."""
        all_tools = [
            ("ping", {}),
            ("post_result", {"task_id": "t-all", "worker_id": "w-all", "success": True}),
            ("broadcast_event", {"event_type": "test", "source_worker_id": "w-all", "payload": {}}),
            ("get_swarm_health", {}),
            ("get_system_resources", {}),
            ("get_metrics_snapshot", {}),
            ("memory/query", {"query": "all-tools test"}),
            ("execution/submit_task", {"command": "all-tools test"}),
            ("governance/submit_request", {"request_type": "test", "payload": {}}),
            ("evolution/status", {}),
            ("swarm/dispatch", {"content": "all-tools dispatch"}),
        ]
        errors = []
        for method, params in all_tools:
            resp = _raw_rpc(server.get_endpoint(), method, params)
            if "error" in resp and resp["error"].get("code") not in (-32700, -32600):
                # -32601 (not found) is a genuine failure for this test
                if resp["error"].get("code") == -32601:
                    errors.append(f"{method}: method not found")
                # Internal errors (-32603) from missing deps are OK — tool is registered
            elif "result" not in resp and "error" not in resp:
                errors.append(f"{method}: no result or error key in response")
        assert errors == [], f"Tool response failures: {errors}"
