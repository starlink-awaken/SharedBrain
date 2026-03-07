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
# Test Ws Fault Scenarios ≡ Test
# 内涵 ≝ {Test, Ws, Fault, Scenarios}
# 外延 ≝ {e | e ∈ D-Gateway ∧ implements(e, TestWsFaultScenarios)}
# 功能 ⊢ {Test_Ws, Ws_Fault, Fault_Init}
# =============================================================================

"""
---
module: D-Gateway
layer: L2-Gateway
contract: WSFaultScenarios
version: 1.0.0
---
WebSocket fault-scenario tests covering disconnect, exception, malformed
messages, closed-connection sends, broadcast scale, and connection cleanup.
"""

import asyncio
import json
from datetime import datetime
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from organs.D_Gateway.organs.auth_models import AuthenticatedUser
from organs.D_Gateway.organs.oauth2_server import OAuth2Server
from organs.D_Gateway.organs.ws_server import (
    WebSocketConnection,
    WebSocketEvent,
    WSServer,
)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_oauth2():
    server = MagicMock(spec=OAuth2Server)
    server.validate_token.return_value = AuthenticatedUser(
        user_id="user1",
        username="alice",
        email="alice@example.com",
        roles=["user"],
        scopes={"read"},
    )
    return server

def _make_server(**kwargs):
    return WSServer(oauth2_server=_make_oauth2(), **kwargs)

def _make_websocket(auth_token: str | None = "tok123"):
    ws = MagicMock()
    ws.request_headers = {}
    if auth_token:
        ws.request_headers["Authorization"] = f"Bearer {auth_token}"
    ws.send = AsyncMock()
    ws.close = AsyncMock()
    return ws

def _add_connection(
    server: WSServer,
    conn_id: int = 1,
    user_id: str = "user1",
) -> WebSocketConnection:
    ws = _make_websocket()
    user = AuthenticatedUser(
        user_id=user_id,
        username=f"user_{user_id}",
        email=f"{user_id}@example.com",
        roles=["user"],
        scopes={"read"},
    )
    conn = WebSocketConnection(
        connection_id=conn_id,
        websocket=ws,
        user=user,
        connected_at=datetime.now(),
        last_activity=datetime.now(),
    )
    server._register_connection(conn)
    return conn

# ---------------------------------------------------------------------------
# 1. Connection disconnect during message processing
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_handle_message_disconnect_during_processing():
    """WSServer._handle_message does not crash when websocket.send raises ConnectionClosed."""
    import websockets.exceptions

    server = _make_server()
    ws = _make_websocket()
    ws.send = AsyncMock(side_effect=websockets.exceptions.ConnectionClosed(None, None))
    user = AuthenticatedUser(
        user_id="u1", username="u1", email="u1@x.com", roles=[], scopes=set()
    )
    conn = WebSocketConnection(connection_id=1, websocket=ws, user=user)
    server._register_connection(conn)

    # This should NOT raise even though ws.send raises ConnectionClosed
    msg = json.dumps({"type": "subscribe", "channel": "chan1"})
    await server._handle_message(conn, msg)
    # Subscribed without error
    assert "chan1" in conn.channels

@pytest.mark.asyncio
async def test_handle_message_handler_raises_exception():
    """Event handler that raises must not crash WSServer._handle_message."""
    server = _make_server()
    ws = _make_websocket()
    ws.send = AsyncMock()
    user = AuthenticatedUser(
        user_id="u1", username="u1", email="u1@x.com", roles=[], scopes=set()
    )
    conn = WebSocketConnection(connection_id=2, websocket=ws, user=user)
    server._register_connection(conn)

    explosion_count = {"n": 0}

    def boom_handler(connection, data):
        explosion_count["n"] += 1
        raise RuntimeError("handler exploded")

    server.register_handler("boom", boom_handler)
    msg = json.dumps({"type": "boom", "payload": "test"})
    # Should not raise
    await server._handle_message(conn, msg)
    assert explosion_count["n"] == 1

@pytest.mark.asyncio
async def test_handle_message_async_handler_raises_exception():
    """Async event handler that raises must not crash WSServer._handle_message."""
    server = _make_server()
    ws = _make_websocket()
    ws.send = AsyncMock()
    user = AuthenticatedUser(
        user_id="u1", username="u1", email="u1@x.com", roles=[], scopes=set()
    )
    conn = WebSocketConnection(connection_id=3, websocket=ws, user=user)
    server._register_connection(conn)

    async def async_boom(connection, data):
        raise ValueError("async handler boom")

    server.register_handler("async_boom", async_boom)
    msg = json.dumps({"type": "async_boom"})
    await server._handle_message(conn, msg)  # must not raise

@pytest.mark.asyncio
async def test_handle_message_malformed_json():
    """Malformed non-JSON payload triggers error response, not a crash."""
    server = _make_server()
    ws = _make_websocket()
    ws.send = AsyncMock()
    user = AuthenticatedUser(
        user_id="u1", username="u1", email="u1@x.com", roles=[], scopes=set()
    )
    conn = WebSocketConnection(connection_id=4, websocket=ws, user=user)
    server._register_connection(conn)

    await server._handle_message(conn, "this is not json {{{{")
    # Should have sent an error response
    assert ws.send.called
    sent_payload = json.loads(ws.send.call_args[0][0])
    assert sent_payload["type"] == "error"
    assert sent_payload["data"]["code"] == "invalid_json"

@pytest.mark.asyncio
async def test_send_message_on_closed_connection_does_not_raise():
    """_send_message handles ConnectionClosed gracefully (no re-raise)."""
    import websockets.exceptions

    server = _make_server()
    ws = _make_websocket()
    ws.send = AsyncMock(side_effect=websockets.exceptions.ConnectionClosed(None, None))
    event = WebSocketEvent(type="ping", data={})
    # Should not raise
    await server._send_message(ws, event)

@pytest.mark.asyncio
async def test_send_message_oserror_does_not_raise():
    """_send_message handles OSError gracefully (no re-raise)."""
    server = _make_server()
    ws = _make_websocket()
    ws.send = AsyncMock(side_effect=OSError("network gone"))
    event = WebSocketEvent(type="ping", data={})
    await server._send_message(ws, event)  # Must not raise

# ---------------------------------------------------------------------------
# 2. WebSocketEvent with missing fields / defaults
# ---------------------------------------------------------------------------

def test_websocket_event_defaults():
    """WebSocketEvent can be created with type and data only; channel is None."""
    evt = WebSocketEvent(type="test", data={"key": "val"})
    assert evt.channel is None
    assert evt.type == "test"
    assert evt.data == {"key": "val"}
    assert evt.timestamp is not None

def test_websocket_event_to_dict():
    """WebSocketEvent.to_dict() returns all expected keys."""
    evt = WebSocketEvent(type="hello", data={"x": 1}, channel="ch1")
    d = evt.to_dict()
    assert d["type"] == "hello"
    assert d["channel"] == "ch1"
    assert d["data"] == {"x": 1}
    assert "timestamp" in d

def test_websocket_event_to_json_is_valid():
    """WebSocketEvent.to_json() returns valid JSON string."""
    evt = WebSocketEvent(type="msg", data={"a": "b"})
    s = evt.to_json()
    parsed = json.loads(s)
    assert parsed["type"] == "msg"

# ---------------------------------------------------------------------------
# 3. Broadcast at scale (100 connections)
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_broadcast_to_100_connections():
    """broadcast() reaches all 100 connections without error."""
    server = _make_server()
    websockets_list = []
    for i in range(100):
        ws = _make_websocket()
        ws.send = AsyncMock()
        websockets_list.append(ws)
        user = AuthenticatedUser(
            user_id=f"user_{i}",
            username=f"user_{i}",
            email=f"user_{i}@x.com",
            roles=[],
            scopes=set(),
        )
        conn = WebSocketConnection(connection_id=i + 1, websocket=ws, user=user)
        server._register_connection(conn)

    assert server.get_connection_count() == 100
    await server.broadcast("notification", {"msg": "hello world"})

    for ws in websockets_list:
        assert ws.send.call_count == 1
        payload = json.loads(ws.send.call_args[0][0])
        assert payload["type"] == "notification"

@pytest.mark.asyncio
async def test_broadcast_cleans_up_disconnected():
    """broadcast() removes connections that are closed mid-broadcast."""
    import websockets.exceptions

    server = _make_server()
    good_ws = _make_websocket()
    good_ws.send = AsyncMock()
    bad_ws = _make_websocket()
    bad_ws.send = AsyncMock(side_effect=websockets.exceptions.ConnectionClosed(None, None))

    for i, ws in enumerate([good_ws, bad_ws]):
        user = AuthenticatedUser(
            user_id=f"user_{i}", username=f"u{i}", email=f"u{i}@x.com", roles=[], scopes=set()
        )
        conn = WebSocketConnection(connection_id=i + 10, websocket=ws, user=user)
        server._register_connection(conn)

    assert server.get_connection_count() == 2
    await server.broadcast("test", {"value": 1})
    # Bad connection cleaned up
    assert server.get_connection_count() == 1

# ---------------------------------------------------------------------------
# 4. Connection cleanup (no memory leak)
# ---------------------------------------------------------------------------

def test_cleanup_removes_connection_from_registry():
    """_cleanup_connection fully removes the connection from all registries."""
    server = _make_server()
    conn = _add_connection(server, conn_id=99, user_id="user99")
    server._subscribe_to_channel(99, "chan_a")
    server._subscribe_to_channel(99, "chan_b")

    assert 99 in server._connections
    assert "user99" in server._user_connections
    assert 99 in server._channel_subscribers.get("chan_a", set())

    server._cleanup_connection(99)

    assert 99 not in server._connections
    assert "user99" not in server._user_connections
    assert "chan_a" not in server._channel_subscribers or 99 not in server._channel_subscribers.get("chan_a", set())
    assert "chan_b" not in server._channel_subscribers or 99 not in server._channel_subscribers.get("chan_b", set())

def test_cleanup_nonexistent_connection_is_safe():
    """_cleanup_connection on an unknown id does not raise."""
    server = _make_server()
    server._cleanup_connection(99999)  # Should not raise

# ---------------------------------------------------------------------------
# 5. Max-connections: document behavior
# ---------------------------------------------------------------------------

def test_ws_server_has_no_hard_max_connections_limit():
    """WSServer does not enforce a max_connections limit — any number can register."""
    server = _make_server()
    for i in range(200):
        _add_connection(server, conn_id=i + 1, user_id=f"user_{i}")
    # All connections registered successfully
    assert server.get_connection_count() == 200

# ---------------------------------------------------------------------------
# 6. Concurrent send and disconnect race condition
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_concurrent_send_and_disconnect_no_crash():
    """Concurrent broadcast and cleanup do not raise exceptions."""
    import websockets.exceptions

    server = _make_server()
    for i in range(20):
        ws = _make_websocket()
        ws.send = AsyncMock(
            side_effect=websockets.exceptions.ConnectionClosed(None, None) if i % 3 == 0 else None
        )
        user = AuthenticatedUser(
            user_id=f"u{i}", username=f"u{i}", email=f"u{i}@x.com", roles=[], scopes=set()
        )
        conn = WebSocketConnection(connection_id=i, websocket=ws, user=user)
        server._register_connection(conn)

    # Should complete without exception
    await asyncio.gather(
        server.broadcast("event1", {"x": 1}),
        server.broadcast("event2", {"x": 2}),
    )

# ---------------------------------------------------------------------------
# 7. Subscribe / unsubscribe via message
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_subscribe_message_registers_channel():
    server = _make_server()
    ws = _make_websocket()
    ws.send = AsyncMock()
    user = AuthenticatedUser(
        user_id="u1", username="u1", email="u1@x.com", roles=[], scopes=set()
    )
    conn = WebSocketConnection(connection_id=5, websocket=ws, user=user)
    server._register_connection(conn)

    await server._handle_message(conn, json.dumps({"type": "subscribe", "channel": "updates"}))
    assert "updates" in conn.channels
    assert server.get_channel_subscribers("updates") == 1

@pytest.mark.asyncio
async def test_unsubscribe_message_removes_channel():
    server = _make_server()
    ws = _make_websocket()
    ws.send = AsyncMock()
    user = AuthenticatedUser(
        user_id="u1", username="u1", email="u1@x.com", roles=[], scopes=set()
    )
    conn = WebSocketConnection(connection_id=6, websocket=ws, user=user)
    server._register_connection(conn)
    server._subscribe_to_channel(6, "ch_temp")

    await server._handle_message(conn, json.dumps({"type": "unsubscribe", "channel": "ch_temp"}))
    assert "ch_temp" not in conn.channels
    assert server.get_channel_subscribers("ch_temp") == 0

# ---------------------------------------------------------------------------
# 8. Stats / get_stats()
# ---------------------------------------------------------------------------

def test_get_stats_reflects_connections():
    server = _make_server()
    _add_connection(server, conn_id=10, user_id="u10")
    _add_connection(server, conn_id=11, user_id="u11")
    server._subscribe_to_channel(10, "news")

    stats = server.get_stats()
    assert stats["total_connections"] == 2
    assert stats["unique_users"] == 2
    assert stats["total_channels"] == 1
    assert stats["running"] is False  # never started

def test_get_stats_empty_server():
    server = _make_server()
    stats = server.get_stats()
    assert stats["total_connections"] == 0
    assert stats["unique_users"] == 0
    assert stats["total_channels"] == 0
