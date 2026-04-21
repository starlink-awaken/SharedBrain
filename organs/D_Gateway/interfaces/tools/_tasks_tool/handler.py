# ---
# domain: D-Gateway
# layer: interfaces/tools
# status: active
# ---
from __future__ import annotations

from ...tool_interface_contract import ToolConfig, ToolRequest
from .tool import TasksTool


def tool_tasks_handler(params: dict, ctx) -> dict:
    """
    MCP handler for tasks_list namespace.

    Dispatches to TasksTool based on the ``action`` param:
      bos call bos://gateway/tool/tasks/list    → list tasks
      bos call bos://gateway/tool/tasks/get     → get task
      bos call bos://gateway/tool/tasks/create → create task
      bos call bos://gateway/tool/tasks/update → update task
      bos call bos://gateway/tool/tasks/complete → complete task
      bos call bos://gateway/tool/tasks/delete  → delete task
      bos call bos://gateway/tool/tasks/sources → list available sources
    """
    del ctx
    source = params.pop("source", "todoist")
    action = params.pop("action", "list")

    tool_config = ToolConfig(name="tasks", mcp_namespace="tasks_list")
    request = ToolRequest(tool_name="tasks", action=action, params=params, context={})

    tool = TasksTool(config=tool_config, source=source)
    result = tool.execute(request)

    return {
        "success": result.success,
        "data": result.data,
        "error": result.error,
        "metadata": result.metadata,
    }
