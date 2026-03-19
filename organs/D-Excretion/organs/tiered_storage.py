"""
---
Type: Organ
Status: Active
Layer: D-Excretion
Owner: '@Prime'
Constraint: '[!!] RESOURCE_CLEANUP'
Summary: TieredStorage — hot/warm/cold data tiering with automatic migration
Tags:
- storage
- tiering
- cache
- excretion
Authority: organs/D-Excretion/AGENTS.md
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Tiered Storage ≡ Manager
# 内涵 ≝ {Tiered, Storage, Manager}
# 外延 ≝ {e | e ∈ D-Excretion ∧ implements(e, TieredStorage)}
# 功能 ⊢ {Tiered_Storage, Init_Storage, Validate_Manager}
# =============================================================================
import enum
import hashlib
import json
import logging
import pickle
import sqlite3
import threading
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from nucleus.Z_Microkernel.utilities.sqlite_utils import managed_connection
from nucleus.Z_Microkernel.organs.paths import ProjectPaths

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

DEFAULT_DB_PATH = ProjectPaths.get_db_path("excretion", "tiered_storage.db")
DEFAULT_ARCHIVE_ROOT = ProjectPaths.DATA / "cold_storage"


class StorageTier(enum.Enum):
    """存储层级枚举。"""
    HOT = "hot"       # 内存缓存 - 最快访问
    WARM = "warm"     # 索引数据库 - 中等速度
    COLD = "cold"     # 归档文件 - 最慢访问


@dataclass
class StorageItem:
    """存储项目元数据。"""
    key: str
    tier: StorageTier
    size_bytes: int
    created_at: float
    accessed_at: float
    access_count: int
    ttl_seconds: float | None = None
    checksum: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)

    @property
    def is_expired(self) -> bool:
        """检查项目是否已过期。"""
        if self.ttl_seconds is None:
            return False
        return (time.time() - self.created_at) > self.ttl_seconds

    @property
    def age_seconds(self) -> float:
        """获取项目年龄（秒）。"""
        return time.time() - self.created_at

    @property
    def access_age_seconds(self) -> float:
        """获取距最后访问的秒数。"""
        return time.time() - self.accessed_at


class Backend(ABC):
    """存储后端抽象基类。"""

    @abstractmethod
    def put(self, key: str, value: bytes) -> None:
        """存储值。"""
        pass

    @abstractmethod
    def get(self, key: str) -> bytes | None:
        """检索值。"""
        pass

    @abstractmethod
    def delete(self, key: str) -> bool:
        """删除值。"""
        pass

    @abstractmethod
    def exists(self, key: str) -> bool:
        """检查键是否存在。"""
        pass


class InMemoryBackend(Backend):
    """热数据内存后端 - LRU缓存。"""

    def __init__(self, max_size_mb: int = 256) -> None:
        self._max_bytes = max_size_mb * 1024 * 1024
        self._store: dict[str, bytes] = {}
        self._access_order: dict[str, float] = {}
        self._size_bytes = 0
        self._lock = threading.RLock()

    def put(self, key: str, value: bytes) -> None:
        with self._lock:
            # 驱逐旧数据以腾出空间
            while self._size_bytes + len(value) > self._max_bytes and self._store:
                oldest = min(self._access_order, key=self._access_order.get)
                removed = self._store.pop(oldest)
                self._access_order.pop(oldest)
                self._size_bytes -= len(removed)
                _log.debug("Evicted from HOT tier: %s", oldest)

            self._store[key] = value
            self._access_order[key] = time.time()
            self._size_bytes += len(value)

    def get(self, key: str) -> bytes | None:
        with self._lock:
            if key in self._store:
                self._access_order[key] = time.time()
                return self._store[key]
        return None

    def delete(self, key: str) -> bool:
        with self._lock:
            if key in self._store:
                value = self._store.pop(key)
                self._access_order.pop(key)
                self._size_bytes -= len(value)
                return True
        return False

    def exists(self, key: str) -> bool:
        with self._lock:
            return key in self._store

    def get_stats(self) -> dict[str, Any]:
        with self._lock:
            return {
                "item_count": len(self._store),
                "size_bytes": self._size_bytes,
                "max_bytes": self._max_bytes,
                "utilization": self._size_bytes / self._max_bytes if self._max_bytes else 0,
            }


class IndexedBackend(Backend):
    """温数据索引后端 - SQLite。"""

    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        return managed_connection(conn)

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS warm_storage (
                    key       TEXT PRIMARY KEY,
                    value     BLOB NOT NULL,
                    created   REAL NOT NULL,
                    accessed  REAL NOT NULL,
                    size      INTEGER NOT NULL
                )
                """
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_accessed ON warm_storage(accessed)"
            )
            conn.commit()

    def put(self, key: str, value: bytes) -> None:
        now = time.time()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO warm_storage (key, value, created, accessed, size)
                VALUES (?, ?, ?, ?, ?)
                """,
                (key, value, now, now, len(value))
            )
            conn.commit()

    def get(self, key: str) -> bytes | None:
        now = time.time()
        with self._connect() as conn:
            row = conn.execute(
                "SELECT value FROM warm_storage WHERE key = ?", (key,)
            ).fetchone()
            if row:
                # 更新访问时间
                conn.execute(
                    "UPDATE warm_storage SET accessed = ? WHERE key = ?",
                    (now, key)
                )
                conn.commit()
                return row["value"]
        return None

    def delete(self, key: str) -> bool:
        with self._connect() as conn:
            cursor = conn.execute(
                "DELETE FROM warm_storage WHERE key = ?", (key,)
            )
            conn.commit()
            return cursor.rowcount > 0

    def exists(self, key: str) -> bool:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT 1 FROM warm_storage WHERE key = ?", (key,)
            ).fetchone()
            return row is not None


class ArchiveBackend(Backend):
    """冷数据归档后端 - 文件系统。"""

    def __init__(self, root: Path) -> None:
        self.root = root
        self.root.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()

    def _get_path(self, key: str) -> Path:
        # 使用哈希分层目录避免单目录文件过多
        hash_digest = hashlib.sha256(key.encode()).hexdigest()
        subdir = self.root / hash_digest[:2] / hash_digest[2:4]
        subdir.mkdir(parents=True, exist_ok=True)
        return subdir / f"{hash_digest[4:]}.dat"

    def put(self, key: str, value: bytes) -> None:
        path = self._get_path(key)
        with self._lock:
            # 存储数据和元数据
            metadata = {
                "key": key,
                "created": time.time(),
                "size": len(value),
                "checksum": hashlib.sha256(value).hexdigest(),
            }
            meta_path = path.with_suffix(".meta")
            with open(path, "wb") as f:
                f.write(value)
            with open(meta_path, "w") as f:
                json.dump(metadata, f)

    def get(self, key: str) -> bytes | None:
        path = self._get_path(key)
        with self._lock:
            if path.exists():
                with open(path, "rb") as f:
                    return f.read()
        return None

    def delete(self, key: str) -> bool:
        path = self._get_path(key)
        meta_path = path.with_suffix(".meta")
        with self._lock:
            deleted = False
            if path.exists():
                path.unlink()
                deleted = True
            if meta_path.exists():
                meta_path.unlink()
            return deleted

    def exists(self, key: str) -> bool:
        return self._get_path(key).exists()


class TieredStorage(BaseMembrane):
    """分层存储管理器 - 热温冷数据自动迁移。

    热数据(HOT)存储在内存中提供最快访问，
    温数据(WARM)存储在SQLite索引中提供中等速度，
    冷数据(COLD)归档到文件系统。
    """

    def __init__(
        self,
        db_path: Path | None = None,
        archive_root: Path | None = None,
        hot_cache_mb: int = 256,
    ) -> None:
        super().__init__(metadata_path="organs/D-Excretion/organs/tiered_storage.py")
        self.db_path = db_path or DEFAULT_DB_PATH
        self.archive_root = archive_root or DEFAULT_ARCHIVE_ROOT

        # 初始化各层后端
        self._hot = InMemoryBackend(max_size_mb=hot_cache_mb)
        self._warm = IndexedBackend(self.db_path)
        self._cold = ArchiveBackend(self.archive_root)

        # 迁移策略
        self._hot_max_age = 300  # 5分钟未访问降级到温
        self._warm_max_age = 86400  # 1天未访问降级到冷
        self._cold_promote_threshold = 10  # 冷数据访问10次升级到热

        self._init_metadata_db()

    def _init_metadata_db(self) -> None:
        """初始化元数据数据库。"""
        meta_path = self.db_path.parent / "tiered_metadata.db"
        conn = sqlite3.connect(str(meta_path))
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS storage_metadata (
                key          TEXT PRIMARY KEY,
                tier         TEXT NOT NULL,
                size_bytes   INTEGER NOT NULL,
                created_at   REAL NOT NULL,
                accessed_at  REAL NOT NULL,
                access_count INTEGER DEFAULT 0,
                ttl_seconds  REAL,
                checksum     TEXT,
                metadata     TEXT DEFAULT '{}'
            )
            """
        )
        conn.commit()
        conn.close()

    def _get_metadata(self, key: str) -> StorageItem | None:
        """从元数据数据库获取项目信息。"""
        meta_path = self.db_path.parent / "tiered_metadata.db"
        try:
            conn = sqlite3.connect(str(meta_path))
            conn.row_factory = sqlite3.Row
            row = conn.execute(
                "SELECT * FROM storage_metadata WHERE key = ?", (key,)
            ).fetchone()
            conn.close()
            if row:
                return StorageItem(
                    key=row["key"],
                    tier=StorageTier(row["tier"]),
                    size_bytes=row["size_bytes"],
                    created_at=row["created_at"],
                    accessed_at=row["accessed_at"],
                    access_count=row["access_count"],
                    ttl_seconds=row["ttl_seconds"],
                    checksum=row["checksum"],
                    metadata=json.loads(row["metadata"]) if row["metadata"] else {},
                )
        except (sqlite3.Error, KeyError, AttributeError):
            pass
        return None

    def _save_metadata(self, item: StorageItem) -> None:
        """保存项目元数据。"""
        meta_path = self.db_path.parent / "tiered_metadata.db"
        conn = sqlite3.connect(str(meta_path))
        conn.execute(
            """
            INSERT OR REPLACE INTO storage_metadata
                (key, tier, size_bytes, created_at, accessed_at, access_count,
                 ttl_seconds, checksum, metadata)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                item.key,
                item.tier.value,
                item.size_bytes,
                item.created_at,
                item.accessed_at,
                item.access_count,
                item.ttl_seconds,
                item.checksum,
                json.dumps(item.metadata),
            )
        )
        conn.commit()
        conn.close()

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def put(self, key: str, value: Any, ttl: float | None = None, metadata: dict | None = None) -> StorageTier:
        """存储值，自动放置到热层。"""
        serialized = pickle.dumps(value)
        checksum = hashlib.sha256(serialized).hexdigest()
        now = time.time()

        item = StorageItem(
            key=key,
            tier=StorageTier.HOT,
            size_bytes=len(serialized),
            created_at=now,
            accessed_at=now,
            access_count=0,
            ttl_seconds=ttl,
            checksum=checksum,
            metadata=metadata or {},
        )

        # 存储到热层
        self._hot.put(key, serialized)
        self._save_metadata(item)
        _log.debug("Stored %s in HOT tier (size=%d bytes)", key, len(serialized))

        return StorageTier.HOT

    def get(self, key: str) -> Any | None:
        """从任意层检索值。"""
        metadata = self._get_metadata(key)
        if metadata is None:
            return None

        # 检查过期
        if metadata.is_expired:
            self.delete(key)
            return None

        # 更新访问统计
        metadata.accessed_at = time.time()
        metadata.access_count += 1

        # 从对应层获取
        value_bytes = None
        if metadata.tier == StorageTier.HOT:
            value_bytes = self._hot.get(key)
        elif metadata.tier == StorageTier.WARM:
            value_bytes = self._warm.get(key)
            # 访问温数据可能触发升级
            if metadata.access_count >= self._cold_promote_threshold:
                self._promote_to_hot(key, value_bytes, metadata)
                metadata.tier = StorageTier.HOT
        elif metadata.tier == StorageTier.COLD:
            value_bytes = self._cold.get(key)
            # 访问冷数据升级到温层
            self._promote_to_warm(key, value_bytes, metadata)
            metadata.tier = StorageTier.WARM

        self._save_metadata(metadata)

        if value_bytes:
            try:
                return pickle.loads(value_bytes)
            except (pickle.PickleError, EOFError):
                _log.error("Failed to deserialize %s", key)
                self.delete(key)
        return None

    def delete(self, key: str) -> bool:
        """从所有层删除值。"""
        deleted = False
        metadata = self._get_metadata(key)

        if metadata:
            if metadata.tier == StorageTier.HOT:
                deleted = self._hot.delete(key)
            elif metadata.tier == StorageTier.WARM:
                deleted = self._warm.delete(key)
            elif metadata.tier == StorageTier.COLD:
                deleted = self._cold.delete(key)

            # 清理元数据
            meta_path = self.db_path.parent / "tiered_metadata.db"
            conn = sqlite3.connect(str(meta_path))
            conn.execute("DELETE FROM storage_metadata WHERE key = ?", (key,))
            conn.commit()
            conn.close()

        return deleted

    def _promote_to_warm(self, key: str, value: bytes, metadata: StorageItem) -> None:
        """将冷数据提升到温层。"""
        self._warm.put(key, value)
        metadata.tier = StorageTier.WARM
        _log.debug("Promoted %s from COLD to WARM", key)

    def _promote_to_hot(self, key: str, value: bytes, metadata: StorageItem) -> None:
        """将温数据提升到热层。"""
        self._hot.put(key, value)
        metadata.tier = StorageTier.HOT
        _log.debug("Promoted %s from WARM to HOT", key)

    def _demote_to_warm(self, key: str, value: bytes, metadata: StorageItem) -> None:
        """将热数据降级到温层。"""
        self._hot.delete(key)
        self._warm.put(key, value)
        metadata.tier = StorageTier.WARM
        _log.debug("Demoted %s from HOT to WARM", key)

    def _demote_to_cold(self, key: str, value: bytes, metadata: StorageItem) -> None:
        """将温数据降级到冷层。"""
        self._warm.delete(key)
        self._cold.put(key, value)
        metadata.tier = StorageTier.COLD
        _log.debug("Demoted %s from WARM to COLD", key)

    def migrate_tiers(self) -> dict[str, int]:
        """执行分层迁移策略。返回迁移计数。"""
        migrations = {"hot_to_warm": 0, "warm_to_cold": 0, "cold_to_warm": 0, "warm_to_hot": 0}
        meta_path = self.db_path.parent / "tiered_metadata.db"

        try:
            conn = sqlite3.connect(str(meta_path))
            conn.row_factory = sqlite3.Row
            rows = conn.execute("SELECT * FROM storage_metadata").fetchall()

            for row in rows:
                item = StorageItem(
                    key=row["key"],
                    tier=StorageTier(row["tier"]),
                    size_bytes=row["size_bytes"],
                    created_at=row["created_at"],
                    accessed_at=row["accessed_at"],
                    access_count=row["access_count"],
                    ttl_seconds=row["ttl_seconds"],
                    checksum=row["checksum"],
                    metadata=json.loads(row["metadata"]) if row["metadata"] else {},
                )

                # 删除过期项目
                if item.is_expired:
                    self.delete(item.key)
                    continue

                # 热层降级检查
                if item.tier == StorageTier.HOT:
                    if item.access_age_seconds > self._hot_max_age:
                        value_bytes = self._hot.get(item.key)
                        if value_bytes:
                            self._demote_to_warm(item.key, value_bytes, item)
                            self._save_metadata(item)
                            migrations["hot_to_warm"] += 1

                # 温层双向迁移检查
                elif item.tier == StorageTier.WARM:
                    if item.access_age_seconds > self._warm_max_age:
                        value_bytes = self._warm.get(item.key)
                        if value_bytes:
                            self._demote_to_cold(item.key, value_bytes, item)
                            self._save_metadata(item)
                            migrations["warm_to_cold"] += 1
                    elif item.access_count >= self._cold_promote_threshold:
                        value_bytes = self._warm.get(item.key)
                        if value_bytes:
                            self._promote_to_hot(item.key, value_bytes, item)
                            self._save_metadata(item)
                            migrations["warm_to_hot"] += 1

            conn.close()
        except (sqlite3.Error, KeyError, AttributeError) as e:
            _log.error("Migration error: %s", e)

        return migrations

    def get_tier_stats(self) -> dict[str, dict[str, Any]]:
        """获取各层统计信息。"""
        return {
            "hot": self._hot.get_stats(),
            "warm": {"item_count": 0, "size_bytes": 0},
            "cold": {"item_count": 0, "size_bytes": 0},
        }

    def validate_internal_state(self) -> bool:
        """验证内部状态。"""
        return self.db_path.exists() and self.archive_root.exists()
