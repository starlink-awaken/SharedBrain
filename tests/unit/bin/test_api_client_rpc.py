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

