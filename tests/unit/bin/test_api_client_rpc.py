"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Authority: bin/AGENTS.md
Layer: L3
---
"""

from __future__ import annotations

import io
import urllib.error
from unittest.mock import patch


def test_bos_call_uses_bos_rpc_endpoint_and_params():
    import bin.bos_cli.api_client as client

    with patch.object(client, "make_request", return_value={"status": "success"}) as mock_request:
        result = client.bos_call("bos://execution/status", {"limit": 3})

    assert result == {"status": "success"}
    mock_request.assert_called_once_with(
        "/bos/rpc",
        method="POST",
        payload={"uri": "bos://execution/status", "params": {"limit": 3}},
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
    assert 'Run `PYTHONPATH="$PWD/nucleus/Z-Microkernel/infrastructure:$PWD" uvicorn bos_daemon.api:app --host 127.0.0.1 --port 7420`' in payload["error"]["hint"]
