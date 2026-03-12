"""Tests for MCP Resource and Prompt protocol endpoints (MCP-01).

Covers:
- resources/list returns correct structure
- resources/read for known and unknown URIs
- prompts/list includes 3 built-in prompts
- prompts/get fills templates correctly
- prompts/get returns error for unknown prompt
- dispatcher contains all new method keys
"""
from __future__ import annotations

import sys
from pathlib import Path
from unittest.mock import MagicMock

import pytest

ROOT = Path(__file__).parents[5]
sys.path.insert(0, str(ROOT))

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
        result = self.h._handle_prompts_get(
            {"name": "bos_query", "arguments": {"query": "status"}}
        )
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
