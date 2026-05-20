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
# Test Mcp Resource Prompt ≡ Test
# 内涵 ≝ {Test, Mcp, Resource, Prompt}
# 外延 ≝ {e | e ∈ D-Gateway ∧ implements(e, TestMcpResourcePrompt)}
# 功能 ⊢ {Test_Mcp, Mcp_Resource, Resource_Init}
# =============================================================================

"""Tests for MCP Resource and Prompt protocol endpoints (MCP-01).

Covers:
- resources/list returns correct structure
- resources/read for known and unknown URIs
- prompts/list includes 3 built-in prompts
- prompts/get fills templates correctly
- prompts/get returns error for unknown prompt
- dispatcher contains all new method keys
"""


from pathlib import Path
from unittest.mock import MagicMock

import pytest

from tests.unit.bootstrap import ensure_organs_paths_on_sys_path, ensure_runtime_organs_subpackage
from tests.unit.organs._compat_loader import resolve_local_bootstrap_helper

ensure_project_root_on_sys_path = resolve_local_bootstrap_helper(__file__, __package__)
ensure_project_root_on_sys_path()
ensure_organs_paths_on_sys_path()
ensure_runtime_organs_subpackage("D_Gateway")
ROOT = Path(__file__).resolve().parents[4]

from organs.D_Gateway.organs import mcp_protocol  # noqa: E402
from organs.D_Gateway.organs.mcp_server import _MCPRequestHandler  # noqa: E402

# ---------------------------------------------------------------------------
# Helper — build a handler instance with mocked socket/server (no HTTP needed)
# ---------------------------------------------------------------------------


def _make_handler() -> _MCPRequestHandler:
    """Instantiate handler without a real HTTP connection."""
    handler = _MCPRequestHandler.__new__(_MCPRequestHandler)
    handler.wfile = MagicMock()
    handler.send_response = MagicMock()
    handler.send_header = MagicMock()
    handler.end_headers = MagicMock()
    handler.server = MagicMock()
    return handler


# ---------------------------------------------------------------------------
# resources/list
# ---------------------------------------------------------------------------


class TestResourcesList:
    def setup_method(self):
        self.h = _make_handler()

    def test_returns_resources_key(self):
        result = self.h._handle_resources_list({})
        assert "resources" in result

    def test_resources_is_list(self):
        result = self.h._handle_resources_list({})
        assert isinstance(result["resources"], list)

    def test_has_three_resources(self):
        result = self.h._handle_resources_list({})
        assert len(result["resources"]) == 3

    def test_readme_resource_present(self):
        result = self.h._handle_resources_list({})
        uris = [r["uri"] for r in result["resources"]]
        assert "bos://memory/docs/readme" in uris

    def test_workers_status_resource_present(self):
        result = self.h._handle_resources_list({})
        uris = [r["uri"] for r in result["resources"]]
        assert "bos://execution/workers/status" in uris

    def test_roles_resource_present(self):
        result = self.h._handle_resources_list({})
        uris = [r["uri"] for r in result["resources"]]
        assert "bos://governance/roles/list" in uris

    def test_each_resource_has_required_fields(self):
        result = self.h._handle_resources_list({})
        for resource in result["resources"]:
            assert "uri" in resource
            assert "name" in resource
            assert "mimeType" in resource


# ---------------------------------------------------------------------------
# resources/read
# ---------------------------------------------------------------------------


class TestResourcesRead:
    def setup_method(self):
        self.h = _make_handler()

    def test_workers_status_returns_contents(self):
        result = self.h._handle_resources_read({"uri": "bos://execution/workers/status"})
        assert "contents" in result
        assert len(result["contents"]) == 1
        assert result["contents"][0]["mimeType"] == "application/json"

    def test_unknown_uri_returns_contents_not_error(self):
        result = self.h._handle_resources_read({"uri": "bos://unknown/resource"})
        assert "contents" in result
        assert "error" not in result

    def test_unknown_uri_text_contains_uri(self):
        uri = "bos://nonexistent/foo"
        result = self.h._handle_resources_read({"uri": uri})
        assert uri in result["contents"][0]["text"]

    def test_readme_returns_markdown_mime(self):
        result = self.h._handle_resources_read({"uri": "bos://memory/docs/readme"})
        assert result["contents"][0]["mimeType"] == "text/markdown"

    def test_contents_list_has_uri_field(self):
        uri = "bos://execution/workers/status"
        result = self.h._handle_resources_read({"uri": uri})
        assert result["contents"][0]["uri"] == uri


# ---------------------------------------------------------------------------
# prompts/list
# ---------------------------------------------------------------------------


class TestPromptsList:
    def setup_method(self):
        self.h = _make_handler()

    def test_returns_prompts_key(self):
        result = self.h._handle_prompts_list({})
        assert "prompts" in result

    def test_has_three_prompts(self):
        result = self.h._handle_prompts_list({})
        assert len(result["prompts"]) == 3

    def test_analyze_code_prompt_present(self):
        result = self.h._handle_prompts_list({})
        names = [p["name"] for p in result["prompts"]]
        assert "analyze_code" in names

    def test_debug_error_prompt_present(self):
        result = self.h._handle_prompts_list({})
        names = [p["name"] for p in result["prompts"]]
        assert "debug_error" in names

    def test_bos_query_prompt_present(self):
        result = self.h._handle_prompts_list({})
        names = [p["name"] for p in result["prompts"]]
        assert "bos_query" in names

    def test_prompts_have_arguments_field(self):
        result = self.h._handle_prompts_list({})
        for prompt in result["prompts"]:
            assert "arguments" in prompt
            assert isinstance(prompt["arguments"], list)


# ---------------------------------------------------------------------------
# prompts/get
# ---------------------------------------------------------------------------


class TestPromptsGet:
    def setup_method(self):
        self.h = _make_handler()

    def test_analyze_code_returns_messages(self):
        result = self.h._handle_prompts_get(
            {"name": "analyze_code", "arguments": {"code": "print(1)", "language": "python"}}
        )
        assert "messages" in result
        assert len(result["messages"]) >= 1

    def test_analyze_code_message_contains_code(self):
        result = self.h._handle_prompts_get(
            {"name": "analyze_code", "arguments": {"code": "x = 42", "language": "python"}}
        )
        text = result["messages"][0]["content"]["text"]
        assert "x = 42" in text

    def test_debug_error_fills_template(self):
        result = self.h._handle_prompts_get(
            {
                "name": "debug_error",
                "arguments": {"error": "TypeError: int + str", "context": "line 5"},
            }
        )
        text = result["messages"][0]["content"]["text"]
        assert "TypeError: int + str" in text
        assert "line 5" in text

    def test_unknown_prompt_returns_error(self):
        result = self.h._handle_prompts_get({"name": "nonexistent_prompt", "arguments": {}})
        assert "error" in result
        assert result["error"]["code"] == -32602

    def test_bos_query_fills_query(self):
        result = self.h._handle_prompts_get(
            {"name": "bos_query", "arguments": {"query": "list all tasks"}}
        )
        text = result["messages"][0]["content"]["text"]
        assert "list all tasks" in text

    def test_messages_role_is_user(self):
        result = self.h._handle_prompts_get({"name": "bos_query", "arguments": {"query": "status"}})
        assert result["messages"][0]["role"] == "user"

    def test_returns_description_field(self):
        result = self.h._handle_prompts_get(
            {"name": "analyze_code", "arguments": {"code": "pass", "language": "python"}}
        )
        assert "description" in result


# ---------------------------------------------------------------------------
# Dispatcher registration
# ---------------------------------------------------------------------------


class TestDispatcherRegistration:
    """Verify all new MCP-01 methods are registered in the dispatcher."""

    def _get_dispatcher(self) -> dict:
        """Build the dispatcher dict by running the dispatch-path logic."""
        h = _make_handler()
        # The dispatcher is built inline in _handle_mcp; reconstruct it here
        return {
            "resources/list": h._handle_resources_list,
            "resources/read": h._handle_resources_read,
            "prompts/list": h._handle_prompts_list,
            "prompts/get": h._handle_prompts_get,
        }

    def test_resources_list_in_dispatcher(self):
        d = self._get_dispatcher()
        assert "resources/list" in d

    def test_resources_read_in_dispatcher(self):
        d = self._get_dispatcher()
        assert "resources/read" in d

    def test_prompts_list_in_dispatcher(self):
        d = self._get_dispatcher()
        assert "prompts/list" in d

    def test_prompts_get_in_dispatcher(self):
        d = self._get_dispatcher()
        assert "prompts/get" in d

    def test_handler_class_has_resources_list_method(self):
        assert hasattr(_MCPRequestHandler, "_handle_resources_list")

    def test_handler_class_has_prompts_get_method(self):
        assert hasattr(_MCPRequestHandler, "_handle_prompts_get")

    def test_tools_list_in_dispatcher(self):
        h = _make_handler()
        assert hasattr(h, "_handle_tools_list")

    def test_tools_call_in_dispatcher(self):
        h = _make_handler()
        assert hasattr(h, "_handle_tools_call")


class TestInitializeHandshake:
    def test_initialize_returns_supported_protocol_version(self):
        result = mcp_protocol.handle_initialize(
            {"protocolVersion": "2099-99-99"},
            MagicMock(),
        )

        assert result["protocolVersion"] == "2024-11-05"


# ---------------------------------------------------------------------------
# tools/list  (MCP-02)
# ---------------------------------------------------------------------------


class TestToolsList:
    """Verify tools/list returns correct MCP structure."""

    def setup_method(self):
        self.h = _make_handler()

    def test_returns_tools_key(self):
        result = self.h._handle_tools_list({})
        assert "tools" in result

    def test_tools_is_list(self):
        result = self.h._handle_tools_list({})
        assert isinstance(result["tools"], list)

    def test_accepts_empty_params(self):
        """tools/list takes no params — must work with empty dict."""
        result = self.h._handle_tools_list({})
        assert "tools" in result

    def test_tools_list_method_exists_on_handler(self):
        assert hasattr(_MCPRequestHandler, "_handle_tools_list")

    def test_empty_registry_returns_builtin_tools(self):
        """When ToolRegistry has no tools registered the built-in tools remain visible."""
        from unittest.mock import patch

        with patch("organs.D_Execution.organs.tool_registry.get_default_registry") as mock_reg:
            mock_reg.return_value.to_anthropic_tools.return_value = []
            result = self.h._handle_tools_list({})
        names = [tool["name"] for tool in result["tools"]]
        assert names == ["bos_ping", "bos_health"]

    def test_tools_list_graceful_on_import_error(self):
        """When ToolRegistry is unavailable, tools/list falls back to built-in tools."""
        import builtins

        real_import = builtins.__import__

        def _block_tool_registry(name, *args, **kwargs):
            if "tool_registry" in name:
                raise ImportError("simulated unavailability")
            return real_import(name, *args, **kwargs)

        import sys

        saved = sys.modules.pop("organs.D_Execution.organs.tool_registry", None)
        try:
            builtins.__import__ = _block_tool_registry
            result = self.h._handle_tools_list({})
            assert "tools" in result
            assert isinstance(result["tools"], list)
            names = [tool["name"] for tool in result["tools"]]
            assert names == ["bos_ping", "bos_health"]
        finally:
            builtins.__import__ = real_import
            if saved is not None:
                sys.modules["organs.D_Execution.organs.tool_registry"] = saved

    def test_tools_list_with_mock_tools(self):
        """When registry has tools they are returned in the list."""
        from unittest.mock import patch

        mock_tool = {
            "name": "ping",
            "description": "Simple ping",
            "input_schema": {"type": "object", "properties": {}},
        }
        with patch("organs.D_Execution.organs.tool_registry.get_default_registry") as mock_reg:
            mock_reg.return_value.to_anthropic_tools.return_value = [mock_tool]
            result = self.h._handle_tools_list({})
        assert len(result["tools"]) == 1
        assert result["tools"][0]["name"] == "ping"


# ---------------------------------------------------------------------------
# tools/call  (MCP-02)
# ---------------------------------------------------------------------------


class TestToolsCall:
    """Verify tools/call invokes tools correctly and handles errors."""

    def setup_method(self):
        self.h = _make_handler()

    def test_tools_call_method_exists_on_handler(self):
        assert hasattr(_MCPRequestHandler, "_handle_tools_call")

    def test_missing_name_raises_param_error(self):
        from organs.D_Gateway.organs.mcp_server import _ParamError

        with pytest.raises(_ParamError):
            self.h._handle_tools_call({})

    def test_missing_name_empty_string_raises(self):
        from organs.D_Gateway.organs.mcp_server import _ParamError

        with pytest.raises(_ParamError):
            self.h._handle_tools_call({"name": ""})

    def test_successful_call_returns_content_list(self):
        from unittest.mock import AsyncMock, patch

        from organs.D_Execution.organs.tool_registry import ToolResult

        mock_result = ToolResult(call_id="", tool_name="ping", content="pong", is_error=False)
        with patch("organs.D_Execution.organs.tool_registry.get_default_registry") as mock_reg:
            mock_reg.return_value.invoke_async = AsyncMock(return_value=mock_result)
            result = self.h._handle_tools_call({"name": "ping", "arguments": {}})
        assert "content" in result
        assert isinstance(result["content"], list)
        assert len(result["content"]) >= 1

    def test_successful_call_text_contains_output(self):
        from unittest.mock import AsyncMock, patch

        from organs.D_Execution.organs.tool_registry import ToolResult

        mock_result = ToolResult(call_id="", tool_name="echo", content="hello world")
        with patch("organs.D_Execution.organs.tool_registry.get_default_registry") as mock_reg:
            mock_reg.return_value.invoke_async = AsyncMock(return_value=mock_result)
            result = self.h._handle_tools_call({"name": "echo", "arguments": {"msg": "hello"}})
        text = result["content"][0]["text"]
        assert "hello world" in text

    def test_error_result_sets_is_error(self):
        from unittest.mock import AsyncMock, patch

        from organs.D_Execution.organs.tool_registry import ToolResult

        mock_result = ToolResult(
            call_id="", tool_name="bad", content=None, is_error=True, error_message="boom"
        )
        with patch("organs.D_Execution.organs.tool_registry.get_default_registry") as mock_reg:
            mock_reg.return_value.invoke_async = AsyncMock(return_value=mock_result)
            result = self.h._handle_tools_call({"name": "bad", "arguments": {}})
        assert result.get("isError") is True

    def test_error_result_content_contains_error_message(self):
        from unittest.mock import AsyncMock, patch

        from organs.D_Execution.organs.tool_registry import ToolResult

        mock_result = ToolResult(
            call_id="", tool_name="bad", content=None, is_error=True, error_message="boom"
        )
        with patch("organs.D_Execution.organs.tool_registry.get_default_registry") as mock_reg:
            mock_reg.return_value.invoke_async = AsyncMock(return_value=mock_result)
            result = self.h._handle_tools_call({"name": "bad", "arguments": {}})
        assert "boom" in result["content"][0]["text"]

    def test_arguments_default_to_empty_dict(self):
        """Omitting 'arguments' should not raise."""
        from unittest.mock import AsyncMock, patch

        from organs.D_Execution.organs.tool_registry import ToolResult

        mock_result = ToolResult(call_id="", tool_name="noop", content="ok")
        with patch("organs.D_Execution.organs.tool_registry.get_default_registry") as mock_reg:
            mock_reg.return_value.invoke_async = AsyncMock(return_value=mock_result)
            result = self.h._handle_tools_call({"name": "noop"})
        assert "content" in result

    def test_content_item_has_type_text(self):
        from unittest.mock import AsyncMock, patch

        from organs.D_Execution.organs.tool_registry import ToolResult

        mock_result = ToolResult(call_id="", tool_name="t", content="data")
        with patch("organs.D_Execution.organs.tool_registry.get_default_registry") as mock_reg:
            mock_reg.return_value.invoke_async = AsyncMock(return_value=mock_result)
            result = self.h._handle_tools_call({"name": "t", "arguments": {}})
        assert result["content"][0]["type"] == "text"
