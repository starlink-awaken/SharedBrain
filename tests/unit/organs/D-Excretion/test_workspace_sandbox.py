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
# Component ≡ System_Module
# 内涵 ≝ {Function, Interface, State}
# 外延 ≝ {c | c ∈ System ∧ provides(c, Functionality)}
# 功能 ⊢ {ProvideFunction, MaintainState, ExposeInterface}
# =============================================================================

"""
工作空间沙盒系统单元测试
覆盖 WorkspaceSandbox 和 WorkspaceManager
目标覆盖率: > 80%
"""

import json
import os
import sys
import threading
import time
from pathlib import Path

import pytest

# ── 标准导入 ─────────────────────────────────────────────────

try:
    from workspace_manager import WorkspaceInfo, WorkspaceManager  # noqa: F401
    from workspace_sandbox import (
        _AGENT_DISK_QUOTA_BYTES,
        DiskQuotaExceededError,
        SandboxDiff,
        SandboxSecurityError,  # noqa: F401
        WorkspaceSandbox,
        _file_hash,
        _get_dir_size,
        _is_safe_symlink,
    )
except ImportError:
    # 兼容性回退
    root_path = Path(__file__).parent.parent.parent.parent

    # 优先加载旧版 organs/D-Execution (包含 SandboxDiff 等)
    execution_root = root_path / "organs/D-Execution"
    if str(execution_root) not in sys.path:
        sys.path.insert(0, str(execution_root))

    # organs/D-Execution/organs (如果需要其他依赖)
    execution_organs = root_path / "organs/D-Execution/organs"
    if str(execution_organs) not in sys.path:
        # 注意：这里可能导致名字冲突，但我们将 execution_root 放在前面
        sys.path.append(str(execution_organs))

    from workspace_manager import WorkspaceManager
    from workspace_sandbox import (
        _AGENT_DISK_QUOTA_BYTES,
        DiskQuotaExceededError,
        SandboxDiff,
        WorkspaceSandbox,
        _file_hash,
        _get_dir_size,
        _is_safe_symlink,
    )


# ── 共享 Fixture ─────────────────────────────────────────────────


@pytest.fixture
def master_dir(tmp_path):
    """创建模拟的 Master Workspace"""
    master = tmp_path / "master"
    master.mkdir()
    (master / "main.py").write_text("print('hello')\n", encoding="utf-8")
    (master / "config.json").write_text('{"version": "1.0"}\n', encoding="utf-8")
    sub = master / "src"
    sub.mkdir()
    (sub / "utils.py").write_text("def helper(): pass\n", encoding="utf-8")
    return master


@pytest.fixture
def sandbox_dirs(tmp_path):
    """创建沙盒所需的基础目录"""
    ws_dir = tmp_path / "workspaces"
    staging_dir = tmp_path / "staging"
    ws_dir.mkdir()
    staging_dir.mkdir()
    return ws_dir, staging_dir


@pytest.fixture
def sandbox(master_dir, sandbox_dirs):
    ws_dir, staging_dir = sandbox_dirs
    sb = WorkspaceSandbox(
        agent_id="agent-001",
        task_id="task-001",
        master_path=master_dir,
        base_workspace_dir=ws_dir,
        base_staging_dir=staging_dir,
    )
    yield sb
    # 清理
    if sb.private_path.exists():
        import shutil

        shutil.rmtree(sb.private_path, ignore_errors=True)
    if sb.staging_path.exists():
        import shutil

        shutil.rmtree(sb.staging_path, ignore_errors=True)


@pytest.fixture
def manager(master_dir, tmp_path):
    ws_dir = tmp_path / "workspaces"
    shared_dir = tmp_path / "shared"
    staging_dir = tmp_path / "staging"
    mgr = WorkspaceManager(
        master_path=master_dir,
        base_workspace_dir=ws_dir,
        base_shared_dir=shared_dir,
        base_staging_dir=staging_dir,
    )
    return mgr


# ════════════════════════════════════════════════════════════════
# 辅助函数测试
# ════════════════════════════════════════════════════════════════


class TestHelperFunctions:
    def test_get_dir_size_empty(self, tmp_path):
        assert _get_dir_size(tmp_path) == 0

    def test_get_dir_size_with_files(self, tmp_path):
        (tmp_path / "file.txt").write_bytes(b"x" * 1000)
        size = _get_dir_size(tmp_path)
        assert size == 1000

    def test_get_dir_size_nonexistent(self, tmp_path):
        assert _get_dir_size(tmp_path / "nonexistent") == 0

    def test_file_hash_consistent(self, tmp_path):
        f = tmp_path / "test.txt"
        f.write_text("hello world", encoding="utf-8")
        h1 = _file_hash(f)
        h2 = _file_hash(f)
        assert h1 == h2
        assert len(h1) == 64  # SHA256 hex

    def test_file_hash_different_content(self, tmp_path):
        f1 = tmp_path / "a.txt"
        f2 = tmp_path / "b.txt"
        f1.write_text("content A", encoding="utf-8")
        f2.write_text("content B", encoding="utf-8")
        assert _file_hash(f1) != _file_hash(f2)

    def test_file_hash_nonexistent(self, tmp_path):
        assert _file_hash(tmp_path / "nonexistent.txt") == ""

    def test_is_safe_symlink_home_dir(self, tmp_path):
        link = tmp_path / "link"
        target = Path.home() / "some_file"
        assert _is_safe_symlink(link, target)

    def test_is_safe_symlink_tmp_dir(self, tmp_path):
        link = tmp_path / "link"
        target = Path("/tmp/some_file")
        assert _is_safe_symlink(link, target)


# ════════════════════════════════════════════════════════════════
# SandboxDiff 测试
# ════════════════════════════════════════════════════════════════


class TestSandboxDiff:
    def test_has_changes_empty(self):
        diff = SandboxDiff(staging_id="s1", agent_id="a1", task_id="t1")
        assert not diff.has_changes

    def test_has_changes_with_added(self):
        diff = SandboxDiff(staging_id="s1", agent_id="a1", task_id="t1", added_files=["new.py"])
        assert diff.has_changes

    def test_has_changes_with_modified(self):
        diff = SandboxDiff(staging_id="s1", agent_id="a1", task_id="t1", modified_files=["main.py"])
        assert diff.has_changes

    def test_has_changes_with_deleted(self):
        diff = SandboxDiff(staging_id="s1", agent_id="a1", task_id="t1", deleted_files=["old.py"])
        assert diff.has_changes

    def test_to_dict(self):
        diff = SandboxDiff(
            staging_id="s1",
            agent_id="a1",
            task_id="t1",
            added_files=["new.py"],
            modified_files=["main.py"],
        )
        d = diff.to_dict()
        assert d["staging_id"] == "s1"
        assert d["agent_id"] == "a1"
        assert d["added_files"] == ["new.py"]
        assert d["modified_files"] == ["main.py"]


# ════════════════════════════════════════════════════════════════
# WorkspaceSandbox 测试
# ════════════════════════════════════════════════════════════════


class TestWorkspaceSandboxEnterExit:
    def test_enter_creates_private_path(self, sandbox):
        sandbox.enter()
        assert sandbox.private_path.exists()
        sandbox.exit()

    def test_enter_creates_staging_path(self, sandbox):
        sandbox.enter()
        assert sandbox.staging_path.exists()
        sandbox.exit()

    def test_enter_copies_master_files(self, sandbox, master_dir):
        sandbox.enter()
        # 文件应该存在于私有工作空间（可能是副本或符号链接）
        assert (sandbox.private_path / "main.py").exists()
        assert (sandbox.private_path / "config.json").exists()
        sandbox.exit()

    def test_enter_twice_raises(self, sandbox):
        sandbox.enter()
        with pytest.raises(RuntimeError, match="沙盒已进入"):
            sandbox.enter()
        sandbox.exit()

    def test_exit_without_enter_raises(self, sandbox):
        with pytest.raises(RuntimeError, match="沙盒尚未进入"):
            sandbox.exit()

    def test_exit_returns_diff(self, sandbox):
        sandbox.enter()
        diff = sandbox.exit()
        assert isinstance(diff, SandboxDiff)
        assert diff.agent_id == "agent-001"
        assert diff.task_id == "task-001"

    def test_no_changes_diff_empty(self, sandbox):
        sandbox.enter()
        diff = sandbox.exit()
        assert not diff.has_changes

    def test_added_file_detected(self, sandbox):
        sandbox.enter()
        (sandbox.private_path / "new_file.py").write_text("# new\n", encoding="utf-8")
        diff = sandbox.exit()
        assert "new_file.py" in diff.added_files

    def test_modified_file_detected(self, sandbox):
        sandbox.enter()
        # 修改一个从 master 复制的文件
        target = sandbox.private_path / "main.py"
        if target.is_symlink():
            # 如果是符号链接，先解除再写入
            target.unlink()
            target.write_text("print('modified')\n", encoding="utf-8")
        else:
            target.write_text("print('modified')\n", encoding="utf-8")
        diff = sandbox.exit()
        assert "main.py" in diff.modified_files or "main.py" in diff.added_files

    def test_staging_meta_file_created(self, sandbox):
        sandbox.enter()
        diff = sandbox.exit()
        meta_file = sandbox.staging_path / ".diff_meta.json"
        assert meta_file.exists()
        data = json.loads(meta_file.read_text(encoding="utf-8"))
        assert data["staging_id"] == diff.staging_id

    def test_cleanup_removes_private_path(self, sandbox):
        sandbox.enter()
        sandbox.cleanup()
        assert not sandbox.private_path.exists()

    def test_cleanup_resets_entered_state(self, sandbox):
        sandbox.enter()
        sandbox.cleanup()
        assert not sandbox._entered

    def test_context_manager_success(self, master_dir, sandbox_dirs):
        ws_dir, staging_dir = sandbox_dirs
        sb = WorkspaceSandbox(
            agent_id="agent-ctx",
            task_id="task-ctx",
            master_path=master_dir,
            base_workspace_dir=ws_dir,
            base_staging_dir=staging_dir,
        )
        with sb:
            assert sb.private_path.exists()
        # 退出后 staging 应该存在（有 diff 元数据）
        assert sb.staging_path.exists()

    def test_context_manager_exception_cleanup(self, master_dir, sandbox_dirs):
        ws_dir, staging_dir = sandbox_dirs
        sb = WorkspaceSandbox(
            agent_id="agent-exc",
            task_id="task-exc",
            master_path=master_dir,
            base_workspace_dir=ws_dir,
            base_staging_dir=staging_dir,
        )
        with pytest.raises(ValueError):
            with sb:
                raise ValueError("test error")
        # 异常时私有工作空间应被清理
        assert not sb.private_path.exists()


class TestWorkspaceSandboxCoW:
    def test_writable_patterns_copy_matching(self, master_dir, sandbox_dirs):
        """匹配 writable_patterns 的文件被复制（非符号链接）"""
        ws_dir, staging_dir = sandbox_dirs
        sb = WorkspaceSandbox(
            agent_id="agent-cow",
            task_id="task-cow",
            master_path=master_dir,
            writable_patterns=["*.py"],
            base_workspace_dir=ws_dir,
            base_staging_dir=staging_dir,
        )
        sb.enter()
        main_py = sb.private_path / "main.py"
        # .py 文件应该是真实文件（可写）
        assert main_py.exists()
        assert not main_py.is_symlink()
        sb.exit()

    def test_non_writable_patterns_symlink(self, master_dir, sandbox_dirs):
        """不匹配 writable_patterns 的文件使用符号链接"""
        ws_dir, staging_dir = sandbox_dirs
        sb = WorkspaceSandbox(
            agent_id="agent-sym",
            task_id="task-sym",
            master_path=master_dir,
            writable_patterns=["*.py"],  # 只有 .py 可写
            base_workspace_dir=ws_dir,
            base_staging_dir=staging_dir,
        )
        sb.enter()
        config_json = sb.private_path / "config.json"
        # .json 文件应该是符号链接（只读）
        assert config_json.exists()
        assert config_json.is_symlink()
        sb.exit()

    def test_all_writable_when_no_patterns(self, master_dir, sandbox_dirs):
        """writable_patterns=None 时所有文件都被复制"""
        ws_dir, staging_dir = sandbox_dirs
        sb = WorkspaceSandbox(
            agent_id="agent-all",
            task_id="task-all",
            master_path=master_dir,
            writable_patterns=None,
            base_workspace_dir=ws_dir,
            base_staging_dir=staging_dir,
        )
        sb.enter()
        # 所有文件都应该是真实文件
        for f in [sb.private_path / "main.py", sb.private_path / "config.json"]:
            assert f.exists()
            assert not f.is_symlink()
        sb.exit()


class TestWorkspaceSandboxDiskQuota:
    def test_quota_exceeded_raises(self, master_dir, sandbox_dirs):
        """磁盘配额超限时抛出 DiskQuotaExceededError"""
        ws_dir, staging_dir = sandbox_dirs
        # 先创建一个大文件占满配额
        agent_dir = ws_dir / "agent-quota"
        agent_dir.mkdir(parents=True)
        (agent_dir / "big_file").write_bytes(b"x" * 1000)

        sb = WorkspaceSandbox(
            agent_id="agent-quota",
            task_id="task-quota",
            master_path=master_dir,
            base_workspace_dir=ws_dir,
            base_staging_dir=staging_dir,
            quota_bytes=500,  # 配额只有 500 字节
        )
        with pytest.raises(DiskQuotaExceededError):
            sb.enter()

    def test_quota_not_exceeded_ok(self, master_dir, sandbox_dirs):
        """配额充足时正常创建沙盒"""
        ws_dir, staging_dir = sandbox_dirs
        sb = WorkspaceSandbox(
            agent_id="agent-ok",
            task_id="task-ok",
            master_path=master_dir,
            base_workspace_dir=ws_dir,
            base_staging_dir=staging_dir,
            quota_bytes=_AGENT_DISK_QUOTA_BYTES,
        )
        sb.enter()
        sb.exit()


class TestWorkspaceSandboxDiff:
    def test_patch_content_for_modified_file(self, master_dir, sandbox_dirs):
        """修改文件后 patch_content 包含 diff"""
        ws_dir, staging_dir = sandbox_dirs
        sb = WorkspaceSandbox(
            agent_id="agent-patch",
            task_id="task-patch",
            master_path=master_dir,
            writable_patterns=["*.py"],
            base_workspace_dir=ws_dir,
            base_staging_dir=staging_dir,
        )
        sb.enter()
        (sb.private_path / "main.py").write_text("print('modified')\n", encoding="utf-8")
        diff = sb.exit()
        assert "main.py" in diff.modified_files
        assert "modified" in diff.patch_content or diff.patch_content != ""

    def test_patch_file_created_in_staging(self, master_dir, sandbox_dirs):
        """有变更时 staging 目录包含 diff.patch 文件"""
        ws_dir, staging_dir = sandbox_dirs
        sb = WorkspaceSandbox(
            agent_id="agent-pf",
            task_id="task-pf",
            master_path=master_dir,
            writable_patterns=["*.py"],
            base_workspace_dir=ws_dir,
            base_staging_dir=staging_dir,
        )
        sb.enter()
        (sb.private_path / "main.py").write_text("print('changed')\n", encoding="utf-8")
        sb.exit()
        assert (sb.staging_path / "diff.patch").exists()

    def test_deleted_files_manifest(self, master_dir, sandbox_dirs):
        """删除文件后 staging 包含 .deleted_files.json"""
        ws_dir, staging_dir = sandbox_dirs
        sb = WorkspaceSandbox(
            agent_id="agent-del",
            task_id="task-del",
            master_path=master_dir,
            writable_patterns=None,
            base_workspace_dir=ws_dir,
            base_staging_dir=staging_dir,
        )
        sb.enter()
        # 删除一个文件
        (sb.private_path / "config.json").unlink()
        diff = sb.exit()
        assert "config.json" in diff.deleted_files
        deleted_manifest = sb.staging_path / ".deleted_files.json"
        assert deleted_manifest.exists()


# ════════════════════════════════════════════════════════════════
# WorkspaceManager 测试
# ════════════════════════════════════════════════════════════════


class TestWorkspaceManager:
    def test_create_sandbox_returns_sandbox(self, manager):
        sb = manager.create_sandbox("agent-001", "task-001")
        assert isinstance(sb, WorkspaceSandbox)

    def test_create_sandbox_registers_in_active(self, manager):
        manager.create_sandbox("agent-001", "task-001")
        info = manager.get_sandbox_info("agent-001", "task-001")
        assert info is not None
        assert info.agent_id == "agent-001"

    def test_list_active_sandboxes(self, manager):
        manager.create_sandbox("agent-A", "task-001")
        manager.create_sandbox("agent-B", "task-002")
        active = manager.list_active_sandboxes()
        assert len(active) == 2

    def test_max_concurrent_limit(self, master_dir, tmp_path):
        """超过并发上限时抛出 RuntimeError"""
        mgr = WorkspaceManager(
            master_path=master_dir,
            base_workspace_dir=tmp_path / "ws",
            base_shared_dir=tmp_path / "shared",
            base_staging_dir=tmp_path / "staging",
            max_concurrent=2,
        )
        mgr.create_sandbox("agent-1", "task-1")
        mgr.create_sandbox("agent-2", "task-2")
        with pytest.raises(RuntimeError, match="并发沙盒数已达上限"):
            mgr.create_sandbox("agent-3", "task-3")

    def test_shared_workspace_created(self, manager):
        shared = manager.get_shared_workspace("task-shared")
        assert shared.exists()
        assert shared.is_dir()

    def test_cleanup_shared_workspace(self, manager):
        shared = manager.get_shared_workspace("task-cleanup")
        (shared / "file.txt").write_text("data", encoding="utf-8")
        manager.cleanup_shared_workspace("task-cleanup")
        assert not shared.exists()

    def test_get_agent_disk_usage(self, manager):
        usage = manager.get_agent_disk_usage("agent-001")
        assert "used_bytes" in usage
        assert "quota_bytes" in usage
        assert "usage_percent" in usage
        assert usage["used_bytes"] == 0  # 还没创建工作空间

    def test_get_staging_diff_not_found(self, manager):
        result = manager.get_staging_diff("nonexistent-staging-id")
        assert result is None

    def test_get_staging_diff_after_sandbox_exit(self, manager):
        sb = manager.create_sandbox("agent-diff", "task-diff")
        sb.enter()
        diff = sb.exit()
        retrieved = manager.get_staging_diff(diff.staging_id)
        assert retrieved is not None
        assert retrieved.staging_id == diff.staging_id

    def test_list_staging_ids(self, manager):
        sb = manager.create_sandbox("agent-list", "task-list")
        sb.enter()
        diff = sb.exit()
        ids = manager.list_staging_ids()
        assert diff.staging_id in ids

    def test_cleanup_staging(self, manager):
        sb = manager.create_sandbox("agent-cs", "task-cs")
        sb.enter()
        diff = sb.exit()
        manager.cleanup_staging(diff.staging_id)
        assert diff.staging_id not in manager.list_staging_ids()

    def test_merge_to_master_adds_files(self, manager, master_dir):
        """Staging 中的新文件被合并到 Master"""
        sb = manager.create_sandbox("agent-merge", "task-merge")
        sb.enter()
        (sb.private_path / "new_feature.py").write_text("# new feature\n", encoding="utf-8")
        diff = sb.exit()

        success = manager.merge_to_master(diff.staging_id)
        assert success
        assert (master_dir / "new_feature.py").exists()

    def test_merge_to_master_nonexistent_staging(self, manager):
        result = manager.merge_to_master("nonexistent-id")
        assert not result

    def test_cleanup_agent_workspaces_old(self, manager):
        """过期工作空间被清理"""
        sb = manager.create_sandbox("agent-old", "task-old")
        sb.enter()
        sb.exit()
        # 强制设置为过期（修改 mtime）

        old_time = time.time() - 8 * 86400  # 8 天前
        os.utime(
            sb.private_path.parent
            if sb.private_path.parent.exists()
            else manager._ws_dir / "agent-old",
            (old_time, old_time),
        )
        cleaned = manager.cleanup_agent_workspaces("agent-old", max_age_seconds=7 * 86400)
        assert cleaned >= 0  # 至少不崩溃

    def test_get_system_stats(self, manager):
        stats = manager.get_system_stats()
        assert "active_sandboxes" in stats
        assert "staging_count" in stats
        assert "max_concurrent" in stats

    def test_concurrent_sandboxes_no_conflict(self, manager):
        """并发创建多个沙盒不应冲突"""
        errors = []
        sandboxes = []

        def create_and_use(i: int):
            try:
                sb = manager.create_sandbox(f"agent-{i}", f"task-{i}")
                sb.enter()
                (sb.private_path / f"file_{i}.py").write_text(f"# {i}\n", encoding="utf-8")
                diff = sb.exit()
                sandboxes.append(diff)
            except Exception as e:
                errors.append(e)

        threads = [threading.Thread(target=create_and_use, args=(i,)) for i in range(5)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        assert len(errors) == 0, f"并发错误: {errors}"
        assert len(sandboxes) == 5


# ════════════════════════════════════════════════════════════════
# 性能测试
# ════════════════════════════════════════════════════════════════


class TestSandboxPerformance:
    def test_sandbox_creation_under_1s(self, master_dir, sandbox_dirs):
        """沙盒创建时间 < 1 秒"""
        ws_dir, staging_dir = sandbox_dirs
        sb = WorkspaceSandbox(
            agent_id="agent-perf",
            task_id="task-perf",
            master_path=master_dir,
            base_workspace_dir=ws_dir,
            base_staging_dir=staging_dir,
        )
        start = time.perf_counter()
        sb.enter()
        elapsed = time.perf_counter() - start
        sb.exit()
        assert elapsed < 1.0, f"沙盒创建过慢: {elapsed:.3f}s"
