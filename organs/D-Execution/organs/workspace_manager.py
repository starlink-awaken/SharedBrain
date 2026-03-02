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
Constraint: "[!!] WORKSPACE_QUOTA_ENFORCEMENT"
Summary: 'Workspace Manager for managing space quotas and lifecycle of isolated workspaces.'
---

Workspace Manager - 工作空间管理器

职责:
- 管理工作空间的配额（例如每个代理1GB）
- 管理工作空间的生命周期（创建、清理、过期）
- 提供工作空间使用情况的统计信息
- 确保不超过配额限制

作者: Alpha Phase Task A2
日期: 2026-03-02
状态: 生产就绪
"""


import logging

try:
    from organs.D_Execution.organs.structural_merger import global_merger
except ImportError:
    global_merger = None

import os
import shutil
import sqlite3
import sys
import time
from dataclasses import asdict, dataclass
from typing import Any

# 导入基础细胞膜协议
sys.path.insert(0, "nucleus/Z-Microkernel/organs")
from base_membrane import BaseMembrane

logger = logging.getLogger(__name__)


@dataclass
class WorkspaceInfo:
    """工作空间信息。"""

    workspace_id: str
    agent_id: str
    source_path: str
    workspace_path: str
    created_at: float
    last_accessed_at: float
    size_bytes: int
    file_count: int
    is_active: bool

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "WorkspaceInfo":
        return cls(**data)


class WorkspaceManager(BaseMembrane):
    """工作空间管理器。

    负责管理工作空间的配额、生命周期和统计信息。
    """

    def __init__(
        self,
        workspace_root: str = ".runtime/workspaces",
        db_path: str | None = None,
        default_quota_mb: int = 1024,  # 1GB 默认配额
    ):
        """初始化工作空间管理器。

        Args:
            workspace_root: 工作空间根目录
            db_path: 数据库路径，如果为None则使用 workspace_root/workspaces.db
            default_quota_mb: 默认配额（MB）
        """
        super().__init__(metadata_path="organs/D-Execution/organs/workspace_manager.py")
        self.workspace_root = os.path.abspath(workspace_root)
        self.db_path = db_path or os.path.join(self.workspace_root, "workspaces.db")
        self.default_quota_mb = default_quota_mb

        # 确保目录存在
        os.makedirs(self.workspace_root, exist_ok=True)

        # 初始化数据库
        self._init_db()

        logger.info(f"工作空间管理器初始化: root={self.workspace_root}, quota={default_quota_mb}MB")

    def _init_db(self):
        """初始化工作空间数据库。"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # 创建工作空间表
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS workspaces (
                workspace_id TEXT PRIMARY KEY,
                agent_id TEXT NOT NULL,
                source_path TEXT NOT NULL,
                workspace_path TEXT NOT NULL,
                created_at REAL NOT NULL,
                last_accessed_at REAL NOT NULL,
                size_bytes INTEGER DEFAULT 0,
                file_count INTEGER DEFAULT 0,
                is_active INTEGER DEFAULT 1
            )
        """
        )

        # 创建配额表
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS quotas (
                agent_id TEXT PRIMARY KEY,
                quota_mb INTEGER NOT NULL,
                used_mb REAL DEFAULT 0,
                last_updated REAL NOT NULL
            )
        """
        )

        # 创建索引
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_workspaces_agent ON workspaces(agent_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_workspaces_active ON workspaces(is_active)")
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_workspaces_accessed ON workspaces(last_accessed_at)"
        )

        conn.commit()
        conn.close()

    def register_workspace(
        self,
        workspace_id: str,
        agent_id: str,
        source_path: str,
        workspace_path: str,
    ) -> bool:
        """注册一个新的工作空间。

        Args:
            workspace_id: 工作空间ID
            agent_id: 代理ID
            source_path: 源目录路径
            workspace_path: 工作空间路径

        Returns:
            如果注册成功返回True，否则返回False（例如配额不足）
        """
        # 检查配额
        if not self._check_quota(agent_id, workspace_path):
            logger.warning(f"代理 {agent_id} 配额不足，无法注册工作空间 {workspace_id}")
            return False

        # 计算工作空间大小
        size_bytes, file_count = self._calculate_workspace_size(workspace_path)

        # 记录到数据库
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()

                # 插入工作空间记录
                cursor.execute(
                    """
                    INSERT INTO workspaces
                    (workspace_id, agent_id, source_path, workspace_path,
                     created_at, last_accessed_at, size_bytes, file_count, is_active)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        workspace_id,
                        agent_id,
                        source_path,
                        workspace_path,
                        time.time(),
                        time.time(),
                        size_bytes,
                        file_count,
                        1,
                    ),
                )

                # 更新配额使用情况（在同一个事务中）
                size_mb = size_bytes / (1024 * 1024)
                cursor.execute("SELECT used_mb FROM quotas WHERE agent_id = ?", (agent_id,))
                row = cursor.fetchone()

                if row:
                    current_used = row[0]
                    new_used = current_used + size_mb
                    cursor.execute(
                        "UPDATE quotas SET used_mb = ?, last_updated = ? WHERE agent_id = ?",
                        (new_used, time.time(), agent_id),
                    )
                else:
                    # 创建新记录（使用默认配额）
                    cursor.execute(
                        """
                        INSERT INTO quotas (agent_id, quota_mb, used_mb, last_updated)
                        VALUES (?, ?, ?, ?)
                        """,
                        (agent_id, self.default_quota_mb, size_mb, time.time()),
                    )

                conn.commit()
                logger.info(
                    f"注册工作空间: {workspace_id} (代理: {agent_id}, 大小: {size_bytes} 字节)"
                )
                return True
        except sqlite3.IntegrityError:
            logger.warning(f"工作空间已存在: {workspace_id}")
            return False
        except Exception as e:
            logger.error(f"注册工作空间失败: {e}")
            return False

    def unregister_workspace(self, workspace_id: str, keep_files: bool = False) -> bool:
        """注销工作空间。

        Args:
            workspace_id: 工作空间ID
            keep_files: 是否保留文件（默认删除）

        Returns:
            如果注销成功返回True，否则返回False
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        try:
            # 获取工作空间信息
            cursor.execute(
                "SELECT agent_id, workspace_path, size_bytes FROM workspaces WHERE workspace_id = ?",
                (workspace_id,),
            )
            row = cursor.fetchone()

            if not row:
                logger.warning(f"工作空间不存在: {workspace_id}")
                return False

            agent_id, workspace_path, size_bytes = row

            # 删除工作空间记录
            cursor.execute("DELETE FROM workspaces WHERE workspace_id = ?", (workspace_id,))

            # 更新配额使用情况
            self._update_quota_usage(agent_id, size_bytes, increment=False)

            # 删除文件（如果要求）
            if not keep_files and os.path.exists(workspace_path):
                try:
                    shutil.rmtree(workspace_path)
                    logger.info(f"删除工作空间目录: {workspace_path}")
                except Exception as e:
                    logger.error(f"删除工作空间目录失败: {e}")

            conn.commit()
            logger.info(f"注销工作空间: {workspace_id}")
            return True
        except Exception as e:
            logger.error(f"注销工作空间失败: {e}")
            conn.rollback()
            return False
        finally:
            conn.close()

    def update_workspace_access(self, workspace_id: str) -> bool:
        """更新工作空间的最后访问时间。

        Args:
            workspace_id: 工作空间ID

        Returns:
            如果更新成功返回True，否则返回False
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        try:
            cursor.execute(
                "UPDATE workspaces SET last_accessed_at = ? WHERE workspace_id = ?",
                (time.time(), workspace_id),
            )
            conn.commit()
            return cursor.rowcount > 0
        except Exception as e:
            logger.error(f"更新工作空间访问时间失败: {e}")
            return False
        finally:
            conn.close()

    def get_workspace_info(self, workspace_id: str) -> WorkspaceInfo | None:
        """获取工作空间信息。

        Args:
            workspace_id: 工作空间ID

        Returns:
            工作空间信息，如果不存在则返回None
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        try:
            cursor.execute("SELECT * FROM workspaces WHERE workspace_id = ?", (workspace_id,))
            row = cursor.fetchone()

            if not row:
                return None

            # 映射列名
            columns = [desc[0] for desc in cursor.description]
            data = dict(zip(columns, row, strict=True))
            data["is_active"] = bool(data["is_active"])

            return WorkspaceInfo.from_dict(data)
        except Exception as e:
            logger.error(f"获取工作空间信息失败: {e}")
            return None
        finally:
            conn.close()

    def list_workspaces(
        self,
        agent_id: str | None = None,
        active_only: bool = True,
        limit: int = 100,
    ) -> list[WorkspaceInfo]:
        """列出工作空间。

        Args:
            agent_id: 过滤特定代理的工作空间
            active_only: 是否只列出活跃的工作空间
            limit: 返回的最大数量

        Returns:
            工作空间信息列表
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        try:
            query = "SELECT * FROM workspaces"
            params = []

            conditions = []
            if agent_id:
                conditions.append("agent_id = ?")
                params.append(agent_id)
            if active_only:
                conditions.append("is_active = 1")

            if conditions:
                query += " WHERE " + " AND ".join(conditions)

            query += " ORDER BY last_accessed_at DESC LIMIT ?"
            params.append(limit)

            cursor.execute(query, params)
            rows = cursor.fetchall()

            workspaces = []
            columns = [desc[0] for desc in cursor.description]
            for row in rows:
                data = dict(zip(columns, row, strict=True))
                data["is_active"] = bool(data["is_active"])
                workspaces.append(WorkspaceInfo.from_dict(data))

            return workspaces
        except Exception as e:
            logger.error(f"列出工作空间失败: {e}")
            return []
        finally:
            conn.close()

    def set_quota(self, agent_id: str, quota_mb: int) -> bool:
        """设置代理的配额。

        Args:
            agent_id: 代理ID
            quota_mb: 配额大小（MB）

        Returns:
            如果设置成功返回True，否则返回False
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        try:
            # 获取当前使用量
            cursor.execute("SELECT used_mb FROM quotas WHERE agent_id = ?", (agent_id,))
            row = cursor.fetchone()
            used_mb = row[0] if row else 0

            # 如果新配额小于当前使用量，拒绝
            if quota_mb < used_mb:
                logger.warning(f"新配额 {quota_mb}MB 小于当前使用量 {used_mb}MB")
                return False

            cursor.execute(
                """
                INSERT OR REPLACE INTO quotas (agent_id, quota_mb, used_mb, last_updated)
                VALUES (?, ?, ?, ?)
            """,
                (agent_id, quota_mb, used_mb, time.time()),
            )

            conn.commit()
            logger.info(f"设置代理 {agent_id} 配额为 {quota_mb}MB")
            return True
        except Exception as e:
            logger.error(f"设置配额失败: {e}")
            return False
        finally:
            conn.close()

    def get_quota_info(self, agent_id: str) -> dict[str, Any] | None:
        """获取代理的配额信息。

        Args:
            agent_id: 代理ID

        Returns:
            配额信息字典，包含配额、使用量、剩余量等
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        try:
            cursor.execute("SELECT quota_mb, used_mb FROM quotas WHERE agent_id = ?", (agent_id,))
            row = cursor.fetchone()

            if not row:
                # 使用默认配额
                quota_mb = self.default_quota_mb
                used_mb = self._calculate_agent_usage(agent_id)
            else:
                quota_mb, used_mb = row

            remaining_mb = max(0, quota_mb - used_mb)
            usage_percent = (used_mb / quota_mb * 100) if quota_mb > 0 else 0

            return {
                "agent_id": agent_id,
                "quota_mb": quota_mb,
                "used_mb": round(used_mb, 2),
                "remaining_mb": round(remaining_mb, 2),
                "usage_percent": round(usage_percent, 2),
            }
        except Exception as e:
            logger.error(f"获取配额信息失败: {e}")
            return None
        finally:
            conn.close()

    def cleanup_old_workspaces(
        self,
        max_age_hours: int = 24,
        max_total_size_mb: int | None = None,
    ) -> int:
        """清理旧的工作空间。

        Args:
            max_age_hours: 最大年龄（小时），超过此年龄的非活跃工作空间将被清理
            max_total_size_mb: 最大总大小（MB），超过此限制将清理最旧的工作空间

        Returns:
            清理的工作空间数量
        """
        cleaned = 0

        # 基于年龄清理
        if max_age_hours > 0:
            cutoff_time = time.time() - (max_age_hours * 3600)

            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            try:
                # 获取过期的工作空间
                cursor.execute(
                    """
                    SELECT workspace_id, workspace_path, agent_id, size_bytes
                    FROM workspaces
                    WHERE last_accessed_at < ? AND is_active = 0
                """,
                    (cutoff_time,),
                )

                rows = cursor.fetchall()
                for workspace_id, _workspace_path, _agent_id, _size_bytes in rows:
                    if self.unregister_workspace(workspace_id, keep_files=False):
                        cleaned += 1
                        logger.info(
                            f"清理过期工作空间: {workspace_id} (年龄超过 {max_age_hours} 小时)"
                        )
            except Exception as e:
                logger.error(f"基于年龄清理工作空间失败: {e}")
            finally:
                conn.close()

        # 基于总大小清理（如果需要）
        if max_total_size_mb:
            # 计算当前总大小
            total_size_mb = self._get_total_workspace_size_mb()

            if total_size_mb > max_total_size_mb:
                # 获取最旧的工作空间（按最后访问时间排序）
                old_workspaces = self.list_workspaces(active_only=False, limit=1000)
                old_workspaces.sort(key=lambda w: w.last_accessed_at)

                for workspace in old_workspaces:
                    if total_size_mb <= max_total_size_mb:
                        break

                    if self.unregister_workspace(workspace.workspace_id, keep_files=False):
                        cleaned += 1
                        total_size_mb -= workspace.size_bytes / (1024 * 1024)
                        logger.info(f"清理工作空间以释放空间: {workspace.workspace_id}")

        logger.info(f"清理完成: 共清理 {cleaned} 个工作空间")
        return cleaned

    def _check_quota(self, agent_id: str, workspace_path: str) -> bool:
        """检查代理是否有足够的配额。

        Args:
            agent_id: 代理ID
            workspace_path: 工作空间路径（用于计算大小）

        Returns:
            如果配额足够返回True，否则返回False
        """
        quota_info = self.get_quota_info(agent_id)
        if not quota_info:
            return True  # 无配额限制

        # 计算新工作空间的估计大小
        estimated_size_mb = self._estimate_directory_size_mb(workspace_path)

        # 检查剩余配额是否足够
        remaining_mb = quota_info["remaining_mb"]
        return remaining_mb >= estimated_size_mb

    def _update_quota_usage(self, agent_id: str, size_bytes: int, increment: bool = True):
        """更新配额使用情况。

        Args:
            agent_id: 代理ID
            size_bytes: 大小（字节）
            increment: 如果为True则增加使用量，否则减少
        """
        size_mb = size_bytes / (1024 * 1024)

        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()

                # 获取当前使用量
                cursor.execute("SELECT used_mb FROM quotas WHERE agent_id = ?", (agent_id,))
                row = cursor.fetchone()

                if row:
                    current_used = row[0]
                    new_used = current_used + (size_mb if increment else -size_mb)
                    new_used = max(0, new_used)

                    cursor.execute(
                        "UPDATE quotas SET used_mb = ?, last_updated = ? WHERE agent_id = ?",
                        (new_used, time.time(), agent_id),
                    )
                else:
                    # 创建新记录（使用默认配额）
                    new_used = size_mb if increment else 0
                    cursor.execute(
                        """
                        INSERT INTO quotas (agent_id, quota_mb, used_mb, last_updated)
                        VALUES (?, ?, ?, ?)
                        """,
                        (agent_id, self.default_quota_mb, new_used, time.time()),
                    )

                conn.commit()
        except Exception as e:
            logger.error(f"更新配额使用情况失败: {e}")

    def _calculate_workspace_size(self, workspace_path: str) -> tuple[int, int]:
        """计算工作空间的大小和文件数量。

        Args:
            workspace_path: 工作空间路径

        Returns:
            (大小字节数, 文件数量)
        """
        if not os.path.exists(workspace_path):
            return 0, 0

        total_size = 0
        file_count = 0

        for root, dirs, files in os.walk(workspace_path):
            # 跳过符号链接目录
            dirs[:] = [d for d in dirs if not os.path.islink(os.path.join(root, d))]

            for file in files:
                filepath = os.path.join(root, file)
                # 跳过符号链接文件
                if os.path.islink(filepath):
                    continue

                try:
                    total_size += os.path.getsize(filepath)
                    file_count += 1
                except Exception as e:
                    logger.warning(f"无法获取文件大小 {filepath}: {e}")

        return total_size, file_count

    def _calculate_agent_usage(self, agent_id: str) -> float:
        """计算代理的实际使用量（MB）。

        Args:
            agent_id: 代理ID

        Returns:
            使用量（MB）
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        try:
            cursor.execute(
                "SELECT SUM(size_bytes) FROM workspaces WHERE agent_id = ? AND is_active = 1",
                (agent_id,),
            )
            total_bytes = cursor.fetchone()[0] or 0
            return total_bytes / (1024 * 1024)
        except Exception as e:
            logger.error(f"计算代理使用量失败: {e}")
            return 0.0
        finally:
            conn.close()

    def _estimate_directory_size_mb(self, path: str) -> float:
        """快速估计目录大小（MB）。

        为了性能，只统计第一层文件的大小。

        Args:
            path: 目录路径

        Returns:
            估计大小（MB）
        """
        if not os.path.exists(path):
            return 0.0

        total_bytes = 0
        try:
            for entry in os.scandir(path):
                if entry.is_file(follow_symlinks=False):
                    total_bytes += entry.stat().st_size
                elif entry.is_dir(follow_symlinks=False):
                    # 粗略估计：假设子目录平均大小是父目录的1/10
                    total_bytes += 1024 * 100  # 100KB 估计值
        except Exception as e:
            logger.warning(f"估计目录大小失败 {path}: {e}")

        return total_bytes / (1024 * 1024)

    def _get_total_workspace_size_mb(self) -> float:
        """获取所有工作空间的总大小（MB）。

        Returns:
            总大小（MB）
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        try:
            cursor.execute("SELECT SUM(size_bytes) FROM workspaces WHERE is_active = 1")
            total_bytes = cursor.fetchone()[0] or 0
            return total_bytes / (1024 * 1024)
        except Exception as e:
            logger.error(f"获取总工作空间大小失败: {e}")
            return 0.0
        finally:
            conn.close()

    def validate_internal_state(self):
        """验证内部状态（BaseMembrane 要求）。"""
        # 检查数据库连接
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM workspaces")
            conn.close()
            return True
        except Exception as e:
            logger.error(f"数据库验证失败: {e}")
            return False
