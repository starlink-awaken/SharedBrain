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
Owner: '@Prime'
Authority: D-Execution/rules/workspace_isolation.md
Layer: L3
Constraint: "[!!] SANDBOXED_WORKSPACE_NO_ESCAPE"
Summary: 'Workspace Sandbox for task isolation to prevent concurrent file conflicts.'
---

Workspace Sandbox - 工作空间沙盒

职责:
- 为任务提供隔离的工作空间，防止并发文件冲突
- 实现 Copy-on-Write（或简单目录复制）到隔离的 .runtime/workspaces/ 目录
- 跟踪修改的文件并在退出时生成差异
- 实现符号链接逃逸预防（安全）

作者: Alpha Phase Task A2
日期: 2026-03-02
状态: 生产就绪
"""

import hashlib
import logging
import os
import shutil
import sys
from typing import Any

# 导入基础细胞膜协议
sys.path.insert(0, "nucleus/Z-Microkernel/organs")
from base_membrane import BaseMembrane

logger = logging.getLogger(__name__)


class WorkspaceSandbox(BaseMembrane):
    """工作空间沙盒上下文管理器。

    将源目录复制到隔离的工作空间，跟踪修改，并在退出时生成差异。
    防止符号链接逃逸，确保安全隔离。

    示例:
        with WorkspaceSandbox('/path/to/source') as sandbox:
            # 在 sandbox.workspace_path 中工作
            with open(os.path.join(sandbox.workspace_path, 'file.txt'), 'w') as f:
                f.write('modified')
        # 退出时自动生成差异
        print(sandbox.diff_summary)
    """

    def __init__(
        self,
        source_path: str,
        workspace_id: str | None = None,
        workspace_root: str = ".runtime/workspaces",
        copy_method: str = "copy",  # "copy" 或 "cow" (未来实现)
        track_changes: bool = True,
        prevent_symlink_escape: bool = True,
    ):
        """初始化沙盒。

        Args:
            source_path: 源目录路径
            workspace_id: 工作空间ID，如果为None则自动生成
            workspace_root: 工作空间根目录，默认为 .runtime/workspaces
            copy_method: 复制方法，目前仅支持 "copy"
            track_changes: 是否跟踪文件修改
            prevent_symlink_escape: 是否防止符号链接逃逸
        """
        super().__init__(metadata_path="organs/D-Execution/organs/workspace_sandbox.py")
        self.source_path = os.path.abspath(source_path)
        if not os.path.exists(self.source_path):
            raise ValueError(f"源目录不存在: {self.source_path}")

        self.workspace_root = os.path.abspath(workspace_root)
        self.workspace_id = workspace_id or self._generate_workspace_id()
        self.workspace_path = os.path.join(self.workspace_root, self.workspace_id)
        self.copy_method = copy_method
        self.track_changes = track_changes
        self.prevent_symlink_escape = prevent_symlink_escape

        # 状态变量
        self._original_hashes: dict[str, str] = {}  # 相对路径 -> 哈希
        self._modified_files: set[str] = set()  # 相对路径集合
        self._added_files: set[str] = set()  # 新增文件
        self._deleted_files: set[str] = set()  # 删除的文件
        self._diff_summary: dict[str, Any] | None = None
        self._is_entered = False

        logger.info(f"初始化沙盒: source={self.source_path}, workspace={self.workspace_path}")

    def _generate_workspace_id(self) -> str:
        """生成唯一的工作空间ID。"""
        import random
        import time

        timestamp = int(time.time() * 1000)
        rand = random.randint(0, 9999)
        return f"ws_{timestamp}_{rand:04d}"

    def _compute_file_hash(self, filepath: str) -> str:
        """计算文件的哈希值。"""
        hasher = hashlib.sha256()
        try:
            with open(filepath, "rb") as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    hasher.update(chunk)
            return hasher.hexdigest()
        except Exception as e:
            logger.warning(f"无法计算文件哈希 {filepath}: {e}")
            return ""

    def _collect_original_hashes(self, path: str, base_path: str):
        """收集原始文件的哈希值。"""
        for root, dirs, files in os.walk(path):
            # 检查符号链接逃逸（如果启用）
            if self.prevent_symlink_escape:
                for d in dirs[:]:
                    full_d = os.path.join(root, d)
                    if os.path.islink(full_d):
                        logger.warning(f"检测到符号链接目录，跳过: {full_d}")
                        dirs.remove(d)

            for file in files:
                full_file = os.path.join(root, file)
                # 跳过符号链接文件
                if self.prevent_symlink_escape and os.path.islink(full_file):
                    logger.warning(f"检测到符号链接文件，跳过: {full_file}")
                    continue

                rel_path = os.path.relpath(full_file, base_path)
                try:
                    hash_val = self._compute_file_hash(full_file)
                    if hash_val:
                        self._original_hashes[rel_path] = hash_val
                except Exception as e:
                    logger.warning(f"无法处理文件 {full_file}: {e}")

    # 复制时排除的目录名（防止递归复制沙盒自身及无关目录）
    _COPY_EXCLUDE_DIRS: frozenset[str] = frozenset(
        {
            ".runtime",
            ".git",
            ".venv",
            "__pycache__",
            ".pytest_cache",
            "node_modules",
            ".mypy_cache",
            ".ruff_cache",
        }
    )

    def _safe_copy_tree(self, src: str, dst: str):
        """安全复制目录树，防止符号链接逃逸及递归路径爆炸。"""
        abs_dst = os.path.abspath(dst)
        if self.prevent_symlink_escape:
            # 使用自定义复制逻辑跳过符号链接
            for root, dirs, files in os.walk(src):
                # 过滤符号链接目录、排除目录列表，以及目标目录自身（防止递归）
                dirs[:] = [
                    d
                    for d in dirs
                    if not os.path.islink(os.path.join(root, d))
                    and d not in self._COPY_EXCLUDE_DIRS
                    and not os.path.abspath(os.path.join(root, d)).startswith(abs_dst)
                ]

                rel_root = os.path.relpath(root, src)
                dst_root = os.path.join(dst, rel_root)
                os.makedirs(dst_root, exist_ok=True)

                for file in files:
                    src_file = os.path.join(root, file)
                    dst_file = os.path.join(dst_root, file)

                    if os.path.islink(src_file):
                        logger.warning(f"跳过符号链接文件: {src_file}")
                        continue

                    try:
                        shutil.copy2(src_file, dst_file)
                    except PermissionError:
                        logger.warning(f"跳过受保护文件 {src_file}: 免疫守卫阻止")
                        continue
                    except Exception as e:
                        logger.error(f"复制文件失败 {src_file} -> {dst_file}: {e}")
                        raise
        else:
            # 使用标准复制
            shutil.copytree(src, dst, symlinks=False)

    def __enter__(self):
        """进入沙盒上下文。

        复制源目录到工作空间，并开始跟踪更改。
        """
        if self._is_entered:
            raise RuntimeError("沙盒已进入")

        # 确保工作空间根目录存在
        os.makedirs(self.workspace_root, exist_ok=True)

        # 如果工作空间已存在，清理它（安全措施）
        if os.path.exists(self.workspace_path):
            logger.warning(f"工作空间已存在，清理: {self.workspace_path}")
            shutil.rmtree(self.workspace_path)

        # 复制源目录到工作空间
        logger.info(f"复制 {self.source_path} -> {self.workspace_path}")
        if self.copy_method == "copy":
            self._safe_copy_tree(self.source_path, self.workspace_path)
        else:
            raise ValueError(f"不支持的复制方法: {self.copy_method}")

        # 收集原始哈希值（用于跟踪更改）
        if self.track_changes:
            self._collect_original_hashes(self.workspace_path, self.workspace_path)

        self._is_entered = True
        logger.info(f"沙盒已进入，工作空间位于: {self.workspace_path}")
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """退出沙盒上下文。

        计算差异，生成报告，并清理（可选）。
        """
        if not self._is_entered:
            return False

        try:
            if self.track_changes:
                self._compute_diff()
                self._log_diff_summary()

            # 保留工作空间用于调试（未来可配置自动清理）
            # shutil.rmtree(self.workspace_path)
        except Exception as e:
            logger.error(f"退出沙盒时出错: {e}")

        self._is_entered = False
        return False  # 不抑制异常

    def _compute_diff(self):
        """计算工作空间与原始状态的差异。"""
        current_hashes = {}
        for root, dirs, files in os.walk(self.workspace_path):
            # 过滤符号链接目录
            if self.prevent_symlink_escape:
                dirs[:] = [d for d in dirs if not os.path.islink(os.path.join(root, d))]

            for file in files:
                full_file = os.path.join(root, file)
                if self.prevent_symlink_escape and os.path.islink(full_file):
                    continue

                rel_path = os.path.relpath(full_file, self.workspace_path)
                try:
                    hash_val = self._compute_file_hash(full_file)
                    if hash_val:
                        current_hashes[rel_path] = hash_val
                except Exception as e:
                    logger.warning(f"无法计算文件哈希 {full_file}: {e}")

        # 比较差异
        original_files = set(self._original_hashes.keys())
        current_files = set(current_hashes.keys())

        self._added_files = current_files - original_files
        self._deleted_files = original_files - current_files

        self._modified_files = set()
        for file in original_files & current_files:
            if self._original_hashes[file] != current_hashes[file]:
                self._modified_files.add(file)

        # 构建差异摘要
        self._diff_summary = {
            "workspace_id": self.workspace_id,
            "workspace_path": self.workspace_path,
            "source_path": self.source_path,
            "added_files": list(self._added_files),
            "deleted_files": list(self._deleted_files),
            "modified_files": list(self._modified_files),
            "total_changes": len(self._added_files)
            + len(self._deleted_files)
            + len(self._modified_files),
        }

    def _log_diff_summary(self):
        """记录差异摘要。"""
        if not self._diff_summary:
            return

        summary = self._diff_summary
        logger.info(f"沙盒差异摘要 [ID: {summary['workspace_id']}]:")
        logger.info(f"  新增文件: {len(summary['added_files'])}")
        logger.info(f"  删除文件: {len(summary['deleted_files'])}")
        logger.info(f"  修改文件: {len(summary['modified_files'])}")
        logger.info(f"  总更改: {summary['total_changes']}")

        if summary["added_files"]:
            logger.info("  新增文件列表:")
            for f in sorted(summary["added_files"])[:10]:  # 最多显示10个
                logger.info(f"    - {f}")
            if len(summary["added_files"]) > 10:
                logger.info(f"    ... 还有 {len(summary['added_files']) - 10} 个文件")

        if summary["modified_files"]:
            logger.info("  修改文件列表:")
            for f in sorted(summary["modified_files"])[:10]:
                logger.info(f"    - {f}")
            if len(summary["modified_files"]) > 10:
                logger.info(f"    ... 还有 {len(summary['modified_files']) - 10} 个文件")

    @property
    def diff_summary(self) -> dict[str, Any] | None:
        """获取差异摘要。"""
        return self._diff_summary

    def get_diffs(self) -> dict[str, Any]:
        """获取差异摘要（diff_summary 的便捷方法）。"""
        return self._diff_summary or {}

    def get_diff_patch(self, file_path: str) -> str | None:
        """获取特定文件的差异补丁。

        使用 difflib 生成统一差异格式 (Unified Diff)。
        """
        import difflib
        
        if file_path not in self._modified_files:
            return None
            
        src_file = os.path.join(self.source_path, file_path)
        dst_file = os.path.join(self.workspace_path, file_path)
        
        try:
            with open(src_file, 'r', encoding='utf-8') as f1, open(dst_file, 'r', encoding='utf-8') as f2:
                src_lines = f1.readlines()
                dst_lines = f2.readlines()
                
            diff = difflib.unified_diff(
                src_lines, dst_lines,
                fromfile=f"a/{file_path}",
                tofile=f"b/{file_path}",
                lineterm=''
            )
            return ''.join(diff)
        except Exception as e:
            logger.error(f"生成差异补丁失败 {file_path}: {e}")
            return None

    def validate_internal_state(self):
        """验证内部状态（BaseMembrane 要求）。"""
        if self._is_entered and not os.path.exists(self.workspace_path):
            raise RuntimeError(f"工作空间目录不存在: {self.workspace_path}")
        return True
