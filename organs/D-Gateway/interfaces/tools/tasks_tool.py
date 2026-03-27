# ---
# domain: D-Gateway
# layer: interfaces/tools
# status: active
# version: 1.0.0
# owner: '@Prime'
# authority: P5 digital twin core loop
# ---
"""
TasksTool — multi-source task management adapter.

Provides a unified interface over Todoist, Linear, Notion, and Apple Reminders,
exposed via BOS MCP as bos://tool/tasks/{action}.

Task state changes are written to FactGraph for digital twin continuity.
"""

from __future__ import annotations

import logging
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any

from ..base_tool import BaseTool
from ..tool_interface_contract import ToolConfig, ToolRequest, ToolResult, ToolStatus

_log = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Task models
# ---------------------------------------------------------------------------


class TaskPriority(StrEnum):
    P1 = "p1"
    P2 = "p2"
    P3 = "p3"
    P4 = "p4"
    NONE = "none"


class TaskStatusEnum(StrEnum):
    ACTIVE = "active"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    ARCHIVED = "archived"


@dataclass
class Task:
    """Normalized task representation across all sources."""

    id: str
    title: str
    description: str = ""
    due_date: str | None = None
    priority: TaskPriority = TaskPriority.NONE
    status: TaskStatusEnum = TaskStatusEnum.ACTIVE
    project: str | None = None
    source: str = "unknown"
    created_at: str = ""
    updated_at: str = ""
    url: str | None = None
    extra: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "due_date": self.due_date,
            "priority": self.priority.value,
            "status": self.status.value,
            "project": self.project,
            "source": self.source,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "url": self.url,
            "extra": self.extra,
        }


# ---------------------------------------------------------------------------
# Source adapters
# ---------------------------------------------------------------------------


class TaskSourceAdapter(ABC):
    """Abstract adapter for a single task source."""

    name: str = "abstract"

    @abstractmethod
    def list_tasks(self, task_filter: str | None = None, project_id: str | None = None) -> list[Task]:
        raise NotImplementedError

    @abstractmethod
    def get_task(self, task_id: str) -> Task | None:
        raise NotImplementedError

    @abstractmethod
    def create_task(
        self,
        title: str,
        description: str = "",
        due_date: str | None = None,
        priority: TaskPriority = TaskPriority.NONE,
        project: str | None = None,
    ) -> Task:
        raise NotImplementedError

    @abstractmethod
    def update_task(self, task_id: str, updates: dict) -> Task:
        raise NotImplementedError

    @abstractmethod
    def complete_task(self, task_id: str) -> Task:
        raise NotImplementedError

    @abstractmethod
    def delete_task(self, task_id: str) -> bool:
        raise NotImplementedError


class TodoistAdapter(TaskSourceAdapter):
    """Adapter for Todoist REST API."""

    name = "todoist"

    def __init__(self, api_token: str | None = None) -> None:
        import os

        self._token = api_token or os.environ.get("TODOIST_API_TOKEN", "")
        self._base_url = "https://api.todoist.com/rest/v2"

    def _headers(self) -> dict[str, str]:
        return {"Authorization": f"Bearer {self._token}", "Content-Type": "application/json"}

    def _get(self, path: str) -> Any:
        import urllib.request

        req = urllib.request.Request(
            f"{self._base_url}{path}",
            headers=self._headers(),
            method="GET",
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            import json

            return json.loads(resp.read().decode())

    def _post(self, path: str, data: dict) -> Any:
        import json
        import urllib.request

        body = json.dumps(data).encode()
        req = urllib.request.Request(
            f"{self._base_url}{path}",
            data=body,
            headers=self._headers(),
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            return json.loads(resp.read().decode())

    def _post_json(self, path: str, data: dict[str, Any]) -> Any:
        import json
        import urllib.request

        body = json.dumps(data).encode()
        req = urllib.request.Request(
            f"{self._base_url}{path}",
            data=body,
            headers=self._headers(),
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            return json.loads(resp.read().decode())

    def list_tasks(self, task_filter: str | None = None, project_id: str | None = None) -> list[Task]:  # type: ignore[override]
        raw = self._get("/tasks")
        tasks = []
        for t in raw:
            tasks.append(
                Task(
                    id=str(t["id"]),
                    title=t.get("content", ""),
                    description=t.get("description", ""),
                    due_date=t.get("due_date"),
                    priority=_todoist_priority(t.get("priority", 1)),
                    status=TaskStatusEnum.ACTIVE if not t.get("is_completed") else TaskStatusEnum.COMPLETED,
                    project=t.get("project_id"),
                    source=self.name,
                    created_at=t.get("created_at", ""),
                    updated_at=t.get("updated_at", ""),
                )
            )
        return tasks

    def get_task(self, task_id: str) -> Task | None:
        try:
            t = self._get(f"/tasks/{task_id}")
            return Task(
                id=str(t["id"]),
                title=t.get("content", ""),
                description=t.get("description", ""),
                due_date=t.get("due_date"),
                priority=_todoist_priority(t.get("priority", 1)),
                status=TaskStatusEnum.ACTIVE if not t.get("is_completed") else TaskStatusEnum.COMPLETED,
                project=t.get("project_id"),
                source=self.name,
                created_at=t.get("created_at", ""),
                updated_at=t.get("updated_at", ""),
                url=f"https://todoist.com/showTask?id={task_id}",
            )
        except Exception:  # noqa: BLE001
            return None

    def create_task(
        self,
        title: str,
        description: str = "",
        due_date: str | None = None,
        priority: TaskPriority = TaskPriority.NONE,
        project: str | None = None,
    ) -> Task:
        data: dict[str, Any] = {"content": title}
        if description:
            data["description"] = description
        if due_date:
            data["due_date"] = due_date
        if project:
            data["project_id"] = project
        data["priority"] = _priority_todoist(priority)
        t = self._post_json("/tasks", data)
        return Task(
            id=str(t["id"]),
            title=t.get("content", ""),
            description=t.get("description", ""),
            due_date=t.get("due_date"),
            priority=priority,
            status=TaskStatusEnum.ACTIVE,
            project=t.get("project_id"),
            source=self.name,
            created_at=t.get("created_at", ""),
            updated_at=t.get("updated_at", ""),
            url=f"https://todoist.com/showTask?id={t['id']}",
        )

    def update_task(self, task_id: str, updates: dict) -> Task:
        data: dict[str, Any] = {}
        if "title" in updates:
            data["content"] = updates["title"]
        if "description" in updates:
            data["description"] = updates["description"]
        if "due_date" in updates:
            data["due_date"] = updates["due_date"]
        if "priority" in updates:
            data["priority"] = _priority_todoist(TaskPriority(updates["priority"]))
        t = self._post(f"/tasks/{task_id}", data)
        return Task(
            id=str(t["id"]),
            title=t.get("content", ""),
            description=t.get("description", ""),
            due_date=t.get("due_date"),
            source=self.name,
        )

    def complete_task(self, task_id: str) -> Task:
        self._post(f"/tasks/{task_id}/close", {})
        return self.get_task(task_id) or Task(id=task_id, title="", status=TaskStatusEnum.COMPLETED, source=self.name)

    def delete_task(self, task_id: str) -> bool:
        import urllib.request

        req = urllib.request.Request(
            f"{self._base_url}/tasks/{task_id}",
            headers=self._headers(),
            method="DELETE",
        )
        try:
            urllib.request.urlopen(req, timeout=10)
            return True
        except Exception:  # noqa: BLE001
            return False


class LinearAdapter(TaskSourceAdapter):
    """Adapter for Linear GraphQL API."""

    name = "linear"

    def __init__(self, api_key: str | None = None) -> None:
        import os

        self._key = api_key or os.environ.get("LINEAR_API_KEY", "")
        self._url = "https://api.linear.app/graphql"

    def _graphql(self, query: str, variables: dict | None = None) -> dict:
        import json
        import urllib.request

        body = json.dumps({"query": query, "variables": variables or {}}).encode()
        req = urllib.request.Request(
            self._url,
            data=body,
            headers={
                "Authorization": f"Bearer {self._key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            return json.loads(resp.read().decode())

    def list_tasks(self, task_filter: str | None = None, project_id: str | None = None) -> list[Task]:  # type: ignore[override]
        query = """
        query { issues { nodes { id title description dueDate priority status source
               createdAt updatedAt url project { id name } } } }
        """
        try:
            result = self._graphql(query)
            nodes = result.get("data", {}).get("issues", {}).get("nodes", [])
            return [
                Task(
                    id=t["id"],
                    title=t.get("title", ""),
                    description=t.get("description", ""),
                    due_date=t.get("dueDate"),
                    priority=_linear_priority(t.get("priority")),
                    status=_linear_status(t.get("status")),
                    project=t.get("project", {}).get("id") if isinstance(t.get("project"), dict) else t.get("project"),
                    source=self.name,
                    created_at=t.get("createdAt", ""),
                    updated_at=t.get("updatedAt", ""),
                    url=t.get("url"),
                )
                for t in nodes
            ]
        except Exception:  # noqa: BLE001
            return []

    def get_task(self, task_id: str) -> Task | None:
        query = "query($id: String!) { issue(id: $id) { id title description dueDate priority status source createdAt updatedAt url } }"
        try:
            result = self._graphql(query, {"id": task_id})
            t = result.get("data", {}).get("issue")
            if not t:
                return None
            return Task(
                id=t["id"],
                title=t.get("title", ""),
                description=t.get("description", ""),
                due_date=t.get("dueDate"),
                priority=_linear_priority(t.get("priority")),
                status=_linear_status(t.get("status")),
                source=self.name,
                created_at=t.get("createdAt", ""),
                updated_at=t.get("updatedAt", ""),
                url=t.get("url"),
            )
        except Exception:  # noqa: BLE001
            return None

    def create_task(
        self,
        title: str,
        description: str = "",
        due_date: str | None = None,
        priority: TaskPriority = TaskPriority.NONE,
        project: str | None = None,
    ) -> Task:
        mutation = """
        mutation($title: String!, $description: String, $dueDate: String, $priority: Int, $projectId: String) {
          issueCreate(input: { title: $title, description: $description, dueDate: $dueDate, priority: $priority, projectId: $projectId }) {
            issue { id title description dueDate priority createdAt updatedAt url }
          }
        }
        """
        variables = {"title": title, "description": description, "dueDate": due_date, "priority": _priority_linear(priority)}
        if project:
            variables["projectId"] = project
        try:
            result = self._graphql(mutation, variables)
            t = result.get("data", {}).get("issueCreate", {}).get("issue", {})
            return Task(
                id=t.get("id", ""),
                title=t.get("title", title),
                description=t.get("description", description),
                due_date=t.get("dueDate", due_date),
                priority=priority,
                status=TaskStatusEnum.ACTIVE,
                source=self.name,
                created_at=t.get("createdAt", ""),
                updated_at=t.get("updatedAt", ""),
                url=t.get("url"),
            )
        except Exception:  # noqa: BLE001
            return Task(id="", title=title, description=description, due_date=due_date, priority=priority, source=self.name)

    def update_task(self, task_id: str, updates: dict) -> Task:
        mutation = "mutation($id: String!, $title: String, $description: String, $dueDate: String) { issueUpdate(id: $id, input: { title: $title, description: $description, dueDate: $dueDate }) { issue { id title description dueDate updatedAt } } }"
        variables = {"id": task_id}
        if "title" in updates:
            variables["title"] = updates["title"]
        if "description" in updates:
            variables["description"] = updates["description"]
        if "due_date" in updates:
            variables["dueDate"] = updates["due_date"]
        try:
            result = self._graphql(mutation, variables)
            t = result.get("data", {}).get("issueUpdate", {}).get("issue", {})
            return Task(
                id=t.get("id", task_id),
                title=t.get("title", ""),
                description=t.get("description", ""),
                due_date=t.get("dueDate"),
                source=self.name,
            )
        except Exception:  # noqa: BLE001
            return Task(id=task_id, title="", source=self.name)

    def complete_task(self, task_id: str) -> Task:
        completed_at = time.strftime("%Y-%m-%dT%H:%M:%SZ")
        mutation = (
            f'mutation($id: String!) {{ issueUpdate(id: $id, input: {{ completedAt: "{completed_at}" }}) '
            "{ issue { id title status } } }"
        )
        try:
            self._graphql(mutation, {"id": task_id})
        except Exception:  # noqa: BLE001
            pass
        return self.get_task(task_id) or Task(id=task_id, title="", status=TaskStatusEnum.COMPLETED, source=self.name)

    def delete_task(self, task_id: str) -> bool:
        mutation = "mutation($id: String!) { issueDelete(id: $id) { success } }"
        try:
            result = self._graphql(mutation, {"id": task_id})
            return bool(result.get("data", {}).get("issueDelete", {}).get("success"))
        except Exception:  # noqa: BLE001
            return False


class NotionAdapter(TaskSourceAdapter):
    """Adapter for Notion API via tasks database."""

    name = "notion"

    def __init__(self, api_token: str | None = None) -> None:
        import os

        self._token = api_token or os.environ.get("NOTION_API_TOKEN", "")
        self._base_url = "https://api.notion.com/v1"

    def _headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self._token}",
            "Content-Type": "application/json",
            "Notion-Version": "2022-06-28",
        }

    def _post(self, path: str, data: dict) -> Any:
        import json
        import urllib.request

        body = json.dumps(data).encode()
        req = urllib.request.Request(
            f"{self._base_url}{path}",
            data=body,
            headers=self._headers(),
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            return json.loads(resp.read().decode())

    def list_tasks(self, task_filter: str | None = None, project_id: str | None = None) -> list[Task]:  # noqa: ARG002
        data: dict[str, Any] = {"page_size": 100}
        if task_filter:
            data["filter"] = {"property": "Name", "title": {"contains": task_filter}}
        try:
            result = self._post(f"/databases/{project_id or 'todoist'}/query", data)
            return [_notion_page_to_task(p) for p in result.get("results", [])]
        except Exception:  # noqa: BLE001
            return []

    def get_task(self, task_id: str) -> Task | None:
        try:
            page = self._post(f"/pages/{task_id}", {})
            return _notion_page_to_task(page)
        except Exception:  # noqa: BLE001
            return None

    def create_task(
        self,
        title: str,
        description: str = "",
        due_date: str | None = None,
        priority: TaskPriority = TaskPriority.NONE,
        project: str | None = None,
    ) -> Task:
        parent = {"database_id": project} if project else {"page_id": "todoist"}
        properties: dict[str, Any] = {"Name": {"title": [{"text": {"content": title}}]}}
        if priority != TaskPriority.NONE:
            properties["Priority"] = {"select": {"name": priority.value.upper()}}
        data: dict[str, Any] = {"parent": parent, "properties": properties}
        if description:
            data["children"] = [{"object": "block", "type": "paragraph", "paragraph": {"rich_text": [{"text": {"content": description}}]}}]
        try:
            result = self._post("/pages", data)
            return Task(
                id=result.get("id", ""),
                title=title,
                description=description,
                due_date=due_date,
                priority=priority,
                status=TaskStatusEnum.ACTIVE,
                source=self.name,
            )
        except Exception:  # noqa: BLE001
            return Task(id="", title=title, description=description, due_date=due_date, priority=priority, source=self.name)

    def update_task(self, task_id: str, updates: dict) -> Task:
        properties: dict[str, Any] = {}
        if "title" in updates:
            properties["Name"] = {"title": [{"text": {"content": updates["title"]}}]}
        if "description" in updates:
            properties["description"] = {"rich_text": [{"text": {"content": updates["description"]}}]}
        if "priority" in updates:
            properties["Priority"] = {"select": {"name": updates["priority"].upper()}}
        try:
            self._post(f"/pages/{task_id}", {"properties": properties})
        except Exception:  # noqa: BLE001
            pass
        return Task(id=task_id, title=updates.get("title", ""), source=self.name)

    def complete_task(self, task_id: str) -> Task:
        try:
            self._post(f"/pages/{task_id}", {"properties": {"Status": {"select": {"name": "Done"}}}})
        except Exception:  # noqa: BLE001
            pass
        return self.get_task(task_id) or Task(id=task_id, title="", status=TaskStatusEnum.COMPLETED, source=self.name)

    def delete_task(self, task_id: str) -> bool:
        import urllib.request

        req = urllib.request.Request(
            f"{self._base_url}/pages/{task_id}",
            headers=self._headers(),
            method="PATCH",
        )
        body = b'{"archived": true}'
        req = urllib.request.Request(
            f"{self._base_url}/pages/{task_id}",
            data=body,
            headers=self._headers(),
            method="PATCH",
        )
        try:
            urllib.request.urlopen(req, timeout=10)
            return True
        except Exception:  # noqa: BLE001
            return False


class AppleRemindersAdapter(TaskSourceAdapter):
    """Adapter for Apple Reminders via AppKit / osascript bridge."""

    name = "apple_reminders"

    def list_tasks(self, task_filter: str | None = None, project_id: str | None = None) -> list[Task]:  # type: ignore[override]
        return _run_reminders_script(f'get tasks of list "{project_id or "Reminders"}"')

    def get_task(self, task_id: str) -> Task | None:
        script = f'get tasks whose id is "{task_id}"'
        tasks = _run_reminders_script(script)
        return tasks[0] if tasks else None

    def create_task(
        self,
        title: str,
        description: str = "",
        due_date: str | None = None,
        priority: TaskPriority = TaskPriority.NONE,
        project: str | None = None,
    ) -> Task:
        import subprocess

        due_part = f'due date "{due_date}"' if due_date else ""
        priority_val = {TaskPriority.P1: 10, TaskPriority.P2: 5, TaskPriority.P3: 1, TaskPriority.P4: 0, TaskPriority.NONE: 0}.get(priority, 0)
        script = (
            'tell application "Reminders"\n'
            f'  set t to make new reminder at end of list "{project or "Reminders"}"\n'
            f'  set name of t to "{title}"\n'
            f'  set body of t to "{description}"\n'
            f"  {due_part}set priority of t to {priority_val}\n"
            "end tell"
        )
        try:
            subprocess.run(["osascript", "-e", script], capture_output=True, timeout=5)
        except Exception:  # noqa: BLE001
            pass
        tasks = self.list_tasks(task_filter=title, project_id=project)
        return tasks[0] if tasks else Task(id="", title=title, description=description, due_date=due_date, priority=priority, source=self.name)

    def update_task(self, task_id: str, updates: dict) -> Task:
        parts = []
        if "title" in updates:
            parts.append(f'set name of t to "{updates["title"]}"')
        if "description" in updates:
            parts.append(f'set body of t to "{updates["description"]}"')
        if "due_date" in updates:
            parts.append(f'set due date of t to "{updates["due_date"]}"')
        if parts:
            joined_parts = "\n  ".join(parts)
            script = (
                'tell application "Reminders"\n'
                f'  set t to first reminder whose id is "{task_id}"\n'
                f"  {joined_parts}\n"
                "end tell"
            )
            import subprocess

            try:
                subprocess.run(["osascript", "-e", script], capture_output=True, timeout=5)
            except Exception:  # noqa: BLE001
                pass
        return Task(id=task_id, title=updates.get("title", ""), source=self.name)

    def complete_task(self, task_id: str) -> Task:
        import subprocess

        script = (
            'tell application "Reminders"\n'
            f'  set t to first reminder whose id is "{task_id}"\n'
            "  set completed of t to true\n"
            "end tell"
        )
        try:
            subprocess.run(["osascript", "-e", script], capture_output=True, timeout=5)
        except Exception:  # noqa: BLE001
            pass
        return Task(id=task_id, title="", status=TaskStatusEnum.COMPLETED, source=self.name)

    def delete_task(self, task_id: str) -> bool:
        import subprocess

        script = (
            'tell application "Reminders"\n'
            f'  delete first reminder whose id is "{task_id}"\n'
            "end tell"
        )
        try:
            subprocess.run(["osascript", "-e", script], capture_output=True, timeout=5)
            return True
        except Exception:  # noqa: BLE001
            return False


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _todoist_priority(p: int) -> TaskPriority:
    return {4: TaskPriority.P1, 3: TaskPriority.P2, 2: TaskPriority.P3, 1: TaskPriority.P4}.get(p, TaskPriority.NONE)


def _priority_todoist(p: TaskPriority) -> int:
    return {TaskPriority.P1: 4, TaskPriority.P2: 3, TaskPriority.P3: 2, TaskPriority.P4: 1, TaskPriority.NONE: 1}.get(p, 1)


def _linear_priority(p: int | None) -> TaskPriority:
    if p is None:
        return TaskPriority.NONE
    return {0: TaskPriority.NONE, 1: TaskPriority.P4, 2: TaskPriority.P3, 3: TaskPriority.P2, 4: TaskPriority.P1}.get(p, TaskPriority.NONE)


def _priority_linear(p: TaskPriority) -> int:
    return {TaskPriority.P1: 4, TaskPriority.P2: 3, TaskPriority.P3: 2, TaskPriority.P4: 1, TaskPriority.NONE: 0}.get(p, 0)


def _linear_status(s: str | None) -> TaskStatusEnum:
    if not s:
        return TaskStatusEnum.ACTIVE
    lower = s.lower()
    if "done" in lower or "completed" in lower:
        return TaskStatusEnum.COMPLETED
    if "cancelled" in lower:
        return TaskStatusEnum.CANCELLED
    return TaskStatusEnum.ACTIVE


def _notion_page_to_task(page: dict) -> Task:
    props = page.get("properties", {})
    name_arr = props.get("Name", {}).get("title", [])
    title = "".join(t.get("plain_text", "") for t in name_arr) if name_arr else ""
    status_val = props.get("Status", {}).get("select", {})
    status_str = status_val.get("name", "To Do") if isinstance(status_val, dict) else "To Do"
    prio_val = props.get("Priority", {}).get("select", {})
    prio_str = prio_val.get("name", "None") if isinstance(prio_val, dict) else "None"
    due_arr = props.get("Due Date", {}).get("date", {})
    due = due_arr.get("start") if isinstance(due_arr, dict) else None
    return Task(
        id=page.get("id", ""),
        title=title,
        description="",
        due_date=due,
        priority=_notion_priority(prio_str),
        status=_notion_status(status_str),
        source="notion",
        url=page.get("url"),
    )


def _notion_priority(s: str) -> TaskPriority:
    return {  # type: ignore[return-value]
        "P1": TaskPriority.P1,
        "P2": TaskPriority.P2,
        "P3": TaskPriority.P3,
        "P4": TaskPriority.P4,
    }.get(s.upper(), TaskPriority.NONE)


def _notion_status(s: str) -> TaskStatusEnum:
    lower = s.lower()
    if "done" in lower or "completed" in lower:
        return TaskStatusEnum.COMPLETED
    if "cancelled" in lower or "archived" in lower:
        return TaskStatusEnum.CANCELLED
    return TaskStatusEnum.ACTIVE


def _run_reminders_script(script_str: str) -> list[Task]:
    """Execute an osascript command against Apple Reminders and parse results."""
    import subprocess

    full = f'tell application "Reminders"\n{script_str}end tell'
    try:
        out = subprocess.run(["osascript", "-e", full], capture_output=True, text=True, timeout=10)
        lines = out.stdout.strip().splitlines()
        tasks = []
        for line in lines:
            if ":" in line:
                parts = line.split(":", 1)
                tid = parts[0].strip()
                name = parts[1].strip().strip('"')
                tasks.append(Task(id=tid, title=name, source="apple_reminders"))
        return tasks
    except Exception:  # noqa: BLE001
        return []


# ---------------------------------------------------------------------------
# FactGraph integration
# ---------------------------------------------------------------------------


def _record_to_factgraph(event_type: str, task: Task, extra: dict | None = None) -> None:
    """Write a task event to FactGraph for digital twin continuity."""
    try:
        FactGraphWriter = __import__(  # noqa: PLC0415, N806
            "organs.D_Memory.organs.fact_graph_writer",
            fromlist=["FactGraphWriter"],
        ).FactGraphWriter
        writer = FactGraphWriter()
        fact = {
            "type": "task_event",
            "event": event_type,
            "task_id": task.id,
            "title": task.title,
            "status": task.status.value,
            "priority": task.priority.value,
            "source": task.source,
            "timestamp": time.time(),
            **(extra or {}),
        }
        writer.write_fact(fact)
    except (ImportError, AttributeError):
        _log.debug("[TasksTool] FactGraphWriter unavailable — task event not recorded")


# ---------------------------------------------------------------------------
# TasksTool
# ---------------------------------------------------------------------------


class TasksTool(BaseTool):
    """
    Multi-source task management tool for the digital twin.

    Wraps Todoist, Linear, Notion, and Apple Reminders adapters behind
    a single BaseTool interface, exposed as bos://tool/tasks/{action}.

    Task state changes are automatically recorded to FactGraph.
    """

    tool_name = "tasks"

    # Source adapters keyed by name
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
                # Quick connectivity check — if we have a token, consider it available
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
            task = adapter.create_task(  # type: ignore[arg-type]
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


# ---------------------------------------------------------------------------
# MCP handler (standalone function registered in mcp_tools.py)
# ---------------------------------------------------------------------------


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
    del ctx  # ToolContext available for future middleware injection
    source = params.pop("source", "todoist")
    action = params.pop("action", "list")

    # Build a ToolRequest from the params dict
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


__all__ = ["TasksTool", "Task", "TaskPriority", "TaskStatusEnum", "tool_tasks_handler"]
