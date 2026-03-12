"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Ws Server ≡ Test
# 内涵 ≝ {Test, Ws, Server}
# 外延 ≝ {e | e ∈ D-Gateway ∧ implements(e, TestWsServer)}
# 功能 ⊢ {Test_Ws, Ws_Server, Server_Init}
# =============================================================================

"""
Unit tests for WSServer — mock-based coverage for connection management,
message handling, broadcast, channel subscription, and statistics.
"""
import json
from unittest.mock import AsyncMock, MagicMock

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
    """Return an OAuth2Server stub that accepts any token as 'test_user'."""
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


def _add_connection(server: WSServer, conn_id: int = 1, user_id: str = "user1") -> WebSocketConnection:
    user = AuthenticatedUser(
        user_id=user_id, username=user_id, email="", roles=[], scopes=set()
    )
    ws = _make_websocket()
    conn = WebSocketConnection(connection_id=conn_id, websocket=ws, user=user)
    server._register_connection(conn)
    return conn


# ---------------------------------------------------------------------------
# WebSocketEvent
# ---------------------------------------------------------------------------


class TestWebSocketEvent:
    def test_to_dict(self):
        evt = WebSocketEvent(type="hello", data={"key": "val"})
        d = evt.to_dict()
        assert d["type"] == "hello"
        assert d["data"] == {"key": "val"}
        assert "timestamp" in d

    def test_to_dict_with_channel(self):
        evt = WebSocketEvent(type="msg", data={}, channel="updates")
        d = evt.to_dict()
        assert d["channel"] == "updates"

    def test_to_json(self):
        evt = WebSocketEvent(type="ping", data={})
        raw = evt.to_json()
        parsed = json.loads(raw)
        assert parsed["type"] == "ping"


# ---------------------------------------------------------------------------
# WebSocketConnection
# ---------------------------------------------------------------------------


class TestWebSocketConnection:
    def test_update_activity(self):
        ws = _make_websocket()
        user = AuthenticatedUser("u1", "u1", "", [], set())
        conn = WebSocketConnection(connection_id=1, websocket=ws, user=user)
        old_time = conn.last_activity
        import time
        time.sleep(0.01)
        conn.update_activity()
        assert conn.last_activity >= old_time


# ---------------------------------------------------------------------------
# WSServer — connection management
# ---------------------------------------------------------------------------


class TestWSServerConnectionManagement:
    def test_register_connection_increments_count(self):
        server = _make_server()
        assert server.get_connection_count() == 0
        _add_connection(server, conn_id=1)
        assert server.get_connection_count() == 1

    def test_cleanup_connection_decrements_count(self):
        server = _make_server()
        _add_connection(server, conn_id=1)
        server._cleanup_connection(1)
        assert server.get_connection_count() == 0

    def test_cleanup_removes_user_mapping(self):
        server = _make_server()
        _add_connection(server, conn_id=1, user_id="u1")
        server._cleanup_connection(1)
        assert server.get_user_connections("u1") == 0

    def test_cleanup_nonexistent_is_noop(self):
        server = _make_server()
        server._cleanup_connection(9999)  # should not raise

    def test_multiple_connections_same_user(self):
        server = _make_server()
        _add_connection(server, conn_id=1, user_id="u1")
        _add_connection(server, conn_id=2, user_id="u1")
        assert server.get_user_connections("u1") == 2

    def test_cleanup_one_connection_leaves_other(self):
        server = _make_server()
        _add_connection(server, conn_id=1, user_id="u1")
        _add_connection(server, conn_id=2, user_id="u1")
        server._cleanup_connection(1)
        assert server.get_user_connections("u1") == 1


# ---------------------------------------------------------------------------
# WSServer — channel subscriptions
# ---------------------------------------------------------------------------


class TestWSServerChannels:
    def test_subscribe_to_channel(self):
        server = _make_server()
        _add_connection(server, conn_id=1)
        server._subscribe_to_channel(1, "news")
        assert server.get_channel_subscribers("news") == 1

    def test_unsubscribe_from_channel(self):
        server = _make_server()
        _add_connection(server, conn_id=1)
        server._subscribe_to_channel(1, "news")
        server._unsubscribe_from_channel(1, "news")
        assert server.get_channel_subscribers("news") == 0

    def test_unsubscribe_cleans_empty_channel(self):
        server = _make_server()
        _add_connection(server, conn_id=1)
        server._subscribe_to_channel(1, "news")
        server._unsubscribe_from_channel(1, "news")
        assert "news" not in server._channel_subscribers

    def test_subscribe_nonexistent_connection_noop(self):
        server = _make_server()
        server._subscribe_to_channel(9999, "ghost")  # no crash

    def test_cleanup_removes_channel_subscriptions(self):
        server = _make_server()
        _add_connection(server, conn_id=1)
        server._subscribe_to_channel(1, "alerts")
        server._cleanup_connection(1)
        assert server.get_channel_subscribers("alerts") == 0

    def test_get_channel_subscribers_missing_channel(self):
        server = _make_server()
        assert server.get_channel_subscribers("nonexistent") == 0


# ---------------------------------------------------------------------------
# WSServer — stats
# ---------------------------------------------------------------------------


class TestWSServerStats:
    def test_get_stats_empty(self):
        server = _make_server()
        stats = server.get_stats()
        assert stats["total_connections"] == 0
        assert stats["running"] is False

    def test_get_stats_with_connections(self):
        server = _make_server()
        _add_connection(server, conn_id=1, user_id="u1")
        _add_connection(server, conn_id=2, user_id="u2")
        stats = server.get_stats()
        assert stats["total_connections"] == 2
        assert stats["unique_users"] == 2


# ---------------------------------------------------------------------------
# WSServer — register_handler
# ---------------------------------------------------------------------------


class TestWSServerHandlers:
    def test_register_handler(self):
        server = _make_server()
        handler = MagicMock()
        server.register_handler("custom_event", handler)
        assert "custom_event" in server._event_handlers
        assert handler in server._event_handlers["custom_event"]

    def test_register_multiple_handlers_same_event(self):
        server = _make_server()
        h1 = MagicMock()
        h2 = MagicMock()
        server.register_handler("evt", h1)
        server.register_handler("evt", h2)
        assert len(server._event_handlers["evt"]) == 2


# ---------------------------------------------------------------------------
# WSServer — _extract_auth_token
# ---------------------------------------------------------------------------


class TestExtractAuthToken:
    def test_extracts_bearer_token(self):
        server = _make_server()
        ws = _make_websocket("my_token")
        token = server._extract_auth_token(ws)
        assert token == "my_token"

    def test_no_auth_header_returns_none(self):
        server = _make_server()
        ws = _make_websocket(None)
        token = server._extract_auth_token(ws)
        assert token is None

    def test_non_bearer_header_returns_none(self):
        server = _make_server()
        ws = MagicMock()
        ws.request_headers = {"Authorization": "Basic abc"}
        token = server._extract_auth_token(ws)
        assert token is None


# ---------------------------------------------------------------------------
# WSServer — async methods (broadcast, send_to_user, send_to_channel)
# ---------------------------------------------------------------------------


class TestWSServerAsyncBroadcast:
    @pytest.mark.asyncio
    async def test_broadcast_all_connections(self):
        server = _make_server()
        conn = _add_connection(server, conn_id=1)
        await server.broadcast("ping", {"ts": 1})
        conn.websocket.send.assert_awaited_once()
        sent = json.loads(conn.websocket.send.call_args[0][0])
        assert sent["type"] == "ping"

    @pytest.mark.asyncio
    async def test_broadcast_to_channel_only(self):
        server = _make_server()
        conn1 = _add_connection(server, conn_id=1)
        conn2 = _add_connection(server, conn_id=2, user_id="u2")
        server._subscribe_to_channel(1, "alerts")
        await server.broadcast("alert", {"msg": "hi"}, channel="alerts")
        conn1.websocket.send.assert_awaited_once()
        conn2.websocket.send.assert_not_called()

    @pytest.mark.asyncio
    async def test_broadcast_cleans_closed_connections(self):
        server = _make_server()
        conn = _add_connection(server, conn_id=1)
        from websockets.exceptions import ConnectionClosed

        conn.websocket.send = AsyncMock(side_effect=ConnectionClosed(None, None))
        await server.broadcast("ping", {})
        assert server.get_connection_count() == 0

    @pytest.mark.asyncio
    async def test_send_to_user(self):
        server = _make_server()
        conn = _add_connection(server, conn_id=1, user_id="alice")
        await server.send_to_user("alice", "dm", {"text": "hi"})
        conn.websocket.send.assert_awaited_once()
        sent = json.loads(conn.websocket.send.call_args[0][0])
        assert sent["type"] == "dm"

    @pytest.mark.asyncio
    async def test_send_to_user_unknown_user_noop(self):
        server = _make_server()
        await server.send_to_user("nobody", "dm", {})  # no crash

    @pytest.mark.asyncio
    async def test_send_to_channel(self):
        server = _make_server()
        conn = _add_connection(server, conn_id=1)
        server._subscribe_to_channel(1, "updates")
        await server.send_to_channel("updates", "new_data", {"v": 42})
        conn.websocket.send.assert_awaited_once()

    @pytest.mark.asyncio
    async def test_send_message_handles_close(self):
        server = _make_server()
        ws = _make_websocket()
        from websockets.exceptions import ConnectionClosed

        ws.send = AsyncMock(side_effect=ConnectionClosed(None, None))
        evt = WebSocketEvent(type="test", data={})
        await server._send_message(ws, evt)  # should not raise


# ---------------------------------------------------------------------------
# WSServer — _handle_message
# ---------------------------------------------------------------------------


class TestWSServerHandleMessage:
    @pytest.mark.asyncio
    async def test_subscribe_message(self):
        server = _make_server()
        conn = _add_connection(server, conn_id=1)
        msg = json.dumps({"type": "subscribe", "channel": "feeds"})
        await server._handle_message(conn, msg)
        assert server.get_channel_subscribers("feeds") == 1

    @pytest.mark.asyncio
    async def test_unsubscribe_message(self):
        server = _make_server()
        conn = _add_connection(server, conn_id=1)
        server._subscribe_to_channel(1, "feeds")
        msg = json.dumps({"type": "unsubscribe", "channel": "feeds"})
        await server._handle_message(conn, msg)
        assert server.get_channel_subscribers("feeds") == 0

    @pytest.mark.asyncio
    async def test_invalid_json_sends_error(self):
        server = _make_server()
        conn = _add_connection(server, conn_id=1)
        await server._handle_message(conn, "not json {{{")
        conn.websocket.send.assert_awaited_once()
        sent = json.loads(conn.websocket.send.call_args[0][0])
        assert sent["type"] == "error"

    @pytest.mark.asyncio
    async def test_custom_event_handler_called(self):
        server = _make_server()
        conn = _add_connection(server, conn_id=1)
        handler = MagicMock()
        server.register_handler("my_event", handler)
        msg = json.dumps({"type": "my_event", "payload": "test"})
        await server._handle_message(conn, msg)
        handler.assert_called_once()

    @pytest.mark.asyncio
    async def test_async_custom_event_handler_called(self):
        server = _make_server()
        conn = _add_connection(server, conn_id=1)
        handler = AsyncMock()
        server.register_handler("async_event", handler)
        msg = json.dumps({"type": "async_event"})
        await server._handle_message(conn, msg)
        handler.assert_awaited_once()

    @pytest.mark.asyncio
    async def test_subscribe_no_channel_noop(self):
        server = _make_server()
        conn = _add_connection(server, conn_id=1)
        msg = json.dumps({"type": "subscribe"})  # missing channel
        await server._handle_message(conn, msg)  # no crash

    @pytest.mark.asyncio
    async def test_unsubscribe_no_channel_noop(self):
        server = _make_server()
        conn = _add_connection(server, conn_id=1)
        msg = json.dumps({"type": "unsubscribe"})
        await server._handle_message(conn, msg)  # no crash
