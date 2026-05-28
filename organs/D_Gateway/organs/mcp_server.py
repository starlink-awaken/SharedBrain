"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L3
Summary: 'BosMcpServer: Exposes B-OS capabilities via Model Context Protocol.'
---
"""

from __future__ import annotations

import json
import logging
import threading
import urllib.request
from dataclasses import dataclass
from typing import Any

from nucleus.Z_Microkernel.facades import get_path_resolver
from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
from organs.D_Gateway.organs import mcp_tools as _mcp_tools
from organs.D_Gateway.organs.mcp_tools import (
    MCPToolRegistry,
    ToolContext,
    _ParamError,
    build_default_registry,
)
from organs.D_Gateway.organs.mcp_transport import _MCPRequestHandler, _ThreadingHTTPServer

_log = logging.getLogger(__name__)
_synapse_link: object | None = None


__all__ = [
    "BosMcpServer",
    "MCPServerManager",
    "MCPClient",
    "_ParamError",
]


@dataclass(frozen=True)
class McpTool:
    """Structured MCP tool descriptor loaded from skill config files."""

    name: str
    description: str
    input_schema: dict[str, Any]


class BosMcpServer(BaseMembrane):
    """
    [TRK-029] B-OS MCP 服务端
    将系统内部技能和器官能力转化为标准的 MCP Tools。
    """

    def __init__(self) -> None:
        super().__init__(metadata_path="organs/D-Gateway/organs/mcp_server.py")
        # Use PathResolverFacade to resolve skill paths
        self._path_resolver = get_path_resolver()
        self._registry: MCPToolRegistry | None = None

    async def list_tools(self) -> list[McpTool]:
        """
        列出所有作为 MCP Tool 暴露的能力。
        从配置目录加载技能定义。
        """
        tools: list[McpTool] = []
        # Load skills from config directory using PathResolverFacade
        config_dir = self._path_resolver.resolve("config/skills")
        if config_dir.exists():
            for skill_file in config_dir.glob("*.json"):
                try:
                    with open(skill_file, encoding="utf-8") as f:
                        skill = json.load(f)
                    for tool_def in skill.get("tools", []):
                        if not isinstance(tool_def, dict):
                            continue
                        tool_name = tool_def.get("name")
                        if not isinstance(tool_name, str):
                            continue
                        tool_description = tool_def.get("description", "B-OS Skill Tool")
                        if not isinstance(tool_description, str):
                            tool_description = "B-OS Skill Tool"
                        input_schema = tool_def.get("parameters", {"type": "object", "properties": {}})
                        if not isinstance(input_schema, dict):
                            input_schema = {"type": "object", "properties": {}}
                        tools.append(
                            McpTool(
                                name=tool_name,
                                description=tool_description,
                                input_schema=input_schema,
                            )
                        )
                except (json.JSONDecodeError, OSError):
                    continue

        return tools

    async def handle_tool_call(self, name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        """
        处理 MCP 工具调用请求，转发至已注册的 MCP 工具处理器。
        """
        _log.info("🔌 [MCP-Server] Handling tool call: %s", name)

        registry = self._get_registry()
        if registry.get(name) is None:
            return self._tool_error(
                "unknown_tool",
                f"Unknown MCP tool: {name}",
                detail={"tool": name},
            )
        try:
            return registry.dispatch(name, arguments, self._build_tool_context())
        except _ParamError as exc:
            return self._tool_error(
                "invalid_params",
                str(exc),
                detail={"tool": name},
            )
        except Exception as exc:  # noqa: BLE001
            _log.error("❌ [MCP-Server] Tool call failed: %s", exc)
            return self._tool_error(
                "tool_execution_failed",
                f"MCP tool '{name}' failed",
                detail={"tool": name, "error": str(exc)},
            )

    def _get_registry(self) -> MCPToolRegistry:
        if self._registry is None:
            self._registry = build_default_registry()
        return self._registry

    def _build_tool_context(self) -> ToolContext:
        handler_cls = _MCPRequestHandler
        file_lock = getattr(handler_cls, "_file_lock", None)
        if file_lock is None:
            file_lock = threading.Lock()
            handler_cls._file_lock = file_lock
        return ToolContext(
            data_dir=str(getattr(handler_cls, "DATA_DIR", "")),
            start_time=float(getattr(handler_cls, "_start_time", 0.0)),
            file_lock=file_lock,
        )

    @staticmethod
    def _tool_error(
        code: str,
        message: str,
        *,
        detail: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "status": "error",
            "code": code,
            "message": message,
        }
        if detail is not None:
            payload["detail"] = detail
        return payload


def _get_synapse_link() -> object | None:
    """Compatibility hook used by mcp_tools synapse handlers."""
    if _synapse_link is not None:
        return _synapse_link
    return _mcp_tools._get_synapse_link()


class MCPServerManager(BaseMembrane):
    """Compatibility MCP HTTP server manager used by daemon and integration tests."""

    def __init__(self) -> None:
        super().__init__(metadata_path="organs/D-Gateway/organs/mcp_server.py")
        self._server: _ThreadingHTTPServer | None = None
        self._thread: threading.Thread | None = None
        self.actual_port: int = 0
        self._handler_class = _MCPRequestHandler

    def start(self, port: int = 7421) -> None:
        """Start the MCP HTTP server in a background thread."""
        if self._server is not None:
            return

        handler = self._handler_class
        handler._registry = build_default_registry()
        handler._start_time = 0.0
        server = _ThreadingHTTPServer(("127.0.0.1", int(port)), handler)
        handler._start_time = 0.0
        handler._file_lock = threading.Lock()
        handler.DATA_DIR = getattr(handler, "DATA_DIR", "")
        self._server = server
        self.actual_port = int(server.server_port)
        handler._start_time = __import__("time").time()

        def _serve() -> None:
            try:
                server.serve_forever()
            except Exception as exc:  # noqa: BLE001
                _log.error("[MCPServerManager] serve_forever failed: %s", exc)

        self._thread = threading.Thread(target=_serve, name="mcp-server", daemon=True)
        self._thread.start()

    def stop(self) -> None:
        """Stop the MCP HTTP server."""
        if self._server is None:
            return
        try:
            self._server.shutdown()
            self._server.server_close()
        finally:
            self._server = None
            self.actual_port = 0

    def is_running(self) -> bool:
        return self._server is not None

    def get_endpoint(self) -> str:
        port = self.actual_port or 7421
        return f"http://127.0.0.1:{port}/mcp"


class MCPClient(BaseMembrane):
    """Compatibility MCP client used by bootstrap scripts and integration tests."""

    def __init__(self, endpoint: str) -> None:
        super().__init__(metadata_path="organs/D-Gateway/organs/mcp_server.py")
        self.endpoint = endpoint

    def _post(self, method: str, params: dict[str, object]) -> object:
        payload = json.dumps(
            {"jsonrpc": "2.0", "id": 1, "method": method, "params": params}
        ).encode("utf-8")
        req = urllib.request.Request(
            self.endpoint,
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        if isinstance(data, dict) and "result" in data:
            return data["result"]
        return data

    @staticmethod
    def _as_result_dict(result: object) -> dict[str, object]:
        if isinstance(result, dict):
            return result
        return {
            "status": "error",
            "code": "invalid_mcp_result_type",
            "message": "MCP endpoint returned a non-object result",
            "detail": {"result_type": type(result).__name__},
        }

    def ping(self) -> bool:
        result = self._post("synapse/ping", {})
        if isinstance(result, dict):
            return bool(result.get("pong", False))
        return bool(result)

    def post_result(self, task_id: str, worker_id: str, **kwargs: object) -> dict[str, object]:
        params = {"task_id": task_id, "worker_id": worker_id, **kwargs}
        return self._as_result_dict(self._post("post_result", params))

    def broadcast_event(self, event_type: str, source_worker_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        return self._as_result_dict(
            self._post(
                "broadcast_event",
                {
                    "event_type": event_type,
                    "source_worker_id": source_worker_id,
                    "payload": payload,
                },
            )
        )
