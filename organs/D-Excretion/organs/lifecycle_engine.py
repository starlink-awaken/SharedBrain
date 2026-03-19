"""
---
Type: Organ
Status: Active
Layer: D-Excretion
Owner: '@Prime'
Constraint: '[!!] RESOURCE_CLEANUP'
Summary: LifecycleEngine — TTL management with expiration detection and cleanup scheduling
Tags:
- lifecycle
- ttl
- expiration
- cleanup
- excretion
Authority: organs/D-Excretion/AGENTS.md
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Lifecycle Engine ≡ Manager
# 内涵 ≝ {Lifecycle, Engine, Manager}
# 外延 ≝ {e | e ∈ D-Excretion ∧ implements(e, LifecycleEngine)}
# 功能 ⊢ {Lifecycle_Engine, Init_Engine, Validate_Manager}
# =============================================================================
import enum
import logging
import sqlite3
import threading
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from nucleus.Z_Microkernel.organs.paths import ProjectPaths
from nucleus.Z_Microkernel.utilities.sqlite_utils import managed_connection

try:
    from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
except (ModuleNotFoundError, ImportError):
    class BaseMembrane:  # type: ignore[no-redef]
        """Minimal stub used when the nucleus is not present."""
        def __init__(self, metadata_path: str = "unknown"):
            self.metadata_path = metadata_path
            self.organ_name = metadata_path.split("/")[-1].replace(".py", "")
            self.organ_id = "stub-id"
            self._status = "active"
        def initialize(self): self._status = "active"
        def shutdown(self): self._status = "inactive"
        def call(self, *a, **kw): return {}
        @property
        def status(self): return getattr(self, "_status", "inactive")
        @status.setter
        def status(self, v): self._status = v

_log = logging.getLogger(__name__)

DEFAULT_DB_PATH = ProjectPaths.get_db_path("excretion", "lifecycle.db")


class LifecycleState(enum.Enum):
    """生命周期状态枚举。"""
    ACTIVE = "active"
    EXPIRING = "expiring"
    EXPIRED = "expired"
    ARCHIVED = "archived"
    PURGED = "purged"


@dataclass
class LifecyclePolicy:
    """生命周期策略定义。"""
    name: str
    ttl_seconds: float
    grace_period_seconds: float = 0
    auto_archive: bool = False
    auto_purge: bool = True
    notify_before_expiry: float = 0  # seconds before expiry to notify
    metadata: dict[str, Any] = field(default_factory=dict)

    @property
    def expiry_grace_deadline(self) -> float:
        """计算过期加宽限期的截止时间。"""
        return self.ttl_seconds + self.grace_period_seconds


@dataclass
class LifecycleItem:
    """生命周期追踪项目。"""
    key: str
    policy_name: str
    created_at: float
    expires_at: float
    state: LifecycleState
    access_count: int = 0
    last_accessed: float | None = None
    archived_at: float | None = None
    purged_at: float | None = None
    metadata: dict[str, Any] = field(default_factory=dict)

    @property
    def remaining_ttl(self) -> float:
        """计算剩余TTL（秒）。"""
        return max(0, self.expires_at - time.time())

    @property
    def is_expired(self) -> bool:
        """检查项目是否已过期。"""
        return time.time() >= self.expires_at

    @property
    def is_past_grace(self) -> bool:
        """检查项目是否已超过宽限期。"""
        if self.last_accessed:
            return time.time() >= (self.last_accessed + 86400)  # 24 hour grace
        return self.is_expired


class LifecycleEngine(BaseMembrane):
    """生命周期引擎 - 管理TTL、过期检测和清理调度。

    为存储项目提供全生命周期管理，包括TTL追踪、过期检测、
    自动归档和清理调度功能。
    """

    def __init__(self, db_path: Path | None = None) -> None:
        super().__init__(metadata_path="organs/D-Excretion/organs/lifecycle_engine.py")
        self.db_path = db_path or DEFAULT_DB_PATH
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

        self._policies: dict[str, LifecyclePolicy] = {}
        self._lock = threading.RLock()
        self._scheduler_thread: threading.Thread | None = None
        self._stop_event = threading.Event()
        self._callbacks: dict[str, list[callable]] = {
            "on_expire": [],
            "on_archive": [],
            "on_purge": [],
        }

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        return managed_connection(conn)

    def _init_db(self) -> None:
        with self._connect() as conn:
            # 生命周期项目表
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS lifecycle_items (
                    key           TEXT PRIMARY KEY,
                    policy_name   TEXT NOT NULL,
                    created_at    REAL NOT NULL,
                    expires_at    REAL NOT NULL,
                    state         TEXT NOT NULL,
                    access_count  INTEGER DEFAULT 0,
                    last_accessed REAL,
                    archived_at   REAL,
                    purged_at     REAL,
                    metadata      TEXT DEFAULT '{}',
                    FOREIGN KEY (policy_name) REFERENCES lifecycle_policies(name)
                )
                """
            )
            # 生命周期策略表
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS lifecycle_policies (
                    name                    TEXT PRIMARY KEY,
                    ttl_seconds             REAL NOT NULL,
                    grace_period_seconds    REAL DEFAULT 0,
                    auto_archive            INTEGER DEFAULT 0,
                    auto_purge              INTEGER DEFAULT 1,
                    notify_before_expiry    REAL DEFAULT 0,
                    metadata                TEXT DEFAULT '{}'
                )
                """
            )
            # 索引
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_expires_at ON lifecycle_items(expires_at)"
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_state ON lifecycle_items(state)"
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_policy ON lifecycle_items(policy_name)"
            )
            conn.commit()

    def _invoke_callbacks(self, event: str, item: LifecycleItem) -> None:
        """调用事件回调。"""
        for callback in self._callbacks.get(event, []):
            try:
                callback(item)
            except (RuntimeError, TypeError) as e:
                _log.error("Callback error for %s on %s: %s", event, item.key, e)

    def _process_expiring_items(self) -> int:
        """处理即将过期的项目。"""
        processed = 0
        now = time.time()

        with self._connect() as conn:
            # 查找即将过期的项目（在通知窗口内）
            rows = conn.execute(
                """
                SELECT * FROM lifecycle_items
                WHERE state = 'active'
                  AND expires_at > ?
                  AND expires_at <= ?
                ORDER BY expires_at ASC
                """,
                (now, now + 3600)  # Next hour
            ).fetchall()

            for row in rows:
                item = LifecycleItem(
                    key=row["key"],
                    policy_name=row["policy_name"],
                    created_at=row["created_at"],
                    expires_at=row["expires_at"],
                    state=LifecycleState(row["state"]),
                    access_count=row["access_count"],
                    last_accessed=row["last_accessed"],
                    archived_at=row["archived_at"],
                    purged_at=row["purged_at"],
                    metadata=row["metadata"],
                )

                # 更新状态为即将过期
                conn.execute(
                    "UPDATE lifecycle_items SET state = ? WHERE key = ?",
                    (LifecycleState.EXPIRING.value, item.key)
                )
                processed += 1
                _log.debug("Marked as expiring: %s (TTL=%.1fs)", item.key, item.remaining_ttl)

            conn.commit()

        return processed

    def _process_expired_items(self) -> dict[str, int]:
        """处理已过期项目。"""
        stats = {"archived": 0, "purged": 0, "notified": 0}
        now = time.time()

        with self._connect() as conn:
            # 查找已过期项目
            rows = conn.execute(
                """
                SELECT li.*, lp.auto_archive, lp.auto_purge, lp.notify_before_expiry
                FROM lifecycle_items li
                JOIN lifecycle_policies lp ON li.policy_name = lp.name
                WHERE li.state IN ('active', 'expiring')
                  AND li.expires_at <= ?
                """,
                (now,)
            ).fetchall()

            for row in rows:
                item = LifecycleItem(
                    key=row["key"],
                    policy_name=row["policy_name"],
                    created_at=row["created_at"],
                    expires_at=row["expires_at"],
                    state=LifecycleState(row["state"]),
                    access_count=row["access_count"],
                    last_accessed=row["last_accessed"],
                    archived_at=row["archived_at"],
                    purged_at=row["purged_at"],
                    metadata=row["metadata"],
                )

                policy = self._policies.get(item.policy_name)
                if not policy:
                    # 从数据库加载策略
                    policy = self.get_policy(item.policy_name)
                    if policy:
                        self._policies[item.policy_name] = policy

                if policy:
                    # 自动归档
                    if policy.auto_archive and item.state != LifecycleState.ARCHIVED:
                        conn.execute(
                            "UPDATE lifecycle_items SET state = ?, archived_at = ? WHERE key = ?",
                            (LifecycleState.ARCHIVED.value, now, item.key)
                        )
                        stats["archived"] += 1
                        item.state = LifecycleState.ARCHIVED
                        item.archived_at = now
                        self._invoke_callbacks("on_archive", item)

                    # 自动清理
                    elif policy.auto_purge:
                        # 先检查宽限期
                        if not item.is_past_grace:
                            continue

                        conn.execute(
                            "UPDATE lifecycle_items SET state = ?, purged_at = ? WHERE key = ?",
                            (LifecycleState.PURGED.value, now, item.key)
                        )
                        stats["purged"] += 1
                        item.state = LifecycleState.PURGED
                        item.purged_at = now
                        self._invoke_callbacks("on_purge", item)
                    else:
                        # 仅标记为过期
                        conn.execute(
                            "UPDATE lifecycle_items SET state = ? WHERE key = ?",
                            (LifecycleState.EXPIRED.value, item.key)
                        )
                        item.state = LifecycleState.EXPIRED
                        self._invoke_callbacks("on_expire", item)

            conn.commit()

        return stats

    def _scheduler_worker(self) -> None:
        """调度器工作线程。"""
        while not self._stop_event.is_set():
            try:
                # 处理即将过期的项目
                expiring = self._process_expiring_items()
                if expiring > 0:
                    _log.info("Processed %d expiring items", expiring)

                # 处理已过期的项目
                expired_stats = self._process_expired_items()
                if any(expired_stats.values()):
                    _log.info(
                        "Expired items: archived=%d purged=%d notified=%d",
                        expired_stats["archived"],
                        expired_stats["purged"],
                        expired_stats["notified"]
                    )

                # 等待下一次检查
                self._stop_event.wait(timeout=60.0)  # Check every minute

            except (sqlite3.Error, KeyError, AttributeError) as e:
                _log.error("Scheduler worker error: %s", e)
                self._stop_event.wait(timeout=5.0)

    # ------------------------------------------------------------------
    # Public API - Policy Management
    # ------------------------------------------------------------------

    def register_policy(self, policy: LifecyclePolicy) -> None:
        """注册生命周期策略。"""
        with self._lock:
            self._policies[policy.name] = policy
            with self._connect() as conn:
                conn.execute(
                    """
                    INSERT OR REPLACE INTO lifecycle_policies
                        (name, ttl_seconds, grace_period_seconds, auto_archive,
                         auto_purge, notify_before_expiry, metadata)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        policy.name,
                        policy.ttl_seconds,
                        policy.grace_period_seconds,
                        1 if policy.auto_archive else 0,
                        1 if policy.auto_purge else 0,
                        policy.notify_before_expiry,
                        policy.metadata,
                    )
                )
                conn.commit()
        _log.info("Registered lifecycle policy: %s (TTL=%.1fs)", policy.name, policy.ttl_seconds)

    def get_policy(self, name: str) -> LifecyclePolicy | None:
        """获取策略定义。"""
        with self._lock:
            if name in self._policies:
                return self._policies[name]

        # 从数据库加载
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM lifecycle_policies WHERE name = ?", (name,)
            ).fetchone()
        if row:
            policy = LifecyclePolicy(
                name=row["name"],
                ttl_seconds=row["ttl_seconds"],
                grace_period_seconds=row["grace_period_seconds"],
                auto_archive=bool(row["auto_archive"]),
                auto_purge=bool(row["auto_purge"]),
                notify_before_expiry=row["notify_before_expiry"],
                metadata=row["metadata"],
            )
            with self._lock:
                self._policies[name] = policy
            return policy
        return None

    def list_policies(self) -> list[LifecyclePolicy]:
        """列出所有策略。"""
        with self._connect() as conn:
            rows = conn.execute("SELECT * FROM lifecycle_policies").fetchall()
        return [
            LifecyclePolicy(
                name=row["name"],
                ttl_seconds=row["ttl_seconds"],
                grace_period_seconds=row["grace_period_seconds"],
                auto_archive=bool(row["auto_archive"]),
                auto_purge=bool(row["auto_purge"]),
                notify_before_expiry=row["notify_before_expiry"],
                metadata=row["metadata"],
            )
            for row in rows
        ]

    def remove_policy(self, name: str) -> bool:
        """删除策略。"""
        with self._connect() as conn:
            cursor = conn.execute(
                "DELETE FROM lifecycle_policies WHERE name = ?", (name,)
            )
            conn.commit()
        removed = cursor.rowcount > 0
        if removed:
            with self._lock:
                self._policies.pop(name, None)
            _log.info("Removed lifecycle policy: %s", name)
        return removed

    # ------------------------------------------------------------------
    # Public API - Item Management
    # ------------------------------------------------------------------

    def register_item(
        self,
        key: str,
        policy_name: str,
        metadata: dict[str, Any] | None = None,
    ) -> bool:
        """为项目注册生命周期追踪。"""
        policy = self.get_policy(policy_name)
        if not policy:
            _log.warning("Policy not found: %s", policy_name)
            return False

        now = time.time()
        with self._connect() as conn:
            try:
                conn.execute(
                    """
                    INSERT INTO lifecycle_items
                        (key, policy_name, created_at, expires_at, state, metadata)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        key,
                        policy_name,
                        now,
                        now + policy.ttl_seconds,
                        LifecycleState.ACTIVE.value,
                        metadata or {},
                    )
                )
                conn.commit()
                _log.debug("Registered item %s with policy %s", key, policy_name)
                return True
            except sqlite3.IntegrityError:
                _log.warning("Item already registered: %s", key)
                return False

    def unregister_item(self, key: str) -> bool:
        """取消项目追踪。"""
        with self._connect() as conn:
            cursor = conn.execute(
                "DELETE FROM lifecycle_items WHERE key = ?", (key,)
            )
            conn.commit()
        return cursor.rowcount > 0

    def get_item(self, key: str) -> LifecycleItem | None:
        """获取项目生命周期信息。"""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM lifecycle_items WHERE key = ?", (key,)
            ).fetchone()
        if row:
            return LifecycleItem(
                key=row["key"],
                policy_name=row["policy_name"],
                created_at=row["created_at"],
                expires_at=row["expires_at"],
                state=LifecycleState(row["state"]),
                access_count=row["access_count"],
                last_accessed=row["last_accessed"],
                archived_at=row["archived_at"],
                purged_at=row["purged_at"],
                metadata=row["metadata"],
            )
        return None

    def update_access(self, key: str) -> None:
        """更新项目访问时间。"""
        now = time.time()
        with self._connect() as conn:
            conn.execute(
                "UPDATE lifecycle_items SET last_accessed = ?, access_count = access_count + 1 WHERE key = ?",
                (now, key)
            )
            conn.commit()

    def extend_ttl(self, key: str, additional_seconds: float) -> bool:
        """延长项目TTL。"""
        with self._connect() as conn:
            cursor = conn.execute(
                "UPDATE lifecycle_items SET expires_at = expires_at + ? WHERE key = ?",
                (additional_seconds, key)
            )
            conn.commit()
        return cursor.rowcount > 0

    # ------------------------------------------------------------------
    # Public API - Query & Cleanup
    # ------------------------------------------------------------------

    def find_expiring(self, within_seconds: float = 3600) -> list[LifecycleItem]:
        """查找即将过期的项目。"""
        now = time.time()
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT * FROM lifecycle_items
                WHERE state IN ('active', 'expiring')
                  AND expires_at > ?
                  AND expires_at <= ?
                ORDER BY expires_at ASC
                """,
                (now, now + within_seconds)
            ).fetchall()
        return [
            LifecycleItem(
                key=r["key"],
                policy_name=r["policy_name"],
                created_at=r["created_at"],
                expires_at=r["expires_at"],
                state=LifecycleState(r["state"]),
                access_count=r["access_count"],
                last_accessed=r["last_accessed"],
                archived_at=r["archived_at"],
                purged_at=r["purged_at"],
                metadata=r["metadata"],
            )
            for r in rows
        ]

    def find_expired(self, include_purged: bool = False) -> list[LifecycleItem]:
        """查找已过期项目。"""
        states = ["expired", "archived"]
        if include_purged:
            states.append("purged")

        with self._connect() as conn:
            placeholders = ",".join("?" * len(states))
            rows = conn.execute(
                f"SELECT * FROM lifecycle_items WHERE state IN ({placeholders})",
                states
            ).fetchall()
        return [
            LifecycleItem(
                key=r["key"],
                policy_name=r["policy_name"],
                created_at=r["created_at"],
                expires_at=r["expires_at"],
                state=LifecycleState(r["state"]),
                access_count=r["access_count"],
                last_accessed=r["last_accessed"],
                archived_at=r["archived_at"],
                purged_at=r["purged_at"],
                metadata=r["metadata"],
            )
            for r in rows
        ]

    def cleanup_purged(self, older_than_days: int = 7) -> int:
        """清理旧的已清理项目记录。"""
        cutoff = time.time() - (older_than_days * 86400)
        with self._connect() as conn:
            cursor = conn.execute(
                "DELETE FROM lifecycle_items WHERE state = 'purged' AND purged_at < ?",
                (cutoff,)
            )
            conn.commit()
        _log.info("Cleaned up %d purged item records", cursor.rowcount)
        return cursor.rowcount

    # ------------------------------------------------------------------
    # Public API - Scheduling
    # ------------------------------------------------------------------

    def start_scheduler(self) -> None:
        """启动后台调度器。"""
        if self._scheduler_thread and self._scheduler_thread.is_alive():
            _log.warning("Scheduler already running")
            return

        self._stop_event.clear()
        self._scheduler_thread = threading.Thread(
            target=self._scheduler_worker,
            daemon=True,
            name="LifecycleEngine-scheduler"
        )
        self._scheduler_thread.start()
        self.status = "active"
        _log.info("Lifecycle scheduler started")

    def stop_scheduler(self) -> None:
        """停止后台调度器。"""
        if self._scheduler_thread and self._scheduler_thread.is_alive():
            self._stop_event.set()
            self._scheduler_thread.join(timeout=5)
        self.status = "inactive"
        _log.info("Lifecycle scheduler stopped")

    def register_callback(self, event: str, callback: callable) -> None:
        """注册事件回调函数。"""
        if event in self._callbacks:
            self._callbacks[event].append(callback)
        else:
            _log.warning("Unknown event: %s", event)

    def get_statistics(self) -> dict[str, Any]:
        """获取引擎统计信息。"""
        with self._connect() as conn:
            total = conn.execute("SELECT COUNT(*) FROM lifecycle_items").fetchone()[0]
            by_state = conn.execute(
                "SELECT state, COUNT(*) FROM lifecycle_items GROUP BY state"
            ).fetchall()

        return {
            "total_items": total,
            "by_state": {row[0]: row[1] for row in by_state},
            "scheduler_running": self._scheduler_thread and self._scheduler_thread.is_alive(),
            "registered_policies": len(self._policies),
        }

    def validate_internal_state(self) -> bool:
        """验证内部状态。"""
        return self.db_path.exists()
