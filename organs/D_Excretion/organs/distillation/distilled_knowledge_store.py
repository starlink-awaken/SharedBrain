from __future__ import annotations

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
# Distilled Knowledge Store ≡ Module
# 内涵 ≝ {Distilled, Knowledge, Store}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, DistilledKnowledgeStore)}
# 功能 ⊢ {Distilled_Knowledge, Knowledge_Store, Store_Init}
# =============================================================================

# ---
# domain: D-Excretion
# layer: organ
# status: active
# ---
"""
DistilledKnowledgeStore - 蒸馏知识存储

功能:
1. 定义蒸馏知识的 Schema
2. 持久化蒸馏结果
3. 提供查询接口
4. 支持知识回流到 D-Memory
"""


import hashlib
import json
import logging
import time
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from sqlite3 import Connection, IntegrityError
from threading import Lock
from typing import Any

from nucleus.Z_Microkernel.facades import get_path_resolver

_log = logging.getLogger(__name__)


class DistillationReason(Enum):
    """蒸馏原因"""
    TTL_EXPIRED = "ttl_expired"
    TTL_EXPIRED_LOW_WEIGHT = "ttl_expired_low_weight"
    LRU_EVICTED = "lru_evicted"
    MANUAL_FORGOTTEN = "manual_forgotten"
    CONSOLIDATION = "consolidation"


class KnowledgeQuality(Enum):
    """知识质量等级"""
    HIGH = "high"      # 高价值，直接回流
    MEDIUM = "medium"  # 中价值，可选回流
    LOW = "low"        # 低价值，仅归档
    UNKNOWN = "unknown"


@dataclass
class DistilledPattern:
    """蒸馏模式"""
    pattern_id: str
    source_key: str
    source_memory_type: str
    distillation_reason: DistillationReason
    importance: float
    content_hash: str
    preview: str
    full_content: str | None = None
    tags: list[str] = field(default_factory=list)
    quality: KnowledgeQuality = KnowledgeQuality.UNKNOWN
    distilled_at: float = field(default_factory=time.time)
    refed_back: bool = False
    refed_back_at: float | None = None


class DistilledKnowledgeStore:
    """蒸馏知识存储"""

    _instance: DistilledKnowledgeStore | None = None
    _lock: Lock = Lock()

    def __new__(cls, db_path: Path | None = None) -> DistilledKnowledgeStore:
        with cls._lock:
            if cls._instance is None:
                cls._instance = super().__new__(cls)
                cls._instance._init(db_path)
            return cls._instance

    def _init(self, db_path: Path | None = None) -> None:
        if hasattr(self, "_initialized"):
            return

        self._initialized = True
        self._db_path = db_path or self._get_default_db_path()
        self._db_path.parent.mkdir(parents=True, exist_ok=True)
        self._conn_lock = Lock()
        self._shared_conn: Connection | None = None

        self._init_schema()
        _log.info("[DistilledKnowledgeStore] Initialized at %s", self._db_path)

    def _get_default_db_path(self) -> Path:
        """获取默认数据库路径"""
        resolver = get_path_resolver()
        return Path(resolver.resolve_db("excretion", "distilled_knowledge.db"))

    def _get_connection(self) -> Connection:
        """获取数据库连接（复用共享连接）"""
        import sqlite3
        if self._shared_conn is None:
            self._shared_conn = sqlite3.connect(str(self._db_path), check_same_thread=False)
        return self._shared_conn

    def _init_schema(self) -> None:
        """初始化数据库 Schema"""
        with self._conn_lock:
            with self._get_connection() as conn:
                cursor = conn.cursor()

                # 蒸馏模式表
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS distilled_patterns (
                        pattern_id TEXT PRIMARY KEY,
                        source_key TEXT NOT NULL,
                        source_memory_type TEXT NOT NULL,
                        distillation_reason TEXT NOT NULL,
                        importance REAL NOT NULL,
                        content_hash TEXT NOT NULL,
                        preview TEXT NOT NULL,
                        full_content TEXT,
                        tags TEXT,
                        quality TEXT DEFAULT 'unknown',
                        distilled_at REAL NOT NULL,
                        refed_back INTEGER DEFAULT 0,
                        refed_back_at REAL,
                        created_at REAL DEFAULT (strftime('%s', 'now')),
                        updated_at REAL DEFAULT (strftime('%s', 'now'))
                    )
                """)

                # 索引
                cursor.execute("""
                    CREATE INDEX IF NOT EXISTS idx_distilled_source_key
                    ON distilled_patterns(source_key)
                """)
                cursor.execute("""
                    CREATE INDEX IF NOT EXISTS idx_distilled_importance
                    ON distilled_patterns(importance DESC)
                """)
                cursor.execute("""
                    CREATE INDEX IF NOT EXISTS idx_distilled_quality
                    ON distilled_patterns(quality)
                """)
                cursor.execute("""
                    CREATE INDEX IF NOT EXISTS idx_distilled_at
                    ON distilled_patterns(distilled_at DESC)
                """)

                # 回流记录表
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS refback_log (
                        log_id INTEGER PRIMARY KEY AUTOINCREMENT,
                        pattern_id TEXT NOT NULL,
                        refed_to_memory_type TEXT,
                        refed_at REAL NOT NULL,
                        success INTEGER NOT NULL,
                        error_message TEXT,
                        FOREIGN KEY (pattern_id) REFERENCES distilled_patterns(pattern_id)
                    )
                """)

                conn.commit()

    # ── 存储操作 ─────────────────────────────────────────────────────

    def store_pattern(self, pattern: DistilledPattern) -> bool:
        """存储蒸馏模式"""
        if not pattern.pattern_id:
            pattern.pattern_id = self._generate_pattern_id(
                pattern.source_key,
                pattern.distilled_at,
            )

        with self._conn_lock:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                try:
                    cursor.execute("""
                        INSERT OR REPLACE INTO distilled_patterns (
                            pattern_id, source_key, source_memory_type,
                            distillation_reason, importance, content_hash,
                            preview, full_content, tags, quality,
                            distilled_at, refed_back, refed_back_at
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        pattern.pattern_id,
                        pattern.source_key,
                        pattern.source_memory_type,
                        pattern.distillation_reason.value,
                        pattern.importance,
                        pattern.content_hash,
                        pattern.preview,
                        pattern.full_content,
                        json.dumps(pattern.tags) if pattern.tags else None,
                        pattern.quality.value,
                        pattern.distilled_at,
                        1 if pattern.refed_back else 0,
                        pattern.refed_back_at,
                    ))
                    conn.commit()
                    _log.debug(
                        "[DistilledKnowledgeStore] Stored pattern: %s",
                        pattern.pattern_id,
                    )
                    return True
                except IntegrityError as e:
                    _log.error(
                        "[DistilledKnowledgeStore] Failed to store pattern: %s",
                        e,
                    )
                    return False

    def _generate_pattern_id(self, source_key: str, distilled_at: float) -> str:
        """生成模式 ID"""
        content = f"{source_key}:{distilled_at:.6f}"
        return f"dp-{hashlib.sha256(content.encode()).hexdigest()[:16]}"

    # ── 查询接口 ─────────────────────────────────────────────────────

    def get_pattern(self, pattern_id: str) -> DistilledPattern | None:
        """获取单个模式"""
        with self._conn_lock:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT pattern_id, source_key, source_memory_type,
                           distillation_reason, importance, content_hash,
                           preview, full_content, tags, quality,
                           distilled_at, refed_back, refed_back_at
                    FROM distilled_patterns
                    WHERE pattern_id = ?
                """, (pattern_id,))
                row = cursor.fetchone()
                if row:
                    return self._row_to_pattern(row)
                return None

    def get_patterns_by_quality(
        self,
        quality: KnowledgeQuality,
        limit: int = 100,
    ) -> list[DistilledPattern]:
        """按质量等级获取模式"""
        with self._conn_lock:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT pattern_id, source_key, source_memory_type,
                           distillation_reason, importance, content_hash,
                           preview, full_content, tags, quality,
                           distilled_at, refed_back, refed_back_at
                    FROM distilled_patterns
                    WHERE quality = ?
                    ORDER BY importance DESC
                    LIMIT ?
                """, (quality.value, limit))
                return [self._row_to_pattern(row) for row in cursor.fetchall()]

    def get_recent_patterns(
        self,
        since_seconds: float = 3600,
        limit: int = 100,
    ) -> list[DistilledPattern]:
        """获取最近的模式"""
        cutoff = time.time() - since_seconds
        with self._conn_lock:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT pattern_id, source_key, source_memory_type,
                           distillation_reason, importance, content_hash,
                           preview, full_content, tags, quality,
                           distilled_at, refed_back, refed_back_at
                    FROM distilled_patterns
                    WHERE distilled_at >= ?
                    ORDER BY distilled_at DESC
                    LIMIT ?
                """, (cutoff, limit))
                return [self._row_to_pattern(row) for row in cursor.fetchall()]

    def _row_to_pattern(self, row: tuple) -> DistilledPattern:
        """将数据库行转换为模式对象"""
        return DistilledPattern(
            pattern_id=row[0],
            source_key=row[1],
            source_memory_type=row[2],
            distillation_reason=DistillationReason(row[3]),
            importance=row[4],
            content_hash=row[5],
            preview=row[6],
            full_content=row[7],
            tags=json.loads(row[8]) if row[8] else [],
            quality=KnowledgeQuality(row[9]),
            distilled_at=row[10],
            refed_back=bool(row[11]),
            refed_back_at=row[12],
        )

    # ── 知识回流 ─────────────────────────────────────────────────────

    def mark_refed_back(
        self,
        pattern_id: str,
        success: bool,
        error_message: str | None = None,
    ) -> bool:
        """标记模式已回流"""
        with self._conn_lock:
            with self._get_connection() as conn:
                cursor = conn.cursor()

                # 更新模式记录
                now = time.time()
                cursor.execute("""
                    UPDATE distilled_patterns
                    SET refed_back = 1, refed_back_at = ?, updated_at = ?
                    WHERE pattern_id = ?
                """, (now if success else None, now, pattern_id))

                # 记录回流日志
                cursor.execute("""
                    INSERT INTO refback_log (
                        pattern_id, refed_at, success, error_message
                    ) VALUES (?, ?, ?, ?)
                """, (pattern_id, now, 1 if success else 0, error_message))

                conn.commit()
                return True

    def get_patterns_for_refback(
        self,
        min_importance: float = 0.7,
        limit: int = 10,
    ) -> list[DistilledPattern]:
        """获取适合回流的模式"""
        with self._conn_lock:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT pattern_id, source_key, source_memory_type,
                           distillation_reason, importance, content_hash,
                           preview, full_content, tags, quality,
                           distilled_at, refed_back, refed_back_at
                    FROM distilled_patterns
                    WHERE refed_back = 0
                      AND importance >= ?
                      AND quality IN ('high', 'medium')
                    ORDER BY importance DESC
                    LIMIT ?
                """, (min_importance, limit))
                return [self._row_to_pattern(row) for row in cursor.fetchall()]

    # ── 清理策略 ─────────────────────────────────────────────────────

    def cleanup_old_entries(self, max_age_days: int = 30) -> int:
        """清理超过指定天数的旧条目（不含已回流的高价值知识）"""
        cutoff = time.time() - (max_age_days * 86400)
        with self._conn_lock:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    DELETE FROM distilled_patterns
                    WHERE distilled_at < ?
                      AND refed_back = 0
                      AND quality IN ('low', 'unknown')
                """, (cutoff,))
                deleted = cursor.rowcount
                conn.commit()
                if deleted > 0:
                    _log.info(
                        "[DistilledKnowledgeStore] Cleaned up %d old entries (older than %d days)",
                        deleted,
                        max_age_days,
                    )
                return deleted

    # ── 统计 ─────────────────────────────────────────────────────────

    def get_stats(self) -> dict[str, Any]:
        """获取统计信息"""
        with self._conn_lock:
            with self._get_connection() as conn:
                cursor = conn.cursor()

                cursor.execute("SELECT COUNT(*) FROM distilled_patterns")
                total = cursor.fetchone()[0]

                cursor.execute("""
                    SELECT quality, COUNT(*)
                    FROM distilled_patterns
                    GROUP BY quality
                """)
                by_quality = dict(cursor.fetchall())

                cursor.execute("""
                    SELECT COUNT(*) FROM distilled_patterns WHERE refed_back = 1
                """)
                refed_back = cursor.fetchone()[0]

                return {
                    "total_patterns": total,
                    "patterns_by_quality": by_quality,
                    "refed_back_count": refed_back,
                }
