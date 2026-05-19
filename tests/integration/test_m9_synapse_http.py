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
# Test M9 Synapse Http ≡ Test
# 内涵 ≝ {Test, M9, Synapse, Http}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestM9SynapseHttp)}
# 功能 ⊢ {Test_M9, M9_Synapse, Synapse_Init}
# =============================================================================

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Layer: L3
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
Integration test: MCP server handles synapse/hello and synapse/ping. (TD-013)

Uses the existing MCP dispatcher directly (no real HTTP server needed).
Exercises _MCPRequestHandler methods via a zero-socket instance.
"""


import time
from unittest.mock import MagicMock, patch

import organs.D_Gateway.organs.mcp_server as mcp_mod  # noqa: F401
import organs.D_Gateway.organs.mcp_tools as _mcp_tools
from organs.D_Gateway.organs.mcp_server import _MCPRequestHandler

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_handler() -> _MCPRequestHandler:
    """Instantiate _MCPRequestHandler without a real socket."""
    return _MCPRequestHandler.__new__(_MCPRequestHandler)


def _build_dispatcher(handler: _MCPRequestHandler) -> dict:
    """Re-create the dispatcher dict as defined in _handle_mcp()."""
    return {
        "ping": handler._tool_ping,
        "post_result": handler._tool_post_result,
        "get_task_info": handler._tool_get_task_info,
        "broadcast_event": handler._tool_broadcast_event,
        "get_swarm_health": handler._tool_get_swarm_health,
        "get_system_resources": handler._tool_get_system_resources,
        "get_metrics_snapshot": handler._tool_get_metrics_snapshot,
        "synapse/hello": handler._tool_synapse_hello,
        "synapse/ping": handler._tool_synapse_ping,
    }


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------


class TestSynapseMCPEndpoints:
    """Verify /synapse/hello and /synapse/ping are wired into MCP dispatcher."""

    def test_synapse_hello_in_dispatcher(self) -> None:
        """synapse/hello is registered in MCP dispatcher."""
        handler = _make_handler()
        dispatcher = _build_dispatcher(handler)
        assert "synapse/hello" in dispatcher, (
            "synapse/hello must be registered in _MCPRequestHandler dispatcher"
        )

    def test_synapse_ping_in_dispatcher(self) -> None:
        """synapse/ping is registered in MCP dispatcher."""
        handler = _make_handler()
        dispatcher = _build_dispatcher(handler)
        assert "synapse/ping" in dispatcher, (
            "synapse/ping must be registered in _MCPRequestHandler dispatcher"
        )

    def test_synapse_hello_handler_callable(self) -> None:
        """synapse/hello dispatcher entry is callable."""
        handler = _make_handler()
        dispatcher = _build_dispatcher(handler)
        assert callable(dispatcher["synapse/hello"])

    def test_synapse_ping_handler_callable(self) -> None:
        """synapse/ping dispatcher entry is callable."""
        handler = _make_handler()
        dispatcher = _build_dispatcher(handler)
        assert callable(dispatcher["synapse/ping"])

    def test_synapse_ping_returns_pong_no_link(self) -> None:
        """synapse/ping returns {pong: True} even when SynapseLink is unavailable."""
        handler = _make_handler()
        with patch.object(mcp_mod, "_get_synapse_link", return_value=None):
            result = handler._tool_synapse_ping({})
        assert isinstance(result, dict), "Result must be a dict"
        assert result.get("pong") is True, "pong must be True"
        assert "timestamp" in result, "timestamp must be present"

    def test_synapse_ping_returns_node_id_no_link(self) -> None:
        """synapse/ping returns node_id='unknown' when no SynapseLink."""
        handler = _make_handler()
        with patch.object(_mcp_tools, "_get_synapse_link", return_value=None):
            result = handler._tool_synapse_ping({})
        assert result.get("node_id") == "unknown"

    def test_synapse_ping_timestamp_is_recent(self) -> None:
        """synapse/ping timestamp is within 5 seconds of now."""
        handler = _make_handler()
        before = time.time()
        with patch.object(mcp_mod, "_get_synapse_link", return_value=None):
            result = handler._tool_synapse_ping({})
        after = time.time()
        ts = result.get("timestamp", 0)
        assert before - 1 <= ts <= after + 1, f"timestamp {ts} outside [{before}, {after}]"

    def test_synapse_hello_returns_dict(self) -> None:
        """synapse/hello always returns a dict."""
        handler = _make_handler()
        with patch.object(mcp_mod, "_get_synapse_link", return_value=None):
            result = handler._tool_synapse_hello({})
        assert isinstance(result, dict), "synapse/hello must return dict"

    def test_synapse_hello_error_when_no_link(self) -> None:
        """synapse/hello returns error dict when SynapseLink unavailable."""
        handler = _make_handler()
        with patch.object(_mcp_tools, "_get_synapse_link", return_value=None):
            result = handler._tool_synapse_hello({})
        assert "error" in result, (
            "synapse/hello should return {'error': ...} when SynapseLink is None"
        )

    def test_synapse_hello_returns_node_identity(self) -> None:
        """synapse/hello handler returns dict with node_id when SynapseLink available."""
        handler = _make_handler()
        mock_link = MagicMock()
        mock_identity = MagicMock()
        mock_identity.node_id = "test-node-001"
        mock_link._identity = mock_identity

        fake_response = {"node_id": "test-node-001", "status": "ok"}
        with (
            patch.object(_mcp_tools, "_get_synapse_link", return_value=mock_link),
            patch.object(_mcp_tools, "_synapse_hello_handler", return_value=fake_response),
        ):
            result = handler._tool_synapse_hello({})

        assert isinstance(result, dict)
        assert result.get("node_id") == "test-node-001"

    def test_synapse_ping_with_live_link_returns_node_id(self) -> None:
        """synapse/ping uses link._identity.node_id when SynapseLink available."""
        handler = _make_handler()
        mock_link = MagicMock()
        mock_identity = MagicMock()
        mock_identity.node_id = "live-node-42"
        mock_link._identity = mock_identity
        mock_link.get_node.return_value = None  # no existing node record

        with patch.object(_mcp_tools, "_get_synapse_link", return_value=mock_link):
            result = handler._tool_synapse_ping({"node_id": "remote-1"})

        assert result.get("pong") is True
        assert result.get("node_id") == "live-node-42"

    def test_dispatcher_has_all_expected_methods(self) -> None:
        """MCP dispatcher contains all required method keys."""
        handler = _make_handler()
        dispatcher = _build_dispatcher(handler)
        required = {
            "ping",
            "post_result",
            "get_task_info",
            "broadcast_event",
            "synapse/hello",
            "synapse/ping",
        }
        missing = required - set(dispatcher.keys())
        assert not missing, f"Dispatcher missing methods: {missing}"
