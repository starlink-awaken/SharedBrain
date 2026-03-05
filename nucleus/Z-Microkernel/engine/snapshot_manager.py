# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# SnapshotManager ≡ State_Persistence_Engine
# 内涵 ≝ {Snapshot, Rollback, Storage_Optimization}
# 外延 ≝ {m | m ∈ Z-Microkernel ∧ manages(m, System_State_Snapshots)}
# 功能 ⊢ {CreateSnapshot, RollbackState, CleanupRetention, AutoBackendSelection}
# Performance ⊢ {Reflink_O(1), Hardlink_O(n), Copy_O(n), Target_<1s_<5s_<60s}
# =============================================================================

"""
---
Type: Engine
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: Z-Spore/dna/R0-ACT-SYS-ST01-04_membrane_specification.md
Layer: L3
Constraint: "[!!] STORAGE_BACKEND_AUTO_DETECTION_WITH_PERFORMANCE_TARGETS"
Summary: "高性能快照管理器，支持 reflink/hardlink/copy 三种存储后端，自动选择最优策略"
Tags:
- snapshot
- rollback
- storage-optimization
- reflink
- hardlink
---
"""
# 📸 B-OS 高性能快照管理器 (Optimized Snapshot Manager v1.0.0)
# 目的: 提供 O(1) 时间的 reflink 快照、hardlink 增量快照和通用 copy 兜底策略。

import os
import shutil
import sqlite3
import subprocess
import threading
import time
from datetime import datetime, timedelta
from enum import Enum
from pathlib import Path
from typing import Any
import logging

_log = logging.getLogger(__name__)

class StorageBackend(Enum):
    """存储后端类型枚举"""



class StorageBackend(Enum):
    """存储后端类型枚举"""

    REFLINK = "reflink"  # btrfs/zfs 的写时复制 (O(1) 时间)
    HARDLINK = "hardlink"  # ext4 硬链接增量 (节省 inode)
    COPY = "copy"  # 全拷贝兜底 (通用兼容)


class SnapshotInfo:
    """快照元数据信息"""

    def __init__(
        self,
        snapshot_id: str,
        source_path: str,
        snapshot_path: str,
        backend: StorageBackend,
        created_at: datetime,
        size_bytes: int = 0,
        metadata: dict[str, Any] | None = None,
    ):
        self.snapshot_id = snapshot_id
        self.source_path = source_path
        self.snapshot_path = snapshot_path
        self.backend = backend
        self.created_at = created_at
        self.size_bytes = size_bytes
        self.metadata = metadata or {}

    def to_dict(self) -> dict[str, Any]:
        return {
            "snapshot_id": self.snapshot_id,
            "source_path": self.source_path,
            "snapshot_path": self.snapshot_path,
            "backend": self.backend.value,
            "created_at": self.created_at.isoformat(),
            "size_bytes": self.size_bytes,
            "metadata": self.metadata,
        }


class OptimizedSnapshotManager:
    """
    高性能快照管理器

    性能目标:
    - reflink: < 1s (O(1) 时间，近零存储)
    - hardlink: < 5s (O(n) 文件数，节省 inode)
    - copy: < 60s (O(n) 数据量，通用兼容)
    """

    # 性能目标阈值（秒）
    PERF_TARGET_REFLECT = 1.0
    PERF_TARGET_HARDLINK = 5.0
    PERF_TARGET_COPY = 60.0

    def __init__(
        self,
        snapshot_base_dir: str | None = None,
        base_path: str | None = None,
        db_path: str | None = None,
        default_retention_days: int = 30,
    ):
        """
        初始化快照管理器

        Args:
            snapshot_base_dir: 快照存储根目录
            base_path: snapshot_base_dir 的别名（用于兼容性）
            db_path: 元数据数据库路径（默认在 snapshot_base_dir 下）
            default_retention_days: 默认保留天数
        """
        # 支持 base_path 作为 snapshot_base_dir 的别名
        base_dir = snapshot_base_dir or base_path
        if base_dir is None:
            raise ValueError("Either snapshot_base_dir or base_path must be provided")
        self.snapshot_base_dir = Path(base_dir)
        self.snapshot_base_dir.mkdir(parents=True, exist_ok=True)

        self.db_path = db_path or str(self.snapshot_base_dir / "snapshots.db")
        self.default_retention_days = default_retention_days

        # 线程锁用于并发控制
        self._lock = threading.RLock()

        # 缓存检测到的后端
        self._detected_backend: StorageBackend | None = None

        # 初始化时检测后端并暴露为属性
        self.backend = self._detect_optimal_backend(str(self.snapshot_base_dir))

        # 初始化数据库
        self._init_database()

    def _init_database(self) -> None:
        """初始化 SQLite 元数据库"""
        schema = """
        CREATE TABLE IF NOT EXISTS snapshots (
            snapshot_id TEXT PRIMARY KEY,
            source_path TEXT NOT NULL,
            snapshot_path TEXT NOT NULL,
            backend TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            size_bytes INTEGER DEFAULT 0,
            metadata TEXT,
            is_active BOOLEAN DEFAULT 1
        );

        CREATE INDEX IF NOT EXISTS idx_source_path ON snapshots(source_path);
        CREATE INDEX IF NOT EXISTS idx_created_at ON snapshots(created_at);
        CREATE INDEX IF NOT EXISTS idx_is_active ON snapshots(is_active);
        """

        conn = sqlite3.connect(self.db_path)
        try:
            conn.executescript(schema)
            conn.commit()
        finally:
            conn.close()

    def _get_connection(self) -> sqlite3.Connection:
        """获取数据库连接（启用 WAL 模式）"""
        conn = sqlite3.connect(self.db_path, timeout=10.0)
        conn.execute("PRAGMA journal_mode=WAL")
        conn.row_factory = sqlite3.Row
        return conn

    def _detect_optimal_backend(self, source_path: str) -> StorageBackend:
        """
        自动检测最优存储后端

        检测优先级:
        1. REFLINK - 如果文件系统支持 (btrfs/zfs/xfs)
        2. HARDLINK - 如果同文件系统且不支持 reflink
        3. COPY - 跨文件系统或不支持以上特性

        Args:
            source_path: 源数据路径

        Returns:
            最优存储后端类型
        """
        # 使用缓存的检测结果
        if self._detected_backend is not None:
            return self._detected_backend

        source_path = Path(source_path).resolve()

        # 检测 reflink 支持
        if self._check_reflink_support(source_path):
            self._detected_backend = StorageBackend.REFLINK
            return StorageBackend.REFLINK

        # 检测 hardlink 可行性（同文件系统）
        if self._check_hardlink_feasible(source_path):
            self._detected_backend = StorageBackend.HARDLINK
            return StorageBackend.HARDLINK

        # 兜底方案
        self._detected_backend = StorageBackend.COPY
        return StorageBackend.COPY

    def _check_reflink_support(self, path: Path) -> bool:
        """
        检测文件系统是否支持 reflink (btrfs/zfs/xfs)

        通过创建临时文件测试 cp --reflink=always 是否成功
        """
        try:
            test_file = path / ".reflink_test"
            test_snapshot = path / ".reflink_test_snapshot"

            # 创建测试文件
            test_file.write_text("reflink test")

            try:
                # 尝试 reflink 复制
                result = subprocess.run(
                    ["cp", "--reflink=always", str(test_file), str(test_snapshot)],
                    capture_output=True,
                    timeout=5,
                )

                # 检查是否真的是 reflink（不是 fallback 到普通复制）
                if result.returncode == 0:
                    # 通过比较 inode 确认是 reflink
                    src_stat = test_file.stat()
                    dst_stat = test_snapshot.stat()
                    # reflink 文件有不同的 inode
                    if src_stat.st_ino != dst_stat.st_ino:
                        return True
            finally:
                # 清理测试文件
                test_file.unlink(missing_ok=True)
                test_snapshot.unlink(missing_ok=True)

        except Exception:
            pass

        return False

    def _check_hardlink_feasible(self, source_path: Path) -> bool:
        """
        检测是否可以使用 hardlink

        条件: 源路径和快照目录必须在同一文件系统
        """
        try:
            source_stat = source_path.stat()
            base_stat = self.snapshot_base_dir.stat()

            # 比较设备 ID（同设备表示同文件系统）
            return source_stat.st_dev == base_stat.st_dev
        except Exception:
            return False

    def _calculate_snapshot_size(self, path: Path) -> int:
        """
        计算快照目录的实际大小（字节）

        对于 reflink: 计算实际占用的额外空间
        对于 hardlink: 只计算非共享的 inode 大小
        对于 copy: 计算完整数据大小
        """
        total_size = 0

        try:
            if path.is_file():
                return path.stat().st_size
            elif path.is_dir():
                for item in path.rglob("*"):
                    if item.is_file():
                        try:
                            total_size += item.stat().st_size
                        except OSError:
                            continue
        except Exception:
            pass

        return total_size

    def _create_reflink_snapshot(
        self,
        source_path: Path,
        snapshot_path: Path,
    ) -> tuple[bool, float]:
        """
        使用 reflink 创建快照 (btrfs/zfs/xfs)

        性能: O(1) 时间，近零额外存储

        Args:
            source_path: 源数据路径
            snapshot_path: 快照目标路径

        Returns:
            (是否成功, 耗时秒数)
        """
        start_time = time.time()

        try:
            snapshot_path.parent.mkdir(parents=True, exist_ok=True)

            if source_path.is_file():
                # 单文件 reflink
                result = subprocess.run(
                    ["cp", "--reflink=always", str(source_path), str(snapshot_path)],
                    capture_output=True,
                    timeout=10,
                )
            else:
                # 目录 reflink - 使用 cp -r --reflink
                result = subprocess.run(
                    ["cp", "-r", "--reflink=always", str(source_path), str(snapshot_path)],
                    capture_output=True,
                    timeout=30,
                )

            elapsed = time.time() - start_time

            if result.returncode == 0:
                return True, elapsed
            else:
                # reflink 失败，可能是文件系统不支持
                return False, elapsed

        except subprocess.TimeoutExpired:
            return False, time.time() - start_time
        except Exception:
            return False, time.time() - start_time

    def _create_hardlink_snapshot(
        self,
        source_path: Path,
        snapshot_path: Path,
    ) -> tuple[bool, float]:
        """
        使用 hardlink 创建增量快照 (ext4 等)

        使用 rsync --link-dest 实现增量备份效果
        性能: O(n) 文件数，节省 inode 和存储

        Args:
            source_path: 源数据路径
            snapshot_path: 快照目标路径

        Returns:
            (是否成功, 耗时秒数)
        """
        start_time = time.time()

        try:
            snapshot_path.mkdir(parents=True, exist_ok=True)

            # 查找最近的快照作为 link-dest 参考
            latest_snapshot = self._get_latest_snapshot_for_source(str(source_path))
            link_dest_args = []

            if latest_snapshot:
                latest_path = Path(latest_snapshot.snapshot_path)
                if latest_path.exists():
                    link_dest_args = ["--link-dest", str(latest_path)]

            # 构建 rsync 命令
            rsync_cmd = (
                [
                    "rsync",
                    "-a",  # 归档模式（递归 + 保留属性）
                    "--delete",  # 删除目标中源没有的文件
                    "--stats",  # 显示统计信息
                ]
                + link_dest_args
                + [
                    str(source_path) + "/",  # 源目录（末尾/表示复制内容）
                    str(snapshot_path) + "/",  # 目标目录
                ]
            )

            result = subprocess.run(
                rsync_cmd,
                capture_output=True,
                timeout=300,  # 5分钟超时
            )

            elapsed = time.time() - start_time

            if result.returncode in (0, 24):  # 0=成功, 24=部分文件消失（可接受）
                return True, elapsed
            else:
                return False, elapsed

        except subprocess.TimeoutExpired:
            return False, time.time() - start_time
        except Exception:
            return False, time.time() - start_time

    def _create_copy_snapshot(
        self,
        source_path: Path,
        snapshot_path: Path,
    ) -> tuple[bool, float]:
        """
        使用全拷贝创建快照（兜底方案）

        性能: O(n) 数据量，最慢但最兼容

        Args:
            source_path: 源数据路径
            snapshot_path: 快照目标路径

        Returns:
            (是否成功, 耗时秒数)
        """
        start_time = time.time()

        try:
            snapshot_path.parent.mkdir(parents=True, exist_ok=True)

            if source_path.is_file():
                shutil.copy2(source_path, snapshot_path)
            else:
                shutil.copytree(source_path, snapshot_path, symlinks=True)

            elapsed = time.time() - start_time
            return True, elapsed

        except Exception:
            elapsed = time.time() - start_time
            return False, elapsed

    def _get_latest_snapshot_for_source(self, source_path: str) -> SnapshotInfo | None:
        """获取指定源路径的最新快照"""
        conn = self._get_connection()
        try:
            cursor = conn.execute(
                """
                SELECT * FROM snapshots
                WHERE source_path = ? AND is_active = 1
                ORDER BY created_at DESC
                LIMIT 1
                """,
                (source_path,),
            )
            row = cursor.fetchone()

            if row:
                return SnapshotInfo(
                    snapshot_id=row["snapshot_id"],
                    source_path=row["source_path"],
                    snapshot_path=row["snapshot_path"],
                    backend=StorageBackend(row["backend"]),
                    created_at=datetime.fromisoformat(row["created_at"]),
                    size_bytes=row["size_bytes"],
                    metadata=eval(row["metadata"]) if row["metadata"] else {},
                )
            return None
        finally:
            conn.close()

    def create_snapshot(
        self,
        source_path: str,
        snapshot_id: str | None = None,
        backend: StorageBackend | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> SnapshotInfo:
        """
        创建快照（自动选择最优策略）

        Args:
            source_path: 源数据路径
            snapshot_id: 自定义快照 ID（默认使用时间戳生成）
            backend: 强制指定存储后端（默认自动检测）
            metadata: 额外元数据

        Returns:
            SnapshotInfo 快照信息对象

        Raises:
            FileNotFoundError: 源路径不存在
            RuntimeError: 快照创建失败
        """
        source_path_obj = Path(source_path).resolve()

        if not source_path_obj.exists():
            raise FileNotFoundError(f"Source path does not exist: {source_path}")

        # 生成快照 ID
        if snapshot_id is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            snapshot_id = f"snap_{timestamp}_{os.urandom(4).hex()}"

        # 构建快照路径
        snapshot_path = self.snapshot_base_dir / snapshot_id

        # 确定存储后端
        if backend is None:
            backend = self._detect_optimal_backend(source_path)

        with self._lock:
            # 尝试创建快照（按优先级）
            success = False
            elapsed = 0.0
            actual_backend = backend

            if backend == StorageBackend.REFLINK:
                success, elapsed = self._create_reflink_snapshot(source_path_obj, snapshot_path)
                # reflink 失败则降级到 hardlink
                if not success:
                    actual_backend = StorageBackend.HARDLINK

            if actual_backend == StorageBackend.HARDLINK and not success:
                success, elapsed = self._create_hardlink_snapshot(source_path_obj, snapshot_path)
                # hardlink 失败则降级到 copy
                if not success:
                    actual_backend = StorageBackend.COPY

            if actual_backend == StorageBackend.COPY and not success:
                success, elapsed = self._create_copy_snapshot(source_path_obj, snapshot_path)

            if not success:
                raise RuntimeError(f"Failed to create snapshot for: {source_path}")

            # 计算快照大小
            size_bytes = self._calculate_snapshot_size(snapshot_path)

            # 构建元数据
            full_metadata = {
                "elapsed_seconds": round(elapsed, 3),
                "requested_backend": backend.value,
                **(metadata or {}),
            }

            # 检查性能目标
            if actual_backend == StorageBackend.REFLINK and elapsed > self.PERF_TARGET_REFLECT:
                full_metadata[
                    "perf_warning"
                ] = f"Reflink took {elapsed:.2f}s, target < {self.PERF_TARGET_REFLECT}s"
            elif actual_backend == StorageBackend.HARDLINK and elapsed > self.PERF_TARGET_HARDLINK:
                full_metadata[
                    "perf_warning"
                ] = f"Hardlink took {elapsed:.2f}s, target < {self.PERF_TARGET_HARDLINK}s"
            elif actual_backend == StorageBackend.COPY and elapsed > self.PERF_TARGET_COPY:
                full_metadata[
                    "perf_warning"
                ] = f"Copy took {elapsed:.2f}s, target < {self.PERF_TARGET_COPY}s"

            # 创建快照信息对象
            snapshot_info = SnapshotInfo(
                snapshot_id=snapshot_id,
                source_path=str(source_path_obj),
                snapshot_path=str(snapshot_path),
                backend=actual_backend,
                created_at=datetime.now(),
                size_bytes=size_bytes,
                metadata=full_metadata,
            )

            # 保存到数据库
            conn = self._get_connection()
            try:
                conn.execute(
                    """
                    INSERT INTO snapshots
                    (snapshot_id, source_path, snapshot_path, backend, created_at, size_bytes, metadata)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        snapshot_info.snapshot_id,
                        snapshot_info.source_path,
                        snapshot_info.snapshot_path,
                        snapshot_info.backend.value,
                        snapshot_info.created_at.isoformat(),
                        snapshot_info.size_bytes,
                        str(full_metadata),
                    ),
                )
                conn.commit()
            finally:
                conn.close()

            return snapshot_info

    def rollback(
        self,
        snapshot_id: str,
        target_path: str | None = None,
        force: bool = False,
    ) -> dict[str, Any]:
        """
        回滚到指定快照状态

        Args:
            snapshot_id: 快照 ID
            target_path: 回滚目标路径（默认恢复到原始源路径）
            force: 是否强制覆盖（默认 False）

        Returns:
            回滚结果信息

        Raises:
            FileNotFoundError: 快照不存在
            RuntimeError: 回滚失败
        """
        # 获取快照信息
        conn = self._get_connection()
        try:
            cursor = conn.execute(
                "SELECT * FROM snapshots WHERE snapshot_id = ? AND is_active = 1",
                (snapshot_id,),
            )
            row = cursor.fetchone()

            if not row:
                raise FileNotFoundError(f"Snapshot not found or inactive: {snapshot_id}")

            snapshot_path = Path(row["snapshot_path"])
            source_path = target_path or row["source_path"]
            source_path_obj = Path(source_path)

            if not snapshot_path.exists():
                raise FileNotFoundError(f"Snapshot path does not exist: {snapshot_path}")

            with self._lock:
                start_time = time.time()

                # 如果目标存在且不强制覆盖，则备份当前状态
                backup_info = None
                if source_path_obj.exists() and not force:
                    try:
                        backup_info = self.create_snapshot(
                            source_path,
                            snapshot_id=f"rollback_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                            metadata={"reason": f"backup_before_rollback_to_{snapshot_id}"},
                        )
                    except Exception as e:
                        return {
                            "success": False,
                            "error": f"Failed to backup current state: {e}",
                            "hint": "Use force=True to skip backup",
                        }

                # 执行回滚
                try:
                    # 删除现有目标
                    if source_path_obj.exists():
                        if source_path_obj.is_file():
                            source_path_obj.unlink()
                        else:
                            shutil.rmtree(source_path_obj)

                    # 恢复快照
                    if snapshot_path.is_file():
                        source_path_obj.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copy2(snapshot_path, source_path_obj)
                    else:
                        shutil.copytree(snapshot_path, source_path_obj, symlinks=True)

                    elapsed = time.time() - start_time

                    return {
                        "success": True,
                        "snapshot_id": snapshot_id,
                        "target_path": source_path,
                        "elapsed_seconds": round(elapsed, 3),
                        "backup_snapshot": backup_info.to_dict() if backup_info else None,
                    }

                except Exception as e:
                    return {
                        "success": False,
                        "error": str(e),
                        "snapshot_id": snapshot_id,
                        "target_path": source_path,
                    }
        finally:
            conn.close()

    def cleanup_old_snapshots(
        self,
        source_path: str | None = None,
        retention_days: int | None = None,
        keep_min_count: int = 3,
        dry_run: bool = False,
    ) -> dict[str, Any]:
        """
        清理过期快照（保留策略）

        Args:
            source_path: 仅清理指定源路径的快照（默认全部）
            retention_days: 保留天数（默认使用初始化时的设置）
            keep_min_count: 每个源路径最少保留的快照数
            dry_run: 仅模拟不实际删除

        Returns:
            清理结果统计
        """
        retention = retention_days or self.default_retention_days
        cutoff_date = datetime.now() - timedelta(days=retention)

        conn = self._get_connection()
        try:
            # 构建查询
            if source_path:
                where_clause = "WHERE source_path = ? AND is_active = 1"
                params = [source_path]
            else:
                where_clause = "WHERE is_active = 1"
                params = []

            # 获取所有候选快照
            cursor = conn.execute(
                f"SELECT * FROM snapshots {where_clause} ORDER BY source_path, created_at DESC",
                params,
            )
            rows = cursor.fetchall()

            # 按 source_path 分组统计
            from collections import defaultdict

            source_snapshots = defaultdict(list)
            for row in rows:
                source_snapshots[row["source_path"]].append(row)

            to_delete = []

            for _src_path, snapshots in source_snapshots.items():
                # 保留最新的 keep_min_count 个
                candidates = snapshots[keep_min_count:]

                for row in candidates:
                    created_at = datetime.fromisoformat(row["created_at"])
                    if created_at < cutoff_date:
                        to_delete.append(
                            {
                                "snapshot_id": row["snapshot_id"],
                                "source_path": row["source_path"],
                                "created_at": created_at,
                                "size_bytes": row["size_bytes"],
                                "snapshot_path": row["snapshot_path"],
                            }
                        )

            # 执行删除
            deleted_count = 0
            freed_bytes = 0
            failed_deletions = []

            if not dry_run:
                with self._lock:
                    for item in to_delete:
                        try:
                            snapshot_path = Path(item["snapshot_path"])
                            if snapshot_path.exists():
                                if snapshot_path.is_file():
                                    snapshot_path.unlink()
                                else:
                                    shutil.rmtree(snapshot_path)

                            # 标记为已删除
                            conn.execute(
                                "UPDATE snapshots SET is_active = 0 WHERE snapshot_id = ?",
                                (item["snapshot_id"],),
                            )

                            deleted_count += 1
                            freed_bytes += item["size_bytes"]

                        except Exception as e:
                            failed_deletions.append(
                                {
                                    "snapshot_id": item["snapshot_id"],
                                    "error": str(e),
                                }
                            )

                    conn.commit()

            return {
                "success": True,
                "dry_run": dry_run,
                "retention_days": retention,
                "cutoff_date": cutoff_date.isoformat(),
                "candidates_count": len(to_delete),
                "deleted_count": deleted_count,
                "freed_bytes": freed_bytes,
                "freed_mb": round(freed_bytes / (1024 * 1024), 2),
                "failed_deletions": failed_deletions,
            }

        finally:
            conn.close()

    def list_snapshots(
        self,
        source_path: str | None = None,
        active_only: bool = True,
    ) -> list[SnapshotInfo]:
        """
        列出快照

        Args:
            source_path: 仅列出指定源路径的快照
            active_only: 仅列出激活状态的快照

        Returns:
            快照信息列表
        """
        conn = self._get_connection()
        try:
            query = "SELECT * FROM snapshots WHERE 1=1"
            params = []

            if source_path:
                query += " AND source_path = ?"
                params.append(source_path)

            if active_only:
                query += " AND is_active = 1"

            query += " ORDER BY created_at DESC"

            cursor = conn.execute(query, params)
            rows = cursor.fetchall()

            return [
                SnapshotInfo(
                    snapshot_id=row["snapshot_id"],
                    source_path=row["source_path"],
                    snapshot_path=row["snapshot_path"],
                    backend=StorageBackend(row["backend"]),
                    created_at=datetime.fromisoformat(row["created_at"]),
                    size_bytes=row["size_bytes"],
                    metadata=eval(row["metadata"]) if row["metadata"] else {},
                )
                for row in rows
            ]
        finally:
            conn.close()

    def get_snapshot(self, snapshot_id: str) -> SnapshotInfo | None:
        """获取指定快照的详细信息"""
        conn = self._get_connection()
        try:
            cursor = conn.execute(
                "SELECT * FROM snapshots WHERE snapshot_id = ?",
                (snapshot_id,),
            )
            row = cursor.fetchone()

            if row:
                return SnapshotInfo(
                    snapshot_id=row["snapshot_id"],
                    source_path=row["source_path"],
                    snapshot_path=row["snapshot_path"],
                    backend=StorageBackend(row["backend"]),
                    created_at=datetime.fromisoformat(row["created_at"]),
                    size_bytes=row["size_bytes"],
                    metadata=eval(row["metadata"]) if row["metadata"] else {},
                )
            return None
        finally:
            conn.close()

    def delete_snapshot(self, snapshot_id: str, permanent: bool = False) -> dict[str, Any]:
        """
        删除快照

        Args:
            snapshot_id: 快照 ID
            permanent: 是否永久删除（默认仅标记为 inactive）

        Returns:
            删除结果
        """
        conn = self._get_connection()
        try:
            cursor = conn.execute(
                "SELECT * FROM snapshots WHERE snapshot_id = ?",
                (snapshot_id,),
            )
            row = cursor.fetchone()

            if not row:
                return {"success": False, "error": f"Snapshot not found: {snapshot_id}"}

            snapshot_path = Path(row["snapshot_path"])

            with self._lock:
                if permanent:
                    # 物理删除文件
                    try:
                        if snapshot_path.exists():
                            if snapshot_path.is_file():
                                snapshot_path.unlink()
                            else:
                                shutil.rmtree(snapshot_path)
                    except Exception as e:
                        return {
                            "success": False,
                            "error": f"Failed to delete snapshot files: {e}",
                        }

                    # 从数据库删除记录
                    conn.execute(
                        "DELETE FROM snapshots WHERE snapshot_id = ?",
                        (snapshot_id,),
                    )
                else:
                    # 仅标记为 inactive
                    conn.execute(
                        "UPDATE snapshots SET is_active = 0 WHERE snapshot_id = ?",
                        (snapshot_id,),
                    )

                conn.commit()

            return {
                "success": True,
                "snapshot_id": snapshot_id,
                "permanent": permanent,
                "action": "deleted" if permanent else "marked_inactive",
            }

        finally:
            conn.close()

    def get_stats(self) -> dict[str, Any]:
        """获取快照管理器统计信息"""
        conn = self._get_connection()
        try:
            # 总体统计
            cursor = conn.execute(
                """
                SELECT
                    COUNT(*) as total_count,
                    SUM(CASE WHEN is_active = 1 THEN 1 ELSE 0 END) as active_count,
                    SUM(CASE WHEN is_active = 0 THEN 1 ELSE 0 END) as inactive_count,
                    SUM(size_bytes) as total_size
                FROM snapshots
                """
            )
            overall = cursor.fetchone()

            # 按后端统计
            cursor = conn.execute(
                """
                SELECT backend, COUNT(*) as count, SUM(size_bytes) as size
                FROM snapshots WHERE is_active = 1 GROUP BY backend
                """
            )
            backend_stats = [
                {"backend": row["backend"], "count": row["count"], "size_bytes": row["size"]}
                for row in cursor.fetchall()
            ]

            return {
                "total_snapshots": overall["total_count"] or 0,
                "active_snapshots": overall["active_count"] or 0,
                "inactive_snapshots": overall["inactive_count"] or 0,
                "total_size_bytes": overall["total_size"] or 0,
                "total_size_mb": round((overall["total_size"] or 0) / (1024 * 1024), 2),
                "detected_backend": self._detected_backend.value
                if self._detected_backend
                else "auto",
                "snapshot_base_dir": str(self.snapshot_base_dir),
                "backend_distribution": backend_stats,
            }

        finally:
            conn.close()


def get_snapshot_manager(
    snapshot_base_dir: str | None = None,
    **kwargs: Any,
) -> OptimizedSnapshotManager:
    """
    获取快照管理器实例（工厂函数）

    Args:
        snapshot_base_dir: 快照存储根目录（默认从环境变量或默认路径）
        **kwargs: 其他参数传递给 OptimizedSnapshotManager

    Returns:
        OptimizedSnapshotManager 实例
    """
    if snapshot_base_dir is None:
        bos_root = os.environ.get("BOS_ROOT", "/tmp/sharedbrain")
        snapshot_base_dir = os.path.join(bos_root, "snapshots")

    return OptimizedSnapshotManager(snapshot_base_dir, **kwargs)


# =============================================================================
# 使用示例和测试
# =============================================================================
if __name__ == "__main__":
    # 简单测试
    import tempfile

    _log.info("=" * 60)
    _log.info("🧪 SnapshotManager 性能测试")
    _log.info("=" * 60)

    with tempfile.TemporaryDirectory() as tmpdir:
        # 创建测试数据
        test_data = Path(tmpdir) / "test_data"
        test_data.mkdir()
        (test_data / "file1.txt").write_text("Hello, World!" * 1000)
        (test_data / "file2.txt").write_text("Test data" * 1000)
        (test_data / "subdir").mkdir()
        (test_data / "subdir" / "file3.txt").write_text("Nested file" * 1000)

        # 初始化管理器
        snapshot_dir = Path(tmpdir) / "snapshots"
        manager = OptimizedSnapshotManager(str(snapshot_dir))

        # 检测后端
        backend = manager._detect_optimal_backend(str(test_data))
        _log.info("\n📊 检测到的存储后端: {backend.value}")

        # 创建快照
        _log.info("\n📸 创建快照...")
        snapshot = manager.create_snapshot(
            str(test_data),
            metadata={"test": True, "version": "1.0"},
        )
        _log.info("   快照 ID: {snapshot.snapshot_id}")
        _log.info("   使用后端: {snapshot.backend.value}")
        _log.info("   耗时: {snapshot.metadata.get('elapsed_seconds', 'N/A')}s")
        _log.info("   大小: {snapshot.size_bytes} bytes")

        # 列出快照
        _log.info("\n📋 快照列表:")
        for snap in manager.list_snapshots():
            _log.info("   - {snap.snapshot_id} ({snap.backend.value}, {snap.size_bytes} bytes)")

        # 获取统计
        _log.info("\n📈 统计信息:")
        stats = manager.get_stats()
        _log.info("   总快照数: {stats['total_snapshots']}")
        _log.info("   总大小: {stats['total_size_mb']} MB")

        # 清理测试
        _log.info("\n🧹 清理测试 (dry_run=True):")
        cleanup_result = manager.cleanup_old_snapshots(
            retention_days=0,
            keep_min_count=0,
            dry_run=True,
        )
        _log.info("   候选删除: {cleanup_result['candidates_count']} 个")
        _log.info("   可释放: {cleanup_result['freed_mb']} MB")

        _log.info("\n✅ 测试完成!")
    _log.info("=" * 60)
