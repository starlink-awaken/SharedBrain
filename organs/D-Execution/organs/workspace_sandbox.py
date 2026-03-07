"""
---
Type: Organ
Status: Active
Layer: D-Execution
Summary: Copy-on-Write workspace sandboxing with input content security scanning and disk quota enforcement
Authority: organs/D-Execution/AGENTS.md
---
"""
import hashlib
import json
import logging
import os
import shutil
import sys
import time
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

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
Constraint: "[!] COPY_ON_WRITE_SANDBOX_PROTOCOL"
Summary: 'WorkspaceSandbox: Copy-on-Write 工作空间沙盒，支持 Agent 独立工作空间隔离'
---
"""
# 🏗️ 工作空间沙盒 (WorkspaceSandbox)
# 职责: 为每个 Agent/Task 创建隔离的 Copy-on-Write 工作空间
#
# 五层工作空间架构:
#   Layer 0: Master Workspace  - 项目根目录（只读）
#   Layer 1: Agent Private     - /tmp/sharedbrain/workspaces/{agent_id}/{task_id}/
#   Layer 2: Task Shared       - /tmp/sharedbrain/shared/{task_id}/
#   Layer 3: Audit Staging     - /tmp/sharedbrain/staging/{staging_id}/
#   Layer 4: Master Update     - 审计通过后原子性合并回 Layer 0

_log = logging.getLogger(__name__)
# 导入基础细胞膜协议

# =============================================================================
# Security: Dangerous patterns to detect in input files (sandbox escape guard)
# =============================================================================
_DANGEROUS_PATTERNS: list[bytes] = [
    b"import subprocess",
    b"import os; os.",
    b"exec(",
    b"eval(",
    b"__import__",
    b"open('/etc",
    b"open('/proc",
    b"socket.connect",
    b"/bin/sh",
    b"/bin/bash",
]

# Maximum file size scanned for dangerous content (1 MB)
_SCAN_SIZE_LIMIT = 1_048_576


def scan_input_file_content(file_path: str) -> tuple[bool, str]:
    """Scan an input file for dangerous patterns that could enable sandbox escape.

    Only scans text-like files up to ``_SCAN_SIZE_LIMIT`` bytes.  Binary files
    above the size limit are rejected outright to prevent evasion via large
    payloads.

    Args:
        file_path: Absolute path to the file to scan.

    Returns:
        ``(True, "ok")`` when the file is safe.
        ``(False, reason)`` when a dangerous pattern is found or the file
        cannot be read.
    """
    try:
        file_size = os.path.getsize(file_path)
        if file_size > _SCAN_SIZE_LIMIT:
            return False, f"input file too large: {file_size} bytes"

        with open(file_path, "rb") as f:
            content = f.read()

        for pattern in _DANGEROUS_PATTERNS:
            if pattern in content:
                _log.warning(
                    "Dangerous pattern found in input: %r in %s", pattern, file_path
                )
                return False, f"dangerous pattern detected: {pattern!r}"

        return True, "ok"
    except OSError as e:
        return False, f"cannot read input file: {e}"


# 尝试标准导入路径
try:
    from base_membrane import BaseMembrane
except ImportError:
    # 回退到硬编码路径
    sys.path.insert(
        0, str(Path(__file__).parent.parent.parent.parent / "nucleus" / "Z-Microkernel" / "organs")
    )
    from base_membrane import BaseMembrane

# 基础目录（支持环境变量覆盖）
_BASE_WORKSPACE_DIR = Path(os.environ.get("BOS_WORKSPACE_DIR", "/tmp/sharedbrain/workspaces"))
_BASE_SHARED_DIR = Path(os.environ.get("BOS_SHARED_DIR", "/tmp/sharedbrain/shared"))
_BASE_STAGING_DIR = Path(os.environ.get("BOS_STAGING_DIR", "/tmp/sharedbrain/staging"))

# 磁盘配额：每个 Agent 最多 1GB
_AGENT_DISK_QUOTA_BYTES = int(os.environ.get("BOS_AGENT_QUOTA_BYTES", str(1 * 1024 * 1024 * 1024)))

# 符号链接安全检查：允许的根目录前缀
_ALLOWED_SYMLINK_ROOTS: list[str] = [
    str(Path.home()),
    "/tmp",
    "/var/folders",
    "/private/tmp",
    os.environ.get("BOS_ROOT", os.getcwd()),
    "/opt/homebrew",
]


@dataclass
class SandboxDiff:
    """沙盒与 Master 之间的差异记录"""

    staging_id: str
    agent_id: str
    task_id: str
    created_at: float = field(default_factory=time.time)
    added_files: list[str] = field(default_factory=list)
    modified_files: list[str] = field(default_factory=list)
    deleted_files: list[str] = field(default_factory=list)
    patch_content: str = ""  # unified diff 格式

    @property
    def has_changes(self) -> bool:
        return bool(self.added_files or self.modified_files or self.deleted_files)

    def to_dict(self) -> dict:
        return {
            "staging_id": self.staging_id,
            "agent_id": self.agent_id,
            "task_id": self.task_id,
            "created_at": self.created_at,
            "added_files": self.added_files,
            "modified_files": self.modified_files,
            "deleted_files": self.deleted_files,
            "patch_content": self.patch_content,
        }


class SandboxSecurityError(Exception):
    """沙盒安全违规异常"""

    pass


class DiskQuotaExceededError(Exception):
    """磁盘配额超限异常"""

    pass


def _is_safe_symlink(link_path: Path, target_path: Path) -> bool:
    """
    检查符号链接目标是否安全（防止沙盒逃逸）。
    目标必须在允许的根目录列表内。
    """
    try:
        resolved = target_path.resolve()
        target_str = str(resolved)
        return any(target_str.startswith(root) for root in _ALLOWED_SYMLINK_ROOTS)
    except (OSError, RuntimeError):
        return False


def _get_dir_size(path: Path) -> int:
    """递归计算目录大小（字节）"""
    total = 0
    try:
        for entry in path.rglob("*"):
            if entry.is_file(follow_symlinks=False):
                try:
                    total += entry.stat(follow_symlinks=False).st_size
                except OSError:
                    pass
    except OSError:
        pass
    return total


def _file_hash(path: Path) -> str:
    """计算文件 SHA256 哈希（用于变更检测）"""
    h = hashlib.sha256()
    try:
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(65536), b""):
                h.update(chunk)
    except OSError:
        return ""
    return h.hexdigest()


class WorkspaceSandbox(BaseMembrane):
    """
    Copy-on-Write 工作空间沙盒。

    使用方式（推荐上下文管理器）：
        sandbox = WorkspaceSandbox(agent_id="agent-001", task_id="task-001",
                                   master_path=Path("/project"))
        with sandbox:
            # 在 sandbox.private_path 中工作
            (sandbox.private_path / "new_file.py").write_text("_log.info('hello')")
        # 退出时自动生成 diff 并提交到 Staging

    或手动管理：
        sandbox.enter()
        try:
            ...
            diff = sandbox.exit()
        except (TypeError, ValueError, AttributeError) as e:
            _log.error("%s: %s", type(e).__name__, e)
            sandbox.cleanup()
    """

    def __init__(
        self,
        agent_id: str,
        task_id: str,
        master_path: Path,
        writable_patterns: list[str] | None = None,
        base_workspace_dir: Path | None = None,
        base_staging_dir: Path | None = None,
        quota_bytes: int = _AGENT_DISK_QUOTA_BYTES,
        security_manager: Any | None = None,
    ):
        """
        Args:
            agent_id: Agent 标识符
            task_id: 任务标识符
            master_path: Master Workspace 路径（Layer 0，只读）
            writable_patterns: 可写文件的 glob 模式列表（None 表示全部可写）
            base_workspace_dir: 私有工作空间基础目录
            base_staging_dir: Staging 基础目录
            quota_bytes: 磁盘配额（字节）
        """
        super().__init__(metadata_path="organs/D-Execution/organs/workspace_sandbox.py")

        self.agent_id = agent_id
        self.task_id = task_id
        self.master_path = master_path.resolve()
        self.writable_patterns = writable_patterns
        self.quota_bytes = quota_bytes
        self._security = security_manager

        # 私有工作空间路径（Layer 1）
        ws_base = base_workspace_dir or _BASE_WORKSPACE_DIR
        self.private_path = ws_base / agent_id / task_id

        # Staging 路径（Layer 3）
        staging_base = base_staging_dir or _BASE_STAGING_DIR
        self.staging_id = str(uuid.uuid4())[:8]
        self.staging_path = staging_base / self.staging_id

        # 沙盒状态
        self._entered = False
        self._snapshot: dict[str, str] = {}  # {rel_path: hash} 进入时的快照

    # ── 核心接口 ─────────────────────────────────────────────────

    def enter(self) -> "WorkspaceSandbox":
        """
        创建私有工作空间（Copy-on-Write）。
        - 可写文件：复制到私有空间
        - 只读文件：创建符号链接（节省磁盘）
        """
        if self._entered:
            raise RuntimeError(f"沙盒已进入: {self.private_path}")

        if self._security is not None:
            self._security.check_permission(self.agent_id, "workspace", "execute")

        # 检查磁盘配额
        self._check_quota()

        # 创建私有工作空间目录
        self.private_path.mkdir(parents=True, exist_ok=True)
        self.staging_path.mkdir(parents=True, exist_ok=True)

        # CoW：复制/链接 Master 文件
        if self.master_path.exists():
            self._setup_cow(self.master_path, self.private_path)

        # 安全扫描：检查私有空间中所有已复制（可写）文件的内容
        self._scan_private_inputs()

        # 记录进入时的文件快照
        self._snapshot = self._take_snapshot(self.private_path)
        self._entered = True
        return self

    def exit(self) -> SandboxDiff:
        """
        退出沙盒，检测变更并生成 diff，提交到 Staging。
        Returns: SandboxDiff 对象
        """
        if not self._entered:
            raise RuntimeError("沙盒尚未进入，请先调用 enter()")

        if self._security is not None:
            self._security.check_permission(self.agent_id, "workspace", "execute")

        diff = self._generate_diff()
        self._commit_to_staging(diff)
        self._entered = False
        return diff

    def cleanup(self) -> None:
        """清理私有工作空间（不提交变更）"""
        self._entered = False
        if self.private_path.exists():
            shutil.rmtree(self.private_path, ignore_errors=True)

    def __enter__(self):
        return self.enter()

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is None:
            self.exit()
        self.cleanup()

    # ── 内部方法 ─────────────────────────────────────────────────

    def _scan_input_content(self, file_path: str) -> tuple[bool, str]:
        """Scan input file content for dangerous patterns.

        Delegates to the module-level ``scan_input_file_content`` function.
        Provided as an instance method so subclasses can override the scan
        policy without monkey-patching the module.

        Args:
            file_path: Absolute path to the file to scan.

        Returns:
            ``(True, "ok")`` when safe; ``(False, reason)`` when rejected.
        """
        return scan_input_file_content(file_path)

    def _scan_private_inputs(self) -> None:
        """Scan all *copied* (writable) files in the private workspace for dangerous content.

        Only real files (not symlinks to the master) are scanned — symlinked
        read-only master files are not writable by the agent and therefore
        cannot be used as injection vectors.

        Raises:
            SandboxSecurityError: If any scanned file contains a dangerous
                pattern or cannot be read.
        """
        if not self.private_path.exists():
            return
        for file_path in self.private_path.rglob("*"):
            # Only scan regular files that are NOT symlinks (i.e., copies we wrote)
            if file_path.is_file(follow_symlinks=False) and not file_path.is_symlink():
                is_safe, reason = self._scan_input_content(str(file_path))
                if not is_safe:
                    raise SandboxSecurityError(
                        f"Input content scan rejected {file_path.relative_to(self.private_path)}: {reason}"
                    )

    def _check_quota(self) -> None:
        """检查 Agent 的磁盘配额"""
        agent_dir = self.private_path.parent
        if agent_dir.exists():
            used = _get_dir_size(agent_dir)
            if used >= self.quota_bytes:
                raise DiskQuotaExceededError(
                    f"Agent {self.agent_id} 磁盘配额超限: "
                    f"{used / 1024 / 1024:.1f}MB / {self.quota_bytes / 1024 / 1024:.0f}MB"
                )

    def _setup_cow(self, src_dir: Path, dst_dir: Path) -> None:
        """
        递归设置 Copy-on-Write：
        - 可写文件 → 复制
        - 只读文件 → 符号链接
        """
        for item in src_dir.iterdir():
            dst_item = dst_dir / item.name

            if item.is_symlink():
                # 安全检查：验证符号链接目标
                target = item.resolve()
                if not _is_safe_symlink(item, target):
                    raise SandboxSecurityError(f"不安全的符号链接: {item} → {target}")
                # 重建符号链接
                if dst_item.exists() or dst_item.is_symlink():
                    dst_item.unlink()
                os.symlink(target, dst_item)

            elif item.is_dir():
                dst_item.mkdir(exist_ok=True)
                self._setup_cow(item, dst_item)

            elif item.is_file():
                if self._is_writable(item):
                    # 可写文件：复制
                    shutil.copy2(item, dst_item)
                else:
                    # 只读文件：符号链接
                    if dst_item.exists() or dst_item.is_symlink():
                        dst_item.unlink()
                        dst_item.unlink()
                    os.symlink(item.resolve(), dst_item)

    def _is_writable(self, file_path: Path) -> bool:
        """判断文件是否应该被复制（可写）"""
        if self.writable_patterns is None:
            return True
        rel = str(file_path.relative_to(self.master_path))
        return any(Path(rel).match(pattern) for pattern in self.writable_patterns)

    def _take_snapshot(self, workspace: Path) -> dict[str, str]:
        """
        对工作空间拍摄快照：{相对路径: 文件哈希}
        只记录真实文件（不跟随符号链接到外部）
        """
        snapshot: dict[str, str] = {}
        if not workspace.exists():
            return snapshot
        for file_path in workspace.rglob("*"):
            if file_path.is_file(follow_symlinks=False):
                rel = str(file_path.relative_to(workspace))
                snapshot[rel] = _file_hash(file_path)
        return snapshot

    def _get_modified_files(self) -> tuple[list[str], list[str], list[str]]:
        """
        检测工作空间变更。
        Returns: (added, modified, deleted) 三个列表
        """
        current = self._take_snapshot(self.private_path)
        old = self._snapshot

        added = [f for f in current if f not in old]
        deleted = [f for f in old if f not in current]
        modified = [f for f in current if f in old and current[f] != old[f]]
        return added, modified, deleted

    def _generate_diff(self) -> SandboxDiff:
        """生成 SandboxDiff 对象"""
        added, modified, deleted = self._get_modified_files()

        diff = SandboxDiff(
            staging_id=self.staging_id,
            agent_id=self.agent_id,
            task_id=self.task_id,
            added_files=added,
            modified_files=modified,
            deleted_files=deleted,
        )

        # 生成 unified diff patch（仅对文本文件）
        patch_lines: list[str] = []
        for rel_path in modified + added:
            src_file = self.master_path / rel_path
            dst_file = self.private_path / rel_path
            patch = self._unified_diff(src_file, dst_file, rel_path)
            if patch:
                patch_lines.append(patch)

        diff.patch_content = "\n".join(patch_lines)
        return diff

    def _unified_diff(self, src: Path, dst: Path, label: str) -> str:
        """生成两个文件之间的 unified diff"""
        try:
            src_text = src.read_text(encoding="utf-8", errors="replace") if src.exists() else ""
            dst_text = dst.read_text(encoding="utf-8", errors="replace") if dst.exists() else ""

            if src_text == dst_text:
                return ""

            import difflib

            diff = difflib.unified_diff(
                src_text.splitlines(keepends=True),
                dst_text.splitlines(keepends=True),
                fromfile=f"a/{label}",
                tofile=f"b/{label}",
            )
            return "".join(diff)
        except (OSError, UnicodeDecodeError):
            return f"# Binary or unreadable file: {label}\n"

    def _commit_to_staging(self, diff: SandboxDiff) -> None:
        """将变更文件提交到 Staging 区域"""
        # 复制变更文件到 Staging
        for rel_path in diff.added_files + diff.modified_files:
            src = self.private_path / rel_path
            dst = self.staging_path / rel_path
            dst.parent.mkdir(parents=True, exist_ok=True)
            if src.exists():
                shutil.copy2(src, dst)

        # 记录删除列表
        if diff.deleted_files:
            deleted_manifest = self.staging_path / ".deleted_files.json"
            deleted_manifest.write_text(
                json.dumps(diff.deleted_files, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )

        # 保存 diff 元数据
        meta_file = self.staging_path / ".diff_meta.json"
        meta_file.write_text(
            json.dumps(diff.to_dict(), ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

        # 保存 patch 文件
        if diff.patch_content:
            patch_file = self.staging_path / "diff.patch"
            patch_file.write_text(diff.patch_content, encoding="utf-8")
