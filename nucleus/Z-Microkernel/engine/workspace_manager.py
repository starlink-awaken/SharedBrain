from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L3
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Workspace Manager ≡ Manager
# 内涵 ≝ {Workspace, Manager}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, WorkspaceManager)}
# 功能 ⊢ {Workspace_Manager, Init_Workspace, Validate_Manager}
# =============================================================================

"""
---
Type: Engine
Status: Active
Layer: L2
Summary: Workspace manager providing git-worktree-backed task workspace creation and lifecycle.
Owner: bos-core
Version: 1.1.0
---
WorkspaceManager creates isolated git worktrees for each task, enabling parallel
work without cross-contamination. Falls back gracefully when git is unavailable.
"""
import logging
import os
import shutil
import subprocess

# DI Container support — prefer DI singleton over module-level global
try:
    from nucleus.Z_Microkernel.infrastructure.di_container import DIContainer as _DIContainer

    HAS_DI_CONTAINER = True
    DIContainer = _DIContainer
except ImportError:
    HAS_DI_CONTAINER = False
    DIContainer = None  # type: ignore

_log = logging.getLogger(__name__)

_DEFAULT_WORKSPACES_DIR = ".runtime/workspaces"


class WorkspaceManager:
    """Git-worktree-backed task workspace lifecycle manager.

    Creates isolated workspaces under ``<root_dir>/.runtime/workspaces/<task_id>``
    using ``git worktree add``. If git operations fail the methods return
    ``{"status": "error", "message": ...}`` so callers can skip gracefully.

    Args:
        root_dir: Path to the git repository root. Defaults to cwd.
    """

    def __init__(self, root_dir: str | None = None) -> None:
        self.root_dir = root_dir or os.getcwd()
        self.workspaces_dir = os.path.join(self.root_dir, _DEFAULT_WORKSPACES_DIR)

    def _workspace_path(self, task_id: str) -> str:
        return os.path.join(self.workspaces_dir, task_id)

    def _run(self, args: list[str], cwd: str | None = None) -> tuple[int, str]:
        """Run a subprocess command, return (returncode, combined output)."""
        try:
            result = subprocess.run(
                args,
                cwd=cwd or self.root_dir,
                capture_output=True,
                text=True,
                timeout=30,
            )
            return result.returncode, result.stdout + result.stderr
        except (OSError, subprocess.TimeoutExpired) as exc:
            return 1, str(exc)

    def create_workspace(self, task_id: str) -> dict:
        """Create an isolated workspace for a task using git worktree.

        Returns:
            ``{"status": "success", "path": <path>}`` or
            ``{"status": "error", "message": <reason>}``
        """
        path = self._workspace_path(task_id)
        os.makedirs(self.workspaces_dir, exist_ok=True)

        # Remove stale worktree if present
        if os.path.exists(path):
            self._run(["git", "worktree", "remove", "--force", path])
            if os.path.exists(path):
                shutil.rmtree(path, ignore_errors=True)

        rc, out = self._run(["git", "worktree", "add", "--detach", path, "HEAD"])
        if rc != 0:
            return {"status": "error", "message": f"git worktree add failed: {out.strip()}"}

        return {"status": "success", "path": path}

    def rollback_workspace(self, task_id: str) -> dict:
        """Rollback workspace to HEAD by removing and recreating the worktree.

        Returns:
            ``{"status": "success", "path": <path>}`` or
            ``{"status": "error", "message": <reason>}``
        """
        path = self._workspace_path(task_id)
        # Remove old worktree
        self._run(["git", "worktree", "remove", "--force", path])
        if os.path.exists(path):
            shutil.rmtree(path, ignore_errors=True)

        # Recreate from HEAD
        rc, out = self._run(["git", "worktree", "add", "--detach", path, "HEAD"])
        if rc != 0:
            return {"status": "error", "message": f"git worktree add failed: {out.strip()}"}

        return {"status": "success", "path": path}

    def remove_workspace(self, task_id: str) -> bool:
        """Remove a task workspace entirely.

        Returns:
            True if the workspace no longer exists after the call.
        """
        path = self._workspace_path(task_id)
        self._run(["git", "worktree", "remove", "--force", path])
        if os.path.exists(path):
            shutil.rmtree(path, ignore_errors=True)
        self._run(["git", "worktree", "prune"])
        return not os.path.exists(path)

    def get_or_create_workspace(self, task_id: str) -> dict:
        """Get existing workspace or create a new one."""
        path = self._workspace_path(task_id)
        if os.path.isdir(path):
            return {"status": "success", "path": path}
        return self.create_workspace(task_id)

    def cleanup_workspace(self, task_id: str) -> dict:
        """Alias for remove_workspace returning a status dict."""
        success = self.remove_workspace(task_id)
        return {"status": "success" if success else "error"}


# Module-level singleton for backward compat (no root_dir needed here)
class _ManagerFacade:
    _instance: WorkspaceManager | None = None

    def _get(self) -> WorkspaceManager:
        # Try DI container first
        if HAS_DI_CONTAINER and DIContainer is not None:
            try:
                container = DIContainer.get_instance()
                if container.is_registered(WorkspaceManager):
                    return container.resolve(WorkspaceManager)
                # Register and return
                container.register_singleton(WorkspaceManager, WorkspaceManager)
                return container.resolve(WorkspaceManager)
            except Exception:  # noqa: BLE001
                # Fall back to global singleton on error
                pass

        # Legacy global singleton implementation
        if self._instance is None:
            self._instance = WorkspaceManager()
        return self._instance

    def get_or_create_workspace(self, task_id: str) -> dict:
        return self._get().get_or_create_workspace(task_id)

    def rollback_workspace(self, task_id: str) -> dict:
        return self._get().rollback_workspace(task_id)

    def cleanup_workspace(self, task_id: str) -> dict:
        return self._get().cleanup_workspace(task_id)


Manager = _ManagerFacade()


def get_workspace_manager() -> WorkspaceManager:
    """Get the singleton WorkspaceManager instance.

    Uses DI container if available, otherwise falls back to global singleton.

    Returns:
        The WorkspaceManager singleton instance
    """
    return Manager._get()
