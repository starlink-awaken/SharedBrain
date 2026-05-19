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
# Tool ≡ Tool
# 内涵 ≝ {Tool}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Tool)}
# 功能 ⊢ {Init_Tool, Execute_Tool, Validate_Tool}
# =============================================================================

# ---
# domain: D-Gateway
# layer: interfaces/tools
# status: active
# ---

import logging

from ...base_tool import BaseTool
from ...tool_interface_contract import ToolConfig, ToolRequest, ToolResult, ToolStatus
from .adapters import (
    AppleRemindersAdapter,
    LinearAdapter,
    NotionAdapter,
    TaskSourceAdapter,
    TodoistAdapter,
)
from .factgraph import _record_to_factgraph
from .models import Task, TaskPriority

_log = logging.getLogger(__name__)


class TasksTool(BaseTool):
    """
    Multi-source task management tool for the digital twin.

    Wraps Todoist, Linear, Notion, and Apple Reminders adapters behind
    a single BaseTool interface, exposed as bos://tool/tasks/{action}.

    Task state changes are automatically recorded to FactGraph.
    """

    tool_name = "tasks"
    _adapters: dict[str, TaskSourceAdapter] = {}

    def __init__(self, config: ToolConfig | None = None, source: str = "todoist") -> None:
        super().__init__(config or ToolConfig(name="tasks", mcp_namespace="tasks_list"))
        self._source = source
        self._adapters = {}
        self._init_adapters()

    def _init_adapters(self) -> None:
        """Lazily initialize available adapters based on environment."""
        for cls, name in [
            (TodoistAdapter, "todoist"),
            (LinearAdapter, "linear"),
            (NotionAdapter, "notion"),
            (AppleRemindersAdapter, "apple_reminders"),
        ]:
            try:
                adapter = cls()
                self._adapters[name] = adapter
                _log.info("[TasksTool] Registered adapter: %s", name)
            except Exception:  # noqa: BLE001
                pass

    @property
    def _active_adapter(self) -> TaskSourceAdapter | None:
        return self._adapters.get(self._source)

    def _do_execute(self, request: ToolRequest) -> ToolResult:
        action = request.action

        if action == "list":
            return self._list_tasks(request)
        if action == "get":
            return self._get_task(request)
        if action == "create":
            return self._create_task(request)
        if action == "update":
            return self._update_task(request)
        if action == "complete":
            return self._complete_task(request)
        if action == "delete":
            return self._delete_task(request)
        if action == "sources":
            return self._list_sources()
        return ToolResult(
            success=False,
            error=f"Unknown action: '{action}'. Supported: list, get, create, update, complete, delete, sources",
            metadata={"tool": "tasks", "action": action},
            status=ToolStatus.FAILURE,
        )

    def _get_adapter(self) -> tuple[TaskSourceAdapter | None, str | None]:
        adapter = self._active_adapter
        if adapter is None:
            return None, f"No adapter available for source '{self._source}'. Available: {list(self._adapters.keys())}"
        return adapter, None

    def _list_tasks(self, request: ToolRequest) -> ToolResult:
        adapter, err = self._get_adapter()
        if err:
            return ToolResult(success=False, error=err, metadata={"tool": "tasks"}, status=ToolStatus.FAILURE)
        task_filter = request.params.get("filter")
        project_id = request.params.get("project_id")
        try:
            tasks = adapter.list_tasks(task_filter=task_filter, project_id=project_id)  # type: ignore[arg-type]
            return ToolResult(
                success=True,
                data=[t.to_dict() for t in tasks],
                metadata={"count": len(tasks), "source": self._source},
                status=ToolStatus.SUCCESS,
            )
        except Exception as exc:  # noqa: BLE001
            return ToolResult(success=False, error=str(exc), metadata={"tool": "tasks"}, status=ToolStatus.FAILURE)

    def _get_task(self, request: ToolRequest) -> ToolResult:
        adapter, err = self._get_adapter()
        if err:
            return ToolResult(success=False, error=err, metadata={"tool": "tasks"}, status=ToolStatus.FAILURE)
        task_id = request.params.get("task_id")
        if not task_id:
            return ToolResult(success=False, error="task_id is required", metadata={"tool": "tasks"}, status=ToolStatus.FAILURE)
        try:
            task = adapter.get_task(task_id)  # type: ignore[arg-type]
            if task is None:
                return ToolResult(success=False, error=f"Task '{task_id}' not found", metadata={"tool": "tasks"}, status=ToolStatus.FAILURE)
            return ToolResult(success=True, data=task.to_dict(), metadata={"source": self._source}, status=ToolStatus.SUCCESS)
        except Exception as exc:  # noqa: BLE001
            return ToolResult(success=False, error=str(exc), metadata={"tool": "tasks"}, status=ToolStatus.FAILURE)

    def _create_task(self, request: ToolRequest) -> ToolResult:
        adapter, err = self._get_adapter()
        if err:
            return ToolResult(success=False, error=err, metadata={"tool": "tasks"}, status=ToolStatus.FAILURE)
        title = request.params.get("title")
        if not title:
            return ToolResult(success=False, error="title is required", metadata={"tool": "tasks"}, status=ToolStatus.FAILURE)
        try:
            task = adapter.create_task(
                title=title,
                description=request.params.get("description", ""),
                due_date=request.params.get("due_date"),
                priority=TaskPriority(request.params.get("priority", "none")),
                project=request.params.get("project"),
            )
            _record_to_factgraph("task_created", task)
            return ToolResult(success=True, data=task.to_dict(), metadata={"source": self._source}, status=ToolStatus.SUCCESS)
        except Exception as exc:  # noqa: BLE001
            return ToolResult(success=False, error=str(exc), metadata={"tool": "tasks"}, status=ToolStatus.FAILURE)

    def _update_task(self, request: ToolRequest) -> ToolResult:
        adapter, err = self._get_adapter()
        if err:
            return ToolResult(success=False, error=err, metadata={"tool": "tasks"}, status=ToolStatus.FAILURE)
        task_id = request.params.get("task_id")
        if not task_id:
            return ToolResult(success=False, error="task_id is required", metadata={"tool": "tasks"}, status=ToolStatus.FAILURE)
        try:
            updates = request.params.get("updates", {})
            task = adapter.update_task(task_id, updates)  # type: ignore[arg-type]
            _record_to_factgraph("task_updated", task, {"updates": updates})
            return ToolResult(success=True, data=task.to_dict(), metadata={"source": self._source}, status=ToolStatus.SUCCESS)
        except Exception as exc:  # noqa: BLE001
            return ToolResult(success=False, error=str(exc), metadata={"tool": "tasks"}, status=ToolStatus.FAILURE)

    def _complete_task(self, request: ToolRequest) -> ToolResult:
        adapter, err = self._get_adapter()
        if err:
            return ToolResult(success=False, error=err, metadata={"tool": "tasks"}, status=ToolStatus.FAILURE)
        task_id = request.params.get("task_id")
        if not task_id:
            return ToolResult(success=False, error="task_id is required", metadata={"tool": "tasks"}, status=ToolStatus.FAILURE)
        try:
            task = adapter.complete_task(task_id)  # type: ignore[arg-type]
            _record_to_factgraph("task_completed", task)
            return ToolResult(success=True, data=task.to_dict(), metadata={"source": self._source}, status=ToolStatus.SUCCESS)
        except Exception as exc:  # noqa: BLE001
            return ToolResult(success=False, error=str(exc), metadata={"tool": "tasks"}, status=ToolStatus.FAILURE)

    def _delete_task(self, request: ToolRequest) -> ToolResult:
        adapter, err = self._get_adapter()
        if err:
            return ToolResult(success=False, error=err, metadata={"tool": "tasks"}, status=ToolStatus.FAILURE)
        task_id = request.params.get("task_id")
        if not task_id:
            return ToolResult(success=False, error="task_id is required", metadata={"tool": "tasks"}, status=ToolStatus.FAILURE)
        try:
            ok = adapter.delete_task(task_id)  # type: ignore[arg-type]
            if ok:
                _record_to_factgraph("task_deleted", Task(id=task_id, title="", source=self._source))
                return ToolResult(success=True, data={"deleted": True, "task_id": task_id}, metadata={"source": self._source}, status=ToolStatus.SUCCESS)
            return ToolResult(success=False, error=f"Failed to delete task '{task_id}'", metadata={"tool": "tasks"}, status=ToolStatus.FAILURE)
        except Exception as exc:  # noqa: BLE001
            return ToolResult(success=False, error=str(exc), metadata={"tool": "tasks"}, status=ToolStatus.FAILURE)

    def _list_sources(self) -> ToolResult:
        sources = list(self._adapters.keys())
        return ToolResult(
            success=True,
            data={"active_source": self._source, "available_sources": sources},
            metadata={"count": len(sources)},
            status=ToolStatus.SUCCESS,
        )
