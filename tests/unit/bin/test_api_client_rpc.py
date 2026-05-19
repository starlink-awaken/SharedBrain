from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Authority: bin/AGENTS.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Api Client Rpc ≡ Test
# 内涵 ≝ {Test, Api, Client, Rpc}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestApiClientRpc)}
# 功能 ⊢ {Test_Api, Api_Client, Client_Init}
# =============================================================================



import io
import json
import urllib.error
from unittest.mock import patch

import pytest


def test_bos_call_uses_bos_rpc_endpoint_and_params(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path,
):
    import bin.bos_cli.api_client as client

    monkeypatch.chdir(tmp_path)

    with patch.object(client, "make_request", return_value={"status": "success"}) as mock_request:
        result = client.bos_call("bos://execution/status", {"limit": 3})

    assert result == {"status": "success"}
    mock_request.assert_called_once_with(
        "/bos/rpc",
        method="POST",
        payload={"uri": "bos://execution/status", "params": {"limit": 3}},
    )


def test_bos_call_can_include_control_plane_envelope(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path,
):
    import bin.bos_cli.api_client as client

    monkeypatch.chdir(tmp_path)

    envelope = {
        "role_state": {"role_id": "operator"},
        "policies": [
            {
                "role_id": "operator",
                "resource": "bos://execution/*",
                "action": "call",
                "effect": "allow",
            }
        ],
    }

    with patch.object(client, "make_request", return_value={"status": "success"}) as mock_request:
        result = client.bos_call(
            "bos://execution/status",
            {"limit": 3},
            control_plane=envelope,
        )

    assert result == {"status": "success"}
    mock_request.assert_called_once_with(
        "/bos/rpc",
        method="POST",
        payload={
            "uri": "bos://execution/status",
            "params": {
                "limit": 3,
                "_control_plane": envelope,
            },
        },
    )


def test_bos_call_uses_active_possession_session_for_execution_calls(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path,
):
    import bin.bos_cli.api_client as client

    monkeypatch.chdir(tmp_path)
    (tmp_path / ".bos_session").write_text(
        json.dumps({"session_id": "session-123", "role_id": "engineer"})
    )

    captured: dict[str, object] = {}

    def _fake_make_request(path: str, method: str = "GET", payload: dict | None = None) -> dict:
        if path == "/bos/session/session-123":
            return {
                "status": "success",
                "soul": {
                    "identity": {"role_id": "engineer"},
                    "capabilities": ["write_code"],
                    "characteristics": {"constraints": []},
                },
            }
        if path == "/bos/rpc":
            captured["path"] = path
            captured["method"] = method
            captured["payload"] = payload
            return {"status": "success"}
        raise AssertionError(f"Unexpected path: {path}")

    monkeypatch.setattr(client, "make_request", _fake_make_request)

    result = client.bos_call("bos://execution/task/list", {"limit": 2})

    assert result == {"status": "success"}
    assert captured["path"] == "/bos/rpc"
    assert captured["method"] == "POST"
    rpc_payload = captured["payload"]
    assert isinstance(rpc_payload, dict)
    params = rpc_payload["params"]
    assert params["limit"] == 2
    envelope = params["_control_plane"]
    assert envelope["role_state"]["role_id"] == "engineer"
    assert envelope["role_state"]["session_id"] == "session-123"
    assert envelope["policies"] == [
        {
            "role_id": "engineer",
            "resource": "bos://execution/*",
            "action": "call",
            "effect": "allow",
            "reason": "active possession session",
        }
    ]


def test_bos_call_falls_back_to_local_session_when_session_fetch_is_unreachable(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path,
):
    import bin.bos_cli.api_client as client

    monkeypatch.chdir(tmp_path)
    (tmp_path / ".bos_session").write_text(
        json.dumps({"session_id": "session-123", "role_id": "engineer"})
    )

    captured: dict[str, object] = {}

    def _fake_make_request(path: str, method: str = "GET", payload: dict | None = None) -> dict:
        if path == "/bos/session/session-123":
            raise client.DaemonConnectionError("offline")
        if path == "/bos/rpc":
            captured["path"] = path
            captured["method"] = method
            captured["payload"] = payload
            return {"status": "success"}
        raise AssertionError(f"Unexpected path: {path}")

    monkeypatch.setattr(client, "make_request", _fake_make_request)

    result = client.bos_call("bos://execution/task/list", {"limit": 2})

    assert result == {"status": "success"}
    assert captured["path"] == "/bos/rpc"
    assert captured["method"] == "POST"
    rpc_payload = captured["payload"]
    assert isinstance(rpc_payload, dict)
    params = rpc_payload["params"]
    assert params["limit"] == 2
    envelope = params["_control_plane"]
    assert envelope["role_state"]["role_id"] == "engineer"
    assert envelope["role_state"]["session_id"] == "session-123"
    assert envelope["policies"] == [
        {
            "role_id": "engineer",
            "resource": "bos://execution/*",
            "action": "call",
            "effect": "allow",
            "reason": "active possession session",
        }
    ]


def test_explicit_control_plane_overrides_active_session(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path,
):
    import bin.bos_cli.api_client as client

    monkeypatch.chdir(tmp_path)
    (tmp_path / ".bos_session").write_text(
        json.dumps({"session_id": "session-123", "role_id": "engineer"})
    )
    explicit_envelope = {
        "role_state": {"role_id": "operator"},
        "policies": [
            {
                "role_id": "operator",
                "resource": "bos://execution/*",
                "action": "call",
                "effect": "deny",
            }
        ],
    }

    with patch.object(client, "make_request", return_value={"status": "success"}) as mock_request:
        client.bos_call(
            "bos://execution/status",
            {"limit": 1},
            control_plane=explicit_envelope,
        )

    mock_request.assert_called_once_with(
        "/bos/rpc",
        method="POST",
        payload={
            "uri": "bos://execution/status",
            "params": {"limit": 1, "_control_plane": explicit_envelope},
        },
    )


def test_make_request_returns_structured_http_error_payload():
    import bin.bos_cli.api_client as client

    error_body = io.BytesIO(b'{"status":"error","message":"Invalid URI supplied"}')
    http_error = urllib.error.HTTPError(
        url="http://127.0.0.1:7420/bos/rpc",
        code=400,
        msg="Bad Request",
        hdrs=None,
        fp=error_body,
    )

    with patch.object(client.urllib.request, "urlopen", side_effect=http_error):
        result = client.make_request("/bos/rpc", method="POST", payload={"uri": "bad://uri"})

    assert result["status"] == "error"
    assert result["error"]["code"] == "daemon_http_error"
    assert result["error"]["detail"]["http_status"] == 400
    assert result["message"] == "Invalid URI supplied"


def test_daemon_connection_error_exposes_structured_payload():
    import bin.bos_cli.api_client as client

    payload = client.DaemonConnectionError("offline").to_payload()

    assert payload["status"] == "error"
    assert payload["error"]["code"] == "daemon_unreachable"
    assert payload["error"]["retryable"] is True
    assert (
        'Run `PYTHONPATH="$PWD/nucleus/Z-Microkernel/infrastructure:$PWD" uvicorn bos_daemon.api:app --host 127.0.0.1 --port 7420`'
        in payload["error"]["hint"]
    )


def test_submit_approval_posts_to_approval_submit_endpoint():
    import bin.bos_cli.api_client as client

    with patch.object(client, "make_request", return_value={"status": "approved"}) as mock_request:
        result = client.submit_approval(
            "proposal-hive-1",
            approver="ops@bos",
            reason="Cluster federation approved",
        )

    assert result == {"status": "approved"}
    mock_request.assert_called_once_with(
        "/approval/submit",
        method="POST",
        payload={
            "proposal_id": "proposal-hive-1",
            "decision": "approve",
            "approver": "ops@bos",
            "reason": "Cluster federation approved",
        },
    )


def test_list_pending_approvals_requests_pending_endpoint():
    import bin.bos_cli.api_client as client

    with patch.object(client, "make_request", return_value={"status": "success"}) as mock_request:
        result = client.list_pending_approvals(limit=5)

    assert result == {"status": "success"}
    mock_request.assert_called_once_with("/approval/pending?limit=5")


def test_get_pending_approval_requests_specific_endpoint():
    import bin.bos_cli.api_client as client

    with patch.object(client, "make_request", return_value={"status": "success"}) as mock_request:
        result = client.get_pending_approval("proposal-hive-1")

    assert result == {"status": "success"}
    mock_request.assert_called_once_with("/approval/pending/proposal-hive-1")
