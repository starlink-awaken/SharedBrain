from __future__ import annotations

"""
---
Type: Kernel
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for workspace_manager.py'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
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
# workspace_manager.py
import logging
import os
import shutil
import subprocess
from pathlib import Path
from typing import Any

_log = logging.getLogger(__name__)


class WorkspaceManager:
    """
    任务级物理沙盒管理器 (Task Workspace Manager)
    基于 Git Worktree 提供轻量级的环境隔离与快速重置能力。
    """

    def __init__(self, root_dir: str | None = None):
        self.root = Path(root_dir or os.environ.get("BOS_ROOT", os.getcwd())).absolute()
        self.workspaces_dir = self.root / ".runtime" / "workspaces"
        try:
            self.workspaces_dir.mkdir(parents=True, exist_ok=True)
        except OSError:
            pass  # May fail in test environments with read-only BOS_ROOT

    def get_or_create_workspace(self, task_id: str, base_commit: str = "HEAD") -> dict[str, Any]:
        """
        获取或创建专属 Git Worktree
        如果已存在则直接返回，否则创建。
        """
        branch_name = f"task_{task_id}"
        workspace_path = self.workspaces_dir / branch_name

        if workspace_path.exists():
            return {
                "status": "success",
                "path": str(workspace_path),
                "branch": branch_name,
                "message": "Attached to existing workspace",
            }
        return self.create_workspace(task_id, base_commit)

    def create_workspace(self, task_id: str, base_commit: str = "HEAD") -> dict[str, Any]:
        """
        为指定任务创建一个专属的 Git Worktree

        Args:
            task_id: 任务的唯一标识 (将作为分支名和目录名)
            base_commit: 基于哪个提交切出快照 (默认当前 HEAD)

        Returns:
            {"status": "success" | "error", "path": str, "branch": str, "message": str}
        """
        branch_name = f"task_{task_id}"
        workspace_path = self.workspaces_dir / branch_name

        # 如果已经存在，先尝试清理
        if workspace_path.exists():
            self.remove_workspace(task_id)

        try:
            # 执行 git worktree add
            cmd = ["git", "worktree", "add", "-b", branch_name, str(workspace_path), base_commit]
            result = subprocess.run(
                cmd, cwd=str(self.root), capture_output=True, text=True, check=True
            )

            _log.info(
                f"📦 [Workspace] Created isolated worktree for task '{task_id}' at {workspace_path}"
            )
            return {
                "status": "success",
                "path": str(workspace_path),
                "branch": branch_name,
                "message": result.stdout.strip(),
            }
        except (subprocess.CalledProcessError, PermissionError, OSError) as e:
            return {
                "status": "error",
                "path": "",
                "branch": "",
                "message": f"Failed to create worktree: {e}",
            }

    def remove_workspace(self, task_id: str, force: bool = True) -> bool:
        """
        销毁任务的专属工作区并删除分支
        """
        branch_name = f"task_{task_id}"
        workspace_path = self.workspaces_dir / branch_name

        success = True

        # 1. 尝试使用 git worktree remove
        if workspace_path.exists():
            cmd = ["git", "worktree", "remove", "-f", str(workspace_path)]
            try:
                subprocess.run(cmd, cwd=str(self.root), capture_output=True, check=True)
                _log.info("🧹 [Workspace] Removed worktree for '{task_id}'")
            except subprocess.CalledProcessError:
                _log.info("⚠️ [Workspace] git worktree remove failed: {e.stderr.strip()}")
                # 退一步：手动物理删除目录
                if force:
                    shutil.rmtree(workspace_path, ignore_errors=True)
                success = False

        # 2. 删除对应的分支
        cmd_branch = ["git", "branch", "-D", branch_name]
        try:
            subprocess.run(cmd_branch, cwd=str(self.root), capture_output=True)
        except (subprocess.SubprocessError, OSError) as e:
            _log.warning("git branch deletion failed: %s", e)  # 可能分支不存在，忽略

        return success

    def rollback_workspace(self, task_id: str, to_commit: str = "HEAD") -> dict[str, Any]:
        """
        将工作区重置到初始状态（认知回档）
        机制：物理上删除并重新创建。
        """
        _log.info("⏪ [Workspace] Rolling back task '{task_id}' to {to_commit}...")
        self.remove_workspace(task_id, force=True)
        return self.create_workspace(task_id, base_commit=to_commit)


# 全局单例
Manager = WorkspaceManager()
