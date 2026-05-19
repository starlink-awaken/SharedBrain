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
#  Infrastructure ≡ Module
# 内涵 ≝ {, Infrastructure}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Infrastructure)}
# 功能 ⊢ {Init_ Infrastructure, Execute_ Infrastructure, Validate_ Infrastructure}
# =============================================================================

# ---
# domain: D-Gateway
# layer: organ
# status: active
# ---
"""
Mail API infrastructure: constants, caching, database indexes, and utilities.
"""

import hashlib
import inspect
import json
import logging
import sqlite3
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from functools import wraps
from pathlib import Path
from typing import Any, TypeVar

logger = logging.getLogger(__name__)
F = TypeVar("F", bound=Callable[..., Any])

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except ImportError:
    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, metadata_path: str = "unknown") -> None:
            self.metadata_path = metadata_path
            self.organ_name = metadata_path.split("/")[-1].replace(".py", "")

# ---------------------------------------------------------------------------
# Performance targets & constants
# ---------------------------------------------------------------------------
TARGET_RESPONSE_MS: float = 200.0
SLOW_QUERY_THRESHOLD_MS: float = 300.0
REDIS_CACHE_TTL_SECONDS: int = 300
MEMORY_CACHE_TTL_SECONDS: float = 60.0
MAX_MEMORY_CACHE_SIZE: int = 500
DEFAULT_PAGE_SIZE: int = 20
MAX_PAGE_SIZE: int = 100

MAIL_DB_PATH: str = "data/db/organs/mail/mail_store.db"
FTS_DB_PATH: str = "data/db/organs/mail/mail_fts.db"


# ---------------------------------------------------------------------------
# Performance monitoring decorator
# ---------------------------------------------------------------------------

def performance_monitored(endpoint_name: str | None = None) -> Callable[[F], F]:
    """Decorator to monitor endpoint performance."""
    def decorator(func: F) -> F:
        name = endpoint_name or func.__name__

        @wraps(func)
        async def async_wrapper(*args: object, **kwargs: object) -> object:
            start_time = time.perf_counter()
            cache_hit = kwargs.get("_cache_hit", False)

            try:
                result = await func(*args, **kwargs)
                if isinstance(result, dict):
                    cache_hit = bool(result.pop("_cache_hit", cache_hit))
                elapsed_ms = (time.perf_counter() - start_time) * 1000

                logger.info(
                    "[PERF] %s | %.2fms | cache=%s | target=%s",
                    name, elapsed_ms, "HIT" if cache_hit else "MISS",
                    "OK" if elapsed_ms < TARGET_RESPONSE_MS else "SLOW",
                )

                if elapsed_ms > SLOW_QUERY_THRESHOLD_MS:
                    logger.warning("[SLOW] %s | %.2fms exceeds threshold", name, elapsed_ms)

                if isinstance(result, dict):
                    result["_meta"] = {
                        "response_time_ms": round(elapsed_ms, 2),
                        "cache_hit": cache_hit,
                        "timestamp": time.time(),
                    }

                return result
            except Exception as e:
                elapsed_ms = (time.perf_counter() - start_time) * 1000
                logger.error("[ERROR] %s | %.2fms | error=%s", name, elapsed_ms, type(e).__name__)
                raise

        @wraps(func)
        def sync_wrapper(*args: object, **kwargs: object) -> object:
            start_time = time.perf_counter()
            cache_hit = kwargs.get("_cache_hit", False)

            try:
                result = func(*args, **kwargs)
                if isinstance(result, dict):
                    cache_hit = bool(result.pop("_cache_hit", cache_hit))
                elapsed_ms = (time.perf_counter() - start_time) * 1000

                logger.info(
                    "[PERF] %s | %.2fms | cache=%s | target=%s",
                    name, elapsed_ms, "HIT" if cache_hit else "MISS",
                    "OK" if elapsed_ms < TARGET_RESPONSE_MS else "SLOW",
                )

                if elapsed_ms > SLOW_QUERY_THRESHOLD_MS:
                    logger.warning("[SLOW] %s | %.2fms exceeds threshold", name, elapsed_ms)

                if isinstance(result, dict):
                    result["_meta"] = {
                        "response_time_ms": round(elapsed_ms, 2),
                        "cache_hit": cache_hit,
                        "timestamp": time.time(),
                    }

                return result
            except Exception as e:
                elapsed_ms = (time.perf_counter() - start_time) * 1000
                logger.error("[ERROR] %s | %.2fms | error=%s", name, elapsed_ms, type(e).__name__)
                raise

        if inspect.iscoroutinefunction(func):
            return async_wrapper  # type: ignore
        return sync_wrapper  # type: ignore

    return decorator


# ---------------------------------------------------------------------------
# Cache layer
# ---------------------------------------------------------------------------

@dataclass
class CacheEntry:
    """Cache entry with metadata."""
    value: Any
    timestamp: float
    ttl: int
    tags: list[str] = field(default_factory=list)


class OptimizedCache:
    """High-performance cache with Redis primary and memory fallback."""

    def __init__(
        self,
        redis_url: str | None = None,
        memory_ttl: float = MEMORY_CACHE_TTL_SECONDS,
        max_memory_size: int = MAX_MEMORY_CACHE_SIZE,
    ) -> None:
        self._memory_ttl = memory_ttl
        self._max_memory_size = max_memory_size
        self._memory_cache: dict[str, CacheEntry] = {}
        self._tag_index: dict[str, set[str]] = {}
        self._redis_available = False
        self._redis_client: Any = None

        try:
            import redis.asyncio as redis
            redis_url = redis_url or "redis://localhost:6379/0"
            self._redis_client = redis.from_url(redis_url, decode_responses=True)
            self._redis_available = True
            logger.info("Redis cache initialized: %s", redis_url)
        except ImportError:
            logger.info("Redis not available, using memory cache only")
        except (ConnectionError, OSError) as e:
            logger.warning("Redis connection failed: %s, using memory cache", e)

    def _generate_key(self, prefix: str, params: dict[str, Any]) -> str:
        """Generate cache key from parameters."""
        param_str = json.dumps(params, sort_keys=True, default=str)
        hash_val = hashlib.md5(param_str.encode()).hexdigest()[:16]
        return f"{prefix}:{hash_val}"

    def _is_expired(self, entry: CacheEntry) -> bool:
        return time.time() - entry.timestamp > entry.ttl

    def _evict_lru(self) -> None:
        """Evict least recently used entries."""
        if len(self._memory_cache) <= self._max_memory_size:
            return

        sorted_items = sorted(self._memory_cache.items(), key=lambda x: x[1].timestamp)
        to_remove = len(sorted_items) - self._max_memory_size
        for key, _ in sorted_items[:to_remove]:
            del self._memory_cache[key]
            for tag_set in self._tag_index.values():
                tag_set.discard(key)

    async def get(self, key: str) -> tuple[Any, bool]:
        """Get value from cache. Returns (value, cache_hit)."""
        if key in self._memory_cache:
            entry = self._memory_cache[key]
            if not self._is_expired(entry):
                entry.timestamp = time.time()
                return entry.value, True
            else:
                del self._memory_cache[key]

        if self._redis_available and self._redis_client:
            try:
                value = await self._redis_client.get(key)
                if value:
                    parsed = json.loads(value)
                    self._memory_cache[key] = CacheEntry(
                        value=parsed, timestamp=time.time(), ttl=int(self._memory_ttl)
                    )
                    return parsed, True
            except (ConnectionError, OSError, json.JSONDecodeError) as e:
                logger.debug("Redis get failed: %s", e)

        return None, False

    async def set(
        self,
        key: str,
        value: object,
        ttl: int = REDIS_CACHE_TTL_SECONDS,
        tags: list[str] | None = None,
    ) -> None:
        """Set value in cache."""
        tags = tags or []

        self._evict_lru()
        self._memory_cache[key] = CacheEntry(
            value=value, timestamp=time.time(), ttl=min(ttl, int(self._memory_ttl)), tags=tags
        )

        for tag in tags:
            if tag not in self._tag_index:
                self._tag_index[tag] = set()
            self._tag_index[tag].add(key)

        if self._redis_available and self._redis_client:
            try:
                await self._redis_client.setex(key, ttl, json.dumps(value, default=str))
            except (ConnectionError, OSError) as e:
                logger.debug("Redis set failed: %s", e)

    async def invalidate(self, key: str | None = None, tag: str | None = None) -> int:
        """Invalidate cache entries."""
        count = 0

        if key:
            if key in self._memory_cache:
                del self._memory_cache[key]
                count += 1
            if self._redis_available and self._redis_client:
                try:
                    await self._redis_client.delete(key)
                except (ConnectionError, OSError):
                    pass

        elif tag and tag in self._tag_index:
            keys_to_remove = list(self._tag_index[tag])
            for k in keys_to_remove:
                if k in self._memory_cache:
                    del self._memory_cache[k]
                    count += 1
                if self._redis_available and self._redis_client:
                    try:
                        await self._redis_client.delete(k)
                    except (ConnectionError, OSError):
                        pass
            del self._tag_index[tag]

        return count


# ---------------------------------------------------------------------------
# Database index management
# ---------------------------------------------------------------------------

class DatabaseIndexManager:
    """Manages optimized database indexes for mail operations."""

    INDEXES: dict[str, list[tuple[str, str]]] = {
        "emails": [
            ("idx_emails_date", "CREATE INDEX IF NOT EXISTS idx_emails_date ON emails(received_date DESC)"),
            ("idx_emails_thread", "CREATE INDEX IF NOT EXISTS idx_emails_thread ON emails(thread_id, received_date DESC)"),
            ("idx_emails_sender", "CREATE INDEX IF NOT EXISTS idx_emails_sender ON emails(sender_address)"),
            ("idx_emails_unread", "CREATE INDEX IF NOT EXISTS idx_emails_unread ON emails(is_read, received_date DESC)"),
            ("idx_emails_category", "CREATE INDEX IF NOT EXISTS idx_emails_category ON emails(category, received_date DESC)"),
            ("idx_emails_composite", "CREATE INDEX IF NOT EXISTS idx_emails_composite ON emails(is_read, category, received_date DESC)"),
        ],
        "email_threads": [
            ("idx_threads_updated", "CREATE INDEX IF NOT EXISTS idx_threads_updated ON email_threads(last_updated DESC)"),
            ("idx_threads_participants", "CREATE INDEX IF NOT EXISTS idx_threads_participants ON email_threads(participant_hash)"),
        ],
    }

    def __init__(self, db_path: str = MAIL_DB_PATH, fts_path: str = FTS_DB_PATH) -> None:
        self._db_path = db_path
        self._fts_path = fts_path
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        Path(fts_path).parent.mkdir(parents=True, exist_ok=True)

    def initialize_schema(self) -> None:
        """Initialize database schema with optimized tables."""
        with sqlite3.connect(self._db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS emails (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    message_id TEXT UNIQUE NOT NULL,
                    thread_id TEXT NOT NULL,
                    subject TEXT NOT NULL,
                    sender_name TEXT,
                    sender_address TEXT NOT NULL,
                    recipient_addresses TEXT,
                    body TEXT,
                    body_preview TEXT,
                    received_date REAL NOT NULL,
                    is_read INTEGER DEFAULT 0,
                    is_important INTEGER DEFAULT 0,
                    category TEXT DEFAULT 'inbox',
                    labels TEXT,
                    attachment_count INTEGER DEFAULT 0,
                    has_attachments INTEGER DEFAULT 0,
                    created_at REAL DEFAULT (unixepoch())
                )
            """)

            conn.execute("""
                CREATE TABLE IF NOT EXISTS email_threads (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    thread_id TEXT UNIQUE NOT NULL,
                    subject TEXT NOT NULL,
                    participant_count INTEGER DEFAULT 0,
                    participant_hash TEXT,
                    message_count INTEGER DEFAULT 0,
                    first_message_date REAL,
                    last_updated REAL,
                    unread_count INTEGER DEFAULT 0,
                    is_starred INTEGER DEFAULT 0
                )
            """)

            conn.execute("""
                CREATE TABLE IF NOT EXISTS sync_checkpoint (
                    id INTEGER PRIMARY KEY CHECK (id = 1),
                    last_sync_time REAL NOT NULL,
                    last_email_id INTEGER,
                    sync_version INTEGER DEFAULT 1
                )
            """)

            conn.commit()

        self._create_indexes()
        self._initialize_fts()

    def _create_indexes(self) -> None:
        with sqlite3.connect(self._db_path) as conn:
            for _table, indexes in self.INDEXES.items():
                for index_name, create_sql in indexes:
                    try:
                        conn.execute(create_sql)
                        logger.debug("Created index: %s", index_name)
                    except sqlite3.Error as e:
                        logger.warning("Failed to create index %s: %s", index_name, e)
            conn.commit()

    def _initialize_fts(self) -> None:
        fts_indexes = [
            "CREATE VIRTUAL TABLE IF NOT EXISTS email_fts USING fts5(subject, body, sender_name, sender_address, content='emails', content_rowid='id')",
        ]
        with sqlite3.connect(self._fts_path) as conn:
            for sql in fts_indexes:
                try:
                    conn.execute(sql)
                except sqlite3.Error as e:
                    logger.warning("FTS initialization error: %s", e)
            conn.commit()

    def get_stats(self) -> dict[str, Any]:
        stats: dict[str, Any] = {}
        with sqlite3.connect(self._db_path) as conn:
            cursor = conn.execute(
                "SELECT name, tbl_name FROM sqlite_master WHERE type='index' AND sql IS NOT NULL"
            )
            indexes = cursor.fetchall()
            stats["total_indexes"] = len(indexes)
            stats["indexes"] = [{"name": name, "table": tbl} for name, tbl in indexes]

            cursor = conn.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = cursor.fetchall()
            table_stats: dict[str, Any] = {}
            for (table_name,) in tables:
                try:
                    cursor = conn.execute(f"SELECT COUNT(*) FROM {table_name}")
                    count = cursor.fetchone()[0]
                    table_stats[table_name] = {"row_count": count}
                except sqlite3.Error:
                    pass
            stats["tables"] = table_stats
        return stats


# ---------------------------------------------------------------------------
# Utility functions
# ---------------------------------------------------------------------------

def prune_email(email: dict[str, Any], detail_level: str = "standard") -> dict[str, Any]:
    """Prune email response to reduce payload size."""
    if detail_level == "full":
        return email

    minimal_fields = {
        "id", "message_id", "thread_id", "subject", "sender_name",
        "sender_address", "received_date", "is_read", "is_important",
        "category", "body_preview", "attachment_count"
    }

    standard_fields = minimal_fields | {"recipient_addresses", "labels", "has_attachments"}
    allowed_fields = minimal_fields if detail_level == "minimal" else standard_fields

    return {k: v for k, v in email.items() if k in allowed_fields}
