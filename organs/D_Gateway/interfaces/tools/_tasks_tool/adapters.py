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
# Adapters ≡ Module
# 内涵 ≝ {Adapters}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Adapters)}
# 功能 ⊢ {Init_Adapters, Execute_Adapters, Validate_Adapters}
# =============================================================================

# ---
# domain: D-Gateway
# layer: interfaces/tools
# status: active
# ---

import time
from typing import Any

from .helpers import (
    _linear_priority,
    _linear_status,
    _notion_page_to_task,
    _priority_linear,
    _priority_todoist,
    _run_reminders_script,
    _todoist_priority,
)
from .models import Task, TaskPriority, TaskStatusEnum


class TaskSourceAdapter:
    """Base adapter for a single task source."""

    name: str = "abstract"

    def list_tasks(self, task_filter: str | None = None, project_id: str | None = None) -> list[Task]:
        return []

    def get_task(self, task_id: str) -> Task | None:
        return None

    def create_task(
        self,
        title: str,
        description: str = "",
        due_date: str | None = None,
        priority: TaskPriority = TaskPriority.NONE,
        project: str | None = None,
    ) -> Task:
        return Task(
            id="",
            title=title,
            description=description,
            due_date=due_date,
            priority=priority,
            status=TaskStatusEnum.ACTIVE,
            project=project,
            source=self.name,
        )

    def update_task(self, task_id: str, updates: dict) -> Task:
        return Task(
            id=task_id,
            title=updates.get("title", ""),
            description=updates.get("description", ""),
            due_date=updates.get("due_date"),
            priority=updates.get("priority", TaskPriority.NONE),
            status=TaskStatusEnum.ACTIVE,
            source=self.name,
        )

    def complete_task(self, task_id: str) -> Task:
        return Task(
            id=task_id,
            title="",
            status=TaskStatusEnum.COMPLETED,
            source=self.name,
        )

    def delete_task(self, task_id: str) -> bool:
        return True


class TodoistAdapter(TaskSourceAdapter):
    """Adapter for Todoist REST API."""

    name = "todoist"

    def __init__(self, api_token: str | None = None) -> None:
        import os

        self._token = api_token or os.environ.get("TODOIST_API_TOKEN", "")
        self._base_url = "https://api.todoist.com/rest/v2"

    def _headers(self) -> dict[str, str]:
        return {"Authorization": f"Bearer {self._token}", "Content-Type": "application/json"}

    def _get(self, path: str) -> object:
        import json
        import urllib.request

        req = urllib.request.Request(
            f"{self._base_url}{path}",
            headers=self._headers(),
            method="GET",
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            return json.loads(resp.read().decode())

    def _post(self, path: str, data: dict) -> object:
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

    def _post_json(self, path: str, data: dict[str, object]) -> object:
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

    def _post(self, path: str, data: dict) -> object:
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
