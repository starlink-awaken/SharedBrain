from __future__ import annotations

from importlib import import_module

from organs.D_Gateway.interfaces.tool_interface_contract import (
    ToolConfig as ContractToolConfig,
)
from organs.D_Gateway.interfaces.tool_interface_contract import (
    ToolRequest as ContractToolRequest,
)
from organs.D_Gateway.interfaces.tool_interface_contract import (
    ToolResult as ContractToolResult,
)
from organs.D_Gateway.interfaces.tool_interface_contract import (
    ToolStatus as ContractToolStatus,
)
from organs.D_Gateway.interfaces.tools.tasks_tool import (
    Task,
    TaskPriority,
    TaskStatusEnum,
    TasksTool,
    ToolConfig,
    ToolRequest,
    ToolResult,
    ToolStatus,
    tool_tasks_handler,
)


def test_tasks_tool_facade_reexports_public_contract_and_internal_impl() -> None:
    """Tasks tool public seam should stay on the façade while implementation moves internal."""

    facade_module = import_module("organs.D_Gateway.interfaces.tools.tasks_tool")

    assert ToolRequest is ContractToolRequest
    assert ToolConfig is ContractToolConfig
    assert ToolResult is ContractToolResult
    assert ToolStatus is ContractToolStatus

    assert {
        "TasksTool",
        "Task",
        "TaskPriority",
        "TaskStatusEnum",
        "tool_tasks_handler",
        "ToolRequest",
        "ToolConfig",
        "ToolResult",
        "ToolStatus",
    }.issubset(set(facade_module.__all__))

    assert TasksTool.__module__ == "organs.D_Gateway.interfaces.tools._tasks_tool.tool"
    assert Task.__module__ == "organs.D_Gateway.interfaces.tools._tasks_tool.models"
    assert TaskPriority.__module__ == "organs.D_Gateway.interfaces.tools._tasks_tool.models"
    assert TaskStatusEnum.__module__ == "organs.D_Gateway.interfaces.tools._tasks_tool.models"
    assert tool_tasks_handler.__module__ == "organs.D_Gateway.interfaces.tools._tasks_tool.handler"
