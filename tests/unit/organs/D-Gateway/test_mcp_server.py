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

import json
import os
import sys
import tempfile
import threading
import time
import urllib.request
from pathlib import Path

import pytest

# Ensure the project root is on the path
ROOT = Path(__file__).parents[5]
sys.path.insert(0, str(ROOT))

from nucleus.interfaces.worker_context import (  # noqa: E402
    WorkerContext,
    read_worker_context,
    write_worker_context,
)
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
    payload = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode()
    req = urllib.request.Request(
        endpoint,
        data=payload,
        headers={"Content-Type": "application/json"},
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
            resp = urllib.request.urlopen(
                f"http://localhost:{mgr.actual_port}/health", timeout=3
            )
            assert resp.status == 200
        finally:
            mgr.stop()


# ===========================================================================
# 2. GET /health endpoint
# ===========================================================================


class TestHealthEndpoint:
    def test_health_returns_200(self, server):
        url = f"http://localhost:{server.actual_port}/health"
        resp = urllib.request.urlopen(url, timeout=5)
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
        req = urllib.request.Request(
            url,
            data=b"not-valid-json{{{",
            headers={"Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(req, timeout=5) as resp:
                body = json.loads(resp.read())
            assert body.get("error", {}).get("code") == -32700
        except urllib.request.HTTPError as e:
            body = json.loads(e.read())
            assert body.get("error", {}).get("code") == -32700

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
            assert e.code == 405

    def test_invalid_jsonrpc_version_is_handled(self, server):
        payload = json.dumps({"jsonrpc": "1.0", "id": 1, "method": "ping", "params": {}}).encode()
        req = urllib.request.Request(
            server.get_endpoint(),
            data=payload,
            headers={"Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(req, timeout=5) as resp:
                body = json.loads(resp.read())
            # May succeed (tolerant) or return error
            assert "result" in body or "error" in body
        except urllib.request.HTTPError:
            pass  # also acceptable

    def test_missing_method_field_returns_invalid_request(self, server):
        payload = json.dumps({"jsonrpc": "2.0", "id": 1, "params": {}}).encode()
        req = urllib.request.Request(
            server.get_endpoint(),
            data=payload,
            headers={"Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(req, timeout=5) as resp:
                body = json.loads(resp.read())
            assert "error" in body
        except urllib.request.HTTPError as e:
            body = json.loads(e.read())
            assert "error" in body

    def test_unknown_path_returns_404(self, server):
        url = f"http://localhost:{server.actual_port}/unknown_path"
        try:
            urllib.request.urlopen(url, timeout=5)
            pytest.fail("Expected HTTP error")
        except urllib.request.HTTPError as e:
            assert e.code == 404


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
            except Exception as exc:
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
            except Exception as exc:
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
        except Exception:
            pass  # raising is also acceptable for 'not found'

    def test_client_uses_correct_endpoint(self, server):
        ep = server.get_endpoint()
        c = MCPClient(endpoint=ep)
        assert c.endpoint == ep
