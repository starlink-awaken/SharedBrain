import json
import os
import shutil

import sys

import sys
import threading
import time
from dataclasses import dataclass, field
from pathlib import Path

import logging

from workspace_sandbox import (


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Execution_Organ ≡ Task_Executor
# 内涵 ≝ {Execute, Orchestrate, Manage}
# 外延 ≝ {e | e ∈ D-Execution ∧ executes(e, Tasks)}
# 功能 ⊢ {ExecuteTasks, ManageWorkspace, OrchestrateAgents}
# =============================================================================

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Authority: docs/task/20260302-architecture_evolution/IMPLEMENTATION_PLAN.md
Layer: L3
Constraint: "[!] FIVE_LAYER_WORKSPACE_PROTOCOL"
Summary: 'WorkspaceManager: 五层工作空间调度器，管理 Agent 工作空间生命周期和磁盘配额'
---
"""
# 🗂️ 工作空间管理器 (WorkspaceManager)
# 职责: 调度五层工作空间，管理 Agent 工作空间生命周期、磁盘配额和并发控制
#
# 五层架构:
#   Layer 0: Master Workspace  - 项目根目录（只读，单一真相源）
#   Layer 1: Agent Private     - /tmp/sharedbrain/workspaces/{agent_id}/{task_id}/
#   Layer 2: Task Shared       - /tmp/sharedbrain/shared/{task_id}/
#   Layer 3: Audit Staging     - /tmp/sharedbrain/staging/{staging_id}/
#   Layer 4: Master Update     - 审计通过后原子性合并

_log = logging.getLogger(__name__)
# 导入基础细胞膜协议
_log = logging.getLogger(__name__)

# 尝试标准导入路径
try:
    from base_membrane import BaseMembrane
except ImportError:
    # 回退到硬编码路径
    sys.path.insert(
        0, str(Path(__file__).parent.parent.parent.parent / "nucleus" / "Z-Microkernel" / "organs")
    )
    from base_membrane import BaseMembrane

_log = logging.getLogger(__name__)

    _AGENT_DISK_QUOTA_BYTES,
    _BASE_SHARED_DIR,
    _BASE_STAGING_DIR,
    _BASE_WORKSPACE_DIR,
    SandboxDiff,
    WorkspaceSandbox,
    _get_dir_size,
)

# 最大并发沙盒数
_MAX_CONCURRENT_SANDBOXES = int(os.environ.get("BOS_MAX_SANDBOXES", "20"))


@dataclass
class WorkspaceInfo:
    """工作空间元数据"""

    agent_id: str
    task_id: str
    private_path: Path
    staging_id: str | None = None
    created_at: float = field(default_factory=time.time)
    status: str = "active"  # active | staged | merged | cleaned

    def to_dict(self) -> dict:
        return {
            "agent_id": self.agent_id,
            "task_id": self.task_id,
            "private_path": str(self.private_path),
            "staging_id": self.staging_id,
            "created_at": self.created_at,
            "status": self.status,
        }


class WorkspaceManager(BaseMembrane):
    """
    五层工作空间调度器。

    使用方式：
        manager = WorkspaceManager(master_path=Path("/project"))

        # 创建沙盒
        sandbox = manager.create_sandbox(agent_id="agent-001", task_id="task-001")
        with sandbox:
            # 在 sandbox.private_path 中工作
            ...
        # 退出后 diff 自动提交到 Staging

        # 查看 Agent 磁盘使用
        usage = manager.get_agent_disk_usage("agent-001")

        # 清理过期工作空间
        manager.cleanup_agent_workspaces("agent-001")
    """

    def __init__(
        self,
        master_path: Path,
        base_workspace_dir: Path | None = None,
        base_shared_dir: Path | None = None,
        base_staging_dir: Path | None = None,
        quota_bytes: int = _AGENT_DISK_QUOTA_BYTES,
        max_concurrent: int = _MAX_CONCURRENT_SANDBOXES,
    ):
        super().__init__(metadata_path="organs/D-Execution/organs/workspace_manager.py")
        self.master_path = master_path.resolve()
        self._ws_dir = base_workspace_dir or _BASE_WORKSPACE_DIR
        self._shared_dir = base_shared_dir or _BASE_SHARED_DIR
        self._staging_dir = base_staging_dir or _BASE_STAGING_DIR
        self.quota_bytes = quota_bytes
        self.max_concurrent = max_concurrent

        # 确保基础目录存在
        for d in [self._ws_dir, self._shared_dir, self._staging_dir]:
            d.mkdir(parents=True, exist_ok=True)

        # 活跃沙盒注册表
        self._active_sandboxes: dict[str, WorkspaceInfo] = {}
        self._lock = threading.Lock()

    # ── 沙盒管理 ─────────────────────────────────────────────────

    def create_sandbox(
        self,
        agent_id: str,
        task_id: str,
        writable_patterns: list[str] | None = None,
    ) -> WorkspaceSandbox:
        """
        创建并注册一个新的工作空间沙盒。

        Args:
            agent_id: Agent 标识符
            task_id: 任务标识符
            writable_patterns: 可写文件 glob 模式（None 表示全部可写）

        Returns:
            WorkspaceSandbox 实例（未进入，需调用 enter() 或使用 with 语句）
        """
        with self._lock:
            active_count = len(self._active_sandboxes)
            if active_count >= self.max_concurrent:
                raise RuntimeError(
                    f"并发沙盒数已达上限 ({self.max_concurrent})，当前活跃: {active_count}"
                )

        sandbox = WorkspaceSandbox(
            agent_id=agent_id,
            task_id=task_id,
            master_path=self.master_path,
            writable_patterns=writable_patterns,
            base_workspace_dir=self._ws_dir,
            base_staging_dir=self._staging_dir,
            quota_bytes=self.quota_bytes,
        )

        info = WorkspaceInfo(
            agent_id=agent_id,
            task_id=task_id,
            private_path=sandbox.private_path,
        )

        key = f"{agent_id}:{task_id}"
        with self._lock:
            self._active_sandboxes[key] = info

        # 包装 sandbox 的 exit/cleanup 以更新注册表
        original_exit = sandbox.exit
        original_cleanup = sandbox.cleanup

        def tracked_exit() -> SandboxDiff:
            diff = original_exit()
            with self._lock:
                if key in self._active_sandboxes:
                    self._active_sandboxes[key].staging_id = diff.staging_id
                    self._active_sandboxes[key].status = "staged"
            return diff

        def tracked_cleanup() -> None:
            original_cleanup()
            with self._lock:
                self._active_sandboxes.pop(key, None)

        sandbox.exit = tracked_exit
        sandbox.cleanup = tracked_cleanup

        return sandbox

    def get_sandbox_info(self, agent_id: str, task_id: str) -> WorkspaceInfo | None:
        """获取沙盒元数据"""
        key = f"{agent_id}:{task_id}"
        with self._lock:
            return self._active_sandboxes.get(key)

    def list_active_sandboxes(self) -> list[WorkspaceInfo]:
        """列出所有活跃沙盒"""
        with self._lock:
            return list(self._active_sandboxes.values())

    # ── 共享工作空间（Layer 2）──────────────────────────────────

    def get_shared_workspace(self, task_id: str) -> Path:
        """获取任务共享工作空间路径（Layer 2），不存在则创建"""
        shared_path = self._shared_dir / task_id
        shared_path.mkdir(parents=True, exist_ok=True)
        return shared_path

    def cleanup_shared_workspace(self, task_id: str) -> None:
        """清理任务共享工作空间"""
        shared_path = self._shared_dir / task_id
        if shared_path.exists():
            shutil.rmtree(shared_path, ignore_errors=True)

    # ── Staging 管理（Layer 3）──────────────────────────────────

    def get_staging_diff(self, staging_id: str) -> SandboxDiff | None:
        """读取 Staging 区域的 diff 元数据"""
        staging_path = self._staging_dir / staging_id
        meta_file = staging_path / ".diff_meta.json"
        if not meta_file.exists():
            return None
        try:
            data = json.loads(meta_file.read_text(encoding="utf-8"))
            diff = SandboxDiff(
                staging_id=data["staging_id"],
                agent_id=data["agent_id"],
                task_id=data["task_id"],
                created_at=data.get("created_at", time.time()),
                added_files=data.get("added_files", []),
                modified_files=data.get("modified_files", []),
                deleted_files=data.get("deleted_files", []),
                patch_content=data.get("patch_content", ""),
            )
            return diff
        except (json.JSONDecodeError, KeyError, OSError):
            return None

    def list_staging_ids(self) -> list[str]:
        """列出所有 Staging 区域 ID"""
        if not self._staging_dir.exists():
            return []
        return [
            d.name
            for d in self._staging_dir.iterdir()
            if d.is_dir() and (d / ".diff_meta.json").exists()
        ]

    def cleanup_staging(self, staging_id: str) -> None:
        """清理 Staging 区域"""
        staging_path = self._staging_dir / staging_id
        if staging_path.exists():
            shutil.rmtree(staging_path, ignore_errors=True)

    # ── Master 合并（Layer 4）───────────────────────────────────

    def merge_to_master(self, staging_id: str) -> bool:
        """
        将 Staging 区域的变更原子性合并到 Master Workspace（Layer 4）。
        审计通过后调用此方法。

        Returns:
            True 表示合并成功，False 表示失败
        """
        staging_path = self._staging_dir / staging_id
        if not staging_path.exists():
            return False

        diff = self.get_staging_diff(staging_id)
        if diff is None:
            return False

        try:
            # 复制新增和修改的文件到 Master
            for rel_path in diff.added_files + diff.modified_files:
                src = staging_path / rel_path
                dst = self.master_path / rel_path
                if src.exists():
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(src, dst)

            # 处理删除文件
            deleted_manifest = staging_path / ".deleted_files.json"
            if deleted_manifest.exists():
                deleted = json.loads(deleted_manifest.read_text(encoding="utf-8"))
                for rel_path in deleted:
                    target = self.master_path / rel_path
                    if target.exists():
                        target.unlink()

            return True
        except (OSError, json.JSONDecodeError):
            return False

    # ── 资源管理 ─────────────────────────────────────────────────

    def get_agent_disk_usage(self, agent_id: str) -> dict:
        """获取 Agent 磁盘使用情况"""
        agent_dir = self._ws_dir / agent_id
        used_bytes = _get_dir_size(agent_dir) if agent_dir.exists() else 0
        return {
            "agent_id": agent_id,
            "used_bytes": used_bytes,
            "used_mb": round(used_bytes / 1024 / 1024, 2),
            "quota_bytes": self.quota_bytes,
            "quota_mb": round(self.quota_bytes / 1024 / 1024, 0),
            "usage_percent": round(used_bytes / self.quota_bytes * 100, 1)
            if self.quota_bytes > 0
            else 0,
        }

    def cleanup_agent_workspaces(self, agent_id: str, max_age_seconds: float = 7 * 86400) -> int:
        """
        清理 Agent 的过期工作空间（默认 7 天）。
        Returns: 清理的工作空间数量
        """
        agent_dir = self._ws_dir / agent_id
        if not agent_dir.exists():
            return 0

        cleaned = 0
        now = time.time()
        for task_dir in agent_dir.iterdir():
            if not task_dir.is_dir():
                continue
            try:
                age = now - task_dir.stat().st_mtime
                if age > max_age_seconds:
                    shutil.rmtree(task_dir, ignore_errors=True)
                    cleaned += 1
            except OSError:
                pass

        return cleaned

    def cleanup_all_staging(self, max_age_seconds: float = 30 * 86400) -> int:
        """
        清理过期的 Staging 区域（默认 30 天）。
        Returns: 清理的 Staging 数量
        """
        if not self._staging_dir.exists():
            return 0

        cleaned = 0
        now = time.time()
        for staging_dir in self._staging_dir.iterdir():
            if not staging_dir.is_dir():
                continue
            try:
                age = now - staging_dir.stat().st_mtime
                if age > max_age_seconds:
                    shutil.rmtree(staging_dir, ignore_errors=True)
                    cleaned += 1
            except OSError:
                pass

        return cleaned

    def get_system_stats(self) -> dict:
        """获取工作空间系统统计"""
        active_count = len(self._active_sandboxes)
        staging_count = len(self.list_staging_ids())
        total_ws_size = _get_dir_size(self._ws_dir)
        total_staging_size = _get_dir_size(self._staging_dir)

        return {
            "active_sandboxes": active_count,
            "staging_count": staging_count,
            "total_workspace_mb": round(total_ws_size / 1024 / 1024, 2),
            "total_staging_mb": round(total_staging_size / 1024 / 1024, 2),
            "max_concurrent": self.max_concurrent,
        }
