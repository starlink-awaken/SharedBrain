"""
---
Type: Engine
Status: Active
Layer: L2
Summary: Workspace manager providing task workspace creation and lifecycle management
Owner: bos-core
Version: 1.0.0
---
Stub workspace_manager — minimal WorkspaceManager and Manager facade."""
import logging
import os
import tempfile

_log = logging.getLogger(__name__)


class WorkspaceManager:
    """Minimal workspace manager stub."""

    def get_or_create_workspace(self, task_id: str) -> dict:
        path = os.path.join(tempfile.gettempdir(), "bos_workspaces", str(task_id))
        os.makedirs(path, exist_ok=True)
        return {"status": "success", "path": path}

    def rollback_workspace(self, task_id: str) -> dict:
        _log.debug("[WorkspaceManager stub] rollback_workspace task_id=%s", task_id)
        return {"status": "success", "path": f"/tmp/bos_workspaces/{task_id}"}

    def cleanup_workspace(self, task_id: str) -> dict:
        return {"status": "success"}


# Module-level singleton so `Manager.get_or_create_workspace(...)` works
class _ManagerFacade:
    _instance = WorkspaceManager()

    def get_or_create_workspace(self, task_id: str) -> dict:
        return self._instance.get_or_create_workspace(task_id)

    def rollback_workspace(self, task_id: str) -> dict:
        return self._instance.rollback_workspace(task_id)

    def cleanup_workspace(self, task_id: str) -> dict:
        return self._instance.cleanup_workspace(task_id)


Manager = _ManagerFacade()
