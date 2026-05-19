from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Authority: tests/unit/organs/D-Execution
Layer: L3
Summary: Regression tests for the A2A request frame builder seam
---
"""

from organs.D_Execution.organs.engine.a2a_protocol import _build_request_frame


def test_build_request_frame_preserves_jsonrpc_contract() -> None:
    frame = _build_request_frame(
        message_id="msg-123",
        method="task.execute",
        params={"task": "demo"},
        sender="agent-a",
        receiver="agent-b",
        version="1.0.0",
        timestamp=1234.5,
    )

    assert frame == {
        "jsonrpc": "2.0",
        "id": "msg-123",
        "method": "task.execute",
        "params": {"task": "demo"},
        "metadata": {
            "sender": "agent-a",
            "receiver": "agent-b",
            "timestamp": 1234.5,
            "version": "1.0.0",
        },
    }
