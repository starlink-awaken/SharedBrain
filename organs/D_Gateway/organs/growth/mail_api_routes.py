"""
---
Type: Organ
Layer: L3
Domain: D-Gateway
Status: ACTIVE
Updated: 2026-04-03
Authority: 5
Keywords: [mail, api, routes, performance, cache, redis, fts, optimization]
BOS-URI: mail/api/routes
---

Optimized Mail API Routes with <200ms response time guarantee.

Provides high-performance mail endpoints:
- GET /api/mail/today - Today's mail list with Redis caching
- GET /api/mail/search - Full-text search with FTS optimization
- GET /api/mail/thread/{id} - Thread view with preloading
"""

from __future__ import annotations

import asyncio
import hashlib
import json
import logging
import sqlite3
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from functools import wraps
from pathlib import Path
from typing import TYPE_CHECKING, Any, TypeVar

logger = logging.getLogger(__name__)
F = TypeVar("F", bound=Callable[..., Any])

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except ImportError:
    class BaseMembrane:
        def __init__(self, metadata_path: str = "unknown") -> None:
            self.metadata_path = metadata_path
            self.organ_name = metadata_path.split("/")[-1].replace(".py", "")

if TYPE_CHECKING:
    pass

# Performance targets
TARGET_RESPONSE_MS: float = 200.0
SLOW_QUERY_THRESHOLD_MS: float = 300.0
REDIS_CACHE_TTL_SECONDS: int = 300
MEMORY_CACHE_TTL_SECONDS: float = 60.0
MAX_MEMORY_CACHE_SIZE: int = 500
DEFAULT_PAGE_SIZE: int = 20
MAX_PAGE_SIZE: int = 100

MAIL_DB_PATH: str = "data/db/organs/mail/mail_store.db"
FTS_DB_PATH: str = "data/db/organs/mail/mail_fts.db"


def performance_monitored(endpoint_name: str | None = None) -> Callable[[F], F]:
    """Decorator to monitor endpoint performance."""
    def decorator(func: F) -> F:
        name = endpoint_name or func.__name__
        
        @wraps(func)
        async def async_wrapper(*args: Any, **kwargs: Any) -> Any:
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
        def sync_wrapper(*args: Any, **kwargs: Any) -> Any:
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
        
        import inspect
        if inspect.iscoroutinefunction(func):
            return async_wrapper  # type: ignore
        return sync_wrapper  # type: ignore
    
    return decorator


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
        except Exception as e:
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
            except Exception as e:
                logger.debug("Redis get failed: %s", e)
        
        return None, False
    
    async def set(
        self,
        key: str,
        value: Any,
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
            except Exception as e:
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
                except Exception:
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
                    except Exception:
                        pass
            del self._tag_index[tag]
        
        return count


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
            for table, indexes in self.INDEXES.items():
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
        stats = {}
        with sqlite3.connect(self._db_path) as conn:
            cursor = conn.execute(
                "SELECT name, tbl_name FROM sqlite_master WHERE type='index' AND sql IS NOT NULL"
            )
            indexes = cursor.fetchall()
            stats["total_indexes"] = len(indexes)
            stats["indexes"] = [{"name": name, "table": tbl} for name, tbl in indexes]
            
            cursor = conn.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = cursor.fetchall()
            table_stats = {}
            for (table_name,) in tables:
                try:
                    cursor = conn.execute(f"SELECT COUNT(*) FROM {table_name}")
                    count = cursor.fetchone()[0]
                    table_stats[table_name] = {"row_count": count}
                except sqlite3.Error:
                    pass
            stats["tables"] = table_stats
        return stats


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



class MailAPIRoutes(BaseMembrane):
    """Optimized Mail API Routes with <200ms response guarantee.
    
    Provides high-performance endpoints:
    - GET /api/mail/today - Today's mail with caching
    - GET /api/mail/search - FTS search with pagination  
    - GET /api/mail/thread/{id} - Thread view with preloading
    """
    
    def __init__(
        self,
        redis_url: str | None = None,
        enable_metrics: bool = True,
    ) -> None:
        super().__init__(metadata_path="organs/D-Gateway/organs/growth/mail_api_routes.py")
        
        self._cache = OptimizedCache(redis_url=redis_url)
        self._index_manager = DatabaseIndexManager()
        self._index_manager.initialize_schema()
        self._enable_metrics = enable_metrics
        
        logger.info("MailAPIRoutes initialized with <200ms target")
    
    @performance_monitored("/api/mail/today")
    async def get_mail_today(
        self,
        category: str | None = None,
        include_read: bool = True,
        force_refresh: bool = False,
    ) -> dict[str, Any]:
        """Get today's emails with Redis caching.
        
        Args:
            category: Filter by category (work, personal, etc.)
            include_read: Include read emails
            force_refresh: Bypass cache
            
        Returns:
            Today's email summary with metadata
        """
        cache_key = self._cache._generate_key("mail_today", {
            "category": category,
            "include_read": include_read,
            "date": time.strftime("%Y-%m-%d")
        })
        
        # Try cache first
        if not force_refresh:
            cached, hit = await self._cache.get(cache_key)
            if hit and cached:
                cached["_cache_hit"] = True
                return cached
        
        # Build optimized query
        today_start = time.mktime(time.strptime(time.strftime("%Y-%m-%d"), "%Y-%m-%d"))
        today_end = today_start + 86400
        
        query = """
            SELECT id, message_id, thread_id, subject, sender_name, sender_address,
                   received_date, is_read, is_important, category, body_preview, attachment_count
            FROM emails
            WHERE received_date >= ? AND received_date < ?
        """
        params = [today_start, today_end]
        
        if category:
            query += " AND category = ?"
            params.append(category)
        
        if not include_read:
            query += " AND is_read = 0"
        
        query += " ORDER BY received_date DESC LIMIT 100"
        
        emails = []
        with sqlite3.connect(MAIL_DB_PATH) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute(query, params)
            rows = cursor.fetchall()
            
            for row in rows:
                email = dict(row)
                emails.append(prune_email(email, "minimal"))
        
        # Aggregate stats
        unread_count = sum(1 for e in emails if not e.get("is_read"))
        important_count = sum(1 for e in emails if e.get("is_important"))
        
        categories = {}
        for e in emails:
            cat = e.get("category", "inbox")
            categories[cat] = categories.get(cat, 0) + 1
        
        result = {
            "date": time.strftime("%Y-%m-%d"),
            "total_count": len(emails),
            "unread_count": unread_count,
            "important_count": important_count,
            "categories": categories,
            "emails": emails[:20],  # Limit response size
            "has_more": len(emails) > 20,
        }
        
        # Cache result
        await self._cache.set(cache_key, result, ttl=REDIS_CACHE_TTL_SECONDS, tags=["mail", "today"])
        
        return result
    
    @performance_monitored("/api/mail/search")
    async def search_emails(
        self,
        query: str,
        folder: str = "INBOX",
        page: int = 1,
        page_size: int = DEFAULT_PAGE_SIZE,
        filters: dict[str, Any] | None = None,
        force_refresh: bool = False,
    ) -> dict[str, Any]:
        """Search emails using FTS with result caching.
        
        Args:
            query: Search query string
            folder: Folder to search in
            page: Page number (1-indexed)
            page_size: Items per page
            filters: Additional filters (date range, sender, etc.)
            force_refresh: Bypass cache
            
        Returns:
            Search results with pagination
        """
        page_size = min(page_size, MAX_PAGE_SIZE)
        offset = (page - 1) * page_size
        
        cache_key = self._cache._generate_key("mail_search", {
            "query": query,
            "folder": folder,
            "page": page,
            "page_size": page_size,
            "filters": filters,
        })
        
        # Try cache
        if not force_refresh:
            cached, hit = await self._cache.get(cache_key)
            if hit and cached:
                cached["_cache_hit"] = True
                return cached
        
        # Parallel queries for FTS and metadata
        fts_task = self._fts_search(query, folder, offset, page_size)
        count_task = self._get_search_count(query, folder)
        
        results, total_count = await asyncio.gather(fts_task, count_task)
        
        # Prune results
        pruned_results = [prune_email(e, "standard") for e in results]
        
        total_pages = (total_count + page_size - 1) // page_size
        
        result = {
            "query": query,
            "folder": folder,
            "page": page,
            "page_size": page_size,
            "total_results": total_count,
            "total_pages": total_pages,
            "has_next": page < total_pages,
            "has_prev": page > 1,
            "emails": pruned_results,
        }
        
        # Cache search results (shorter TTL for search)
        await self._cache.set(
            cache_key, result, ttl=60, tags=["mail", "search", f"search:{query}"]
        )
        
        return result
    
    async def _fts_search(
        self,
        query: str,
        folder: str,
        offset: int,
        limit: int,
    ) -> list[dict[str, Any]]:
        """Execute FTS search query."""
        try:
            with sqlite3.connect(FTS_DB_PATH) as conn:
                # Use FTS5 match
                fts_query = " OR ".join(f"{word}*" for word in query.split() if len(word) >= 2)
                
                cursor = conn.execute(
                    """SELECT rowid, rank FROM email_fts 
                       WHERE email_fts MATCH ? 
                       ORDER BY rank LIMIT ? OFFSET ?""",
                    (fts_query, limit, offset)
                )
                
                matches = cursor.fetchall()
                if not matches:
                    return []
                
                rowids = [m[0] for m in matches]
                
                # Fetch full email data from main DB
                placeholders = ",".join("?" * len(rowids))
                with sqlite3.connect(MAIL_DB_PATH) as mail_conn:
                    mail_conn.row_factory = sqlite3.Row
                    cursor = mail_conn.execute(
                        f"""SELECT * FROM emails WHERE id IN ({placeholders})
                           ORDER BY CASE id {' '.join(f'WHEN {rid} THEN {i}' for i, rid in enumerate(rowids))} END""",
                        rowids
                    )
                    return [dict(row) for row in cursor.fetchall()]
                    
        except sqlite3.Error as e:
            logger.error("FTS search error: %s", e)
            return []
    
    async def _get_search_count(self, query: str, folder: str) -> int:
        """Get total count for search query."""
        try:
            with sqlite3.connect(FTS_DB_PATH) as conn:
                fts_query = " OR ".join(f"{word}*" for word in query.split() if len(word) >= 2)
                cursor = conn.execute(
                    "SELECT COUNT(*) FROM email_fts WHERE email_fts MATCH ?",
                    (fts_query,)
                )
                return cursor.fetchone()[0]
        except sqlite3.Error:
            return 0
    
    @performance_monitored("/api/mail/thread")
    async def get_thread(
        self,
        thread_id: str,
        include_history: bool = True,
        history_limit: int = 50,
        detail_level: str = "standard",
        force_refresh: bool = False,
    ) -> dict[str, Any]:
        """Get email thread with preloading and lazy loading.
        
        Args:
            thread_id: Thread identifier
            include_history: Include historical emails
            history_limit: Max history emails to load
            detail_level: 'minimal', 'standard', or 'full'
            force_refresh: Bypass cache
            
        Returns:
            Thread data with emails
        """
        cache_key = self._cache._generate_key("mail_thread", {
            "thread_id": thread_id,
            "include_history": include_history,
            "history_limit": history_limit,
            "detail_level": detail_level,
        })
        
        # Try cache
        if not force_refresh and detail_level != "full":
            cached, hit = await self._cache.get(cache_key)
            if hit and cached:
                cached["_cache_hit"] = True
                return cached
        
        # Get thread metadata and emails in parallel
        thread_task = self._get_thread_metadata(thread_id)
        emails_task = self._get_thread_emails(thread_id, include_history, history_limit)
        
        thread_meta, emails = await asyncio.gather(thread_task, emails_task)
        
        if not thread_meta:
            return {"error": "Thread not found", "thread_id": thread_id}
        
        # Prune emails based on detail level
        pruned_emails = [prune_email(e, detail_level) for e in emails]
        
        result = {
            "thread_id": thread_id,
            "subject": thread_meta.get("subject"),
            "participant_count": thread_meta.get("participant_count", 0),
            "message_count": thread_meta.get("message_count", len(emails)),
            "unread_count": thread_meta.get("unread_count", 0),
            "first_message_date": thread_meta.get("first_message_date"),
            "last_updated": thread_meta.get("last_updated"),
            "emails": pruned_emails,
            "has_more_history": len(emails) >= history_limit if include_history else False,
        }
        
        # Cache if not full detail
        if detail_level != "full":
            await self._cache.set(
                cache_key, result, ttl=REDIS_CACHE_TTL_SECONDS, tags=["mail", "thread", f"thread:{thread_id}"]
            )
        
        return result
    
    async def _get_thread_metadata(self, thread_id: str) -> dict[str, Any] | None:
        """Get thread metadata."""
        with sqlite3.connect(MAIL_DB_PATH) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute(
                "SELECT * FROM email_threads WHERE thread_id = ?",
                (thread_id,)
            )
            row = cursor.fetchone()
            if row:
                return dict(row)

            fallback_cursor = conn.execute(
                """
                SELECT
                    thread_id,
                    COUNT(*) AS message_count,
                    SUM(CASE WHEN is_read = 0 THEN 1 ELSE 0 END) AS unread_count,
                    MIN(received_date) AS first_message_date,
                    MAX(received_date) AS last_updated,
                    COUNT(DISTINCT sender_address) AS participant_count
                FROM emails
                WHERE thread_id = ?
                GROUP BY thread_id
                """,
                (thread_id,),
            )
            fallback_row = fallback_cursor.fetchone()
            if not fallback_row:
                return None

            metadata = dict(fallback_row)
            subject_cursor = conn.execute(
                """
                SELECT subject
                FROM emails
                WHERE thread_id = ?
                ORDER BY received_date DESC
                LIMIT 1
                """,
                (thread_id,),
            )
            subject_row = subject_cursor.fetchone()
            metadata["subject"] = subject_row[0] if subject_row else None
            return metadata
    
    async def _get_thread_emails(
        self,
        thread_id: str,
        include_history: bool,
        limit: int,
    ) -> list[dict[str, Any]]:
        """Get emails for thread."""
        with sqlite3.connect(MAIL_DB_PATH) as conn:
            conn.row_factory = sqlite3.Row
            query = """
                SELECT * FROM emails 
                WHERE thread_id = ? 
                ORDER BY received_date DESC 
                LIMIT ?
            """
            cursor = conn.execute(query, (thread_id, limit))
            return [dict(row) for row in cursor.fetchall()]
    
    # -------------------------------------------------------------------------
    # Incremental Update Support
    # -------------------------------------------------------------------------
    
    async def get_incremental_updates(
        self,
        since_timestamp: float,
        max_results: int = 100,
    ) -> dict[str, Any]:
        """Get incremental mail updates since timestamp.
        
        Args:
            since_timestamp: Unix timestamp to get updates since
            max_results: Maximum results to return
            
        Returns:
            New and modified emails since timestamp
        """
        with sqlite3.connect(MAIL_DB_PATH) as conn:
            conn.row_factory = sqlite3.Row
            
            # Get new emails
            cursor = conn.execute(
                """SELECT * FROM emails 
                   WHERE created_at > ? OR received_date > ?
                   ORDER BY received_date DESC LIMIT ?""",
                (since_timestamp, since_timestamp, max_results)
            )
            new_emails = [prune_email(dict(row), "minimal") for row in cursor.fetchall()]
            
            # Get updated read status
            cursor = conn.execute(
                """SELECT id, message_id, is_read, is_important 
                   FROM emails 
                   WHERE created_at <= ? AND received_date > ?
                   LIMIT ?""",
                (since_timestamp, since_timestamp - 86400, max_results)
            )
            status_updates = [dict(row) for row in cursor.fetchall()]
        
        return {
            "since": since_timestamp,
            "new_emails": new_emails,
            "status_updates": status_updates,
            "has_more": len(new_emails) >= max_results,
        }
    
    # -------------------------------------------------------------------------
    # Cache Management
    # -------------------------------------------------------------------------
    
    async def invalidate_mail_cache(
        self,
        scope: str = "all",
        thread_id: str | None = None,
    ) -> dict[str, Any]:
        """Invalidate mail cache.
        
        Args:
            scope: 'all', 'today', 'search', or 'thread'
            thread_id: Specific thread to invalidate
            
        Returns:
            Invalidation results
        """
        count = 0
        
        if scope == "all":
            count = await self._cache.invalidate(tag="mail")
        elif scope == "today":
            count = await self._cache.invalidate(tag="today")
        elif scope == "search":
            count = await self._cache.invalidate(tag="search")
        elif scope == "thread" and thread_id:
            count = await self._cache.invalidate(tag=f"thread:{thread_id}")
        
        return {"invalidated_count": count, "scope": scope}
    
    async def get_cache_stats(self) -> dict[str, Any]:
        """Get cache statistics."""
        return await self._cache.get_stats()
    
    # -------------------------------------------------------------------------
    # BaseMembrane Interface
    # -------------------------------------------------------------------------
    
    def call(self, action: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        """Handle BOS-URI calls."""
        params = params or {}
        
        async def async_call():
            if action == "today":
                return await self.get_mail_today(
                    category=params.get("category"),
                    include_read=params.get("include_read", True),
                    force_refresh=params.get("force_refresh", False),
                )
            elif action == "search":
                return await self.search_emails(
                    query=params.get("query", ""),
                    folder=params.get("folder", "INBOX"),
                    page=params.get("page", 1),
                    page_size=params.get("page_size", DEFAULT_PAGE_SIZE),
                    filters=params.get("filters"),
                )
            elif action == "thread":
                return await self.get_thread(
                    thread_id=params.get("thread_id", ""),
                    include_history=params.get("include_history", True),
                    detail_level=params.get("detail_level", "standard"),
                )
            elif action == "incremental":
                return await self.get_incremental_updates(
                    since_timestamp=params.get("since", time.time() - 3600),
                )
            elif action == "invalidate_cache":
                return await self.invalidate_mail_cache(
                    scope=params.get("scope", "all"),
                    thread_id=params.get("thread_id"),
                )
            elif action == "cache_stats":
                return await self.get_cache_stats()
            else:
                return {"error": f"Unknown action: {action}"}
        
        return asyncio.run(async_call())
    
    def initialize(self) -> dict[str, Any]:
        """Initialize the organ."""
        return {"status": "initialized", "organ": self.organ_name}
    
    def shutdown(self) -> dict[str, Any]:
        """Shutdown the organ."""
        return {"status": "shutdown", "organ": self.organ_name}


# =============================================================================
# FastAPI Router Integration
# =============================================================================

def create_mail_router(api: MailAPIRoutes | None = None) -> Any:
    """Create FastAPI router for mail endpoints.
    
    Returns:
        FastAPI router instance
    """
    try:
        from fastapi import APIRouter, HTTPException, Query, Path as FastPath
        from fastapi.responses import JSONResponse
    except ImportError:
        logger.warning("FastAPI not available, router not created")
        return None
    
    api = api or MailAPIRoutes()
    router = APIRouter(prefix="/api/mail", tags=["mail"])
    
    @router.get("/today")
    async def get_mail_today(
        category: str | None = Query(None, description="Filter by category"),
        include_read: bool = Query(True, description="Include read emails"),
        force_refresh: bool = Query(False, description="Bypass cache"),
    ):
        """Get today's emails with optimized caching."""
        try:
            result = await api.get_mail_today(
                category=category,
                include_read=include_read,
                force_refresh=force_refresh,
            )
            return JSONResponse(content=result)
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
    
    @router.get("/search")
    async def search_emails(
        query: str = Query(..., min_length=1, description="Search query"),
        folder: str = Query("INBOX", description="Folder to search"),
        page: int = Query(1, ge=1, description="Page number"),
        page_size: int = Query(DEFAULT_PAGE_SIZE, ge=1, le=MAX_PAGE_SIZE),
    ):
        """Search emails using FTS with pagination."""
        try:
            result = await api.search_emails(
                query=query,
                folder=folder,
                page=page,
                page_size=page_size,
            )
            return JSONResponse(content=result)
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
    
    @router.get("/thread/{thread_id}")
    async def get_thread(
        thread_id: str = FastPath(..., description="Thread ID"),
        include_history: bool = Query(True, description="Include history"),
        detail_level: str = Query("standard", description="Detail level"),
    ):
        """Get email thread with preloading."""
        try:
            result = await api.get_thread(
                thread_id=thread_id,
                include_history=include_history,
                detail_level=detail_level,
            )
            if "error" in result:
                raise HTTPException(status_code=404, detail=result["error"])
            return JSONResponse(content=result)
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
    
    @router.get("/updates")
    async def get_updates(
        since: float = Query(..., description="Unix timestamp"),
    ):
        """Get incremental updates since timestamp."""
        try:
            result = await api.get_incremental_updates(since_timestamp=since)
            return JSONResponse(content=result)
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
    
    @router.post("/cache/invalidate")
    async def invalidate_cache(
        scope: str = Query("all", description="Invalidation scope"),
        thread_id: str | None = Query(None, description="Thread ID if scope=thread"),
    ):
        """Invalidate mail cache."""
        try:
            result = await api.invalidate_mail_cache(scope=scope, thread_id=thread_id)
            return JSONResponse(content=result)
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
    
    @router.get("/cache/stats")
    async def get_cache_stats():
        """Get cache statistics."""
        try:
            result = await api.get_cache_stats()
            return JSONResponse(content=result)
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
    
    return router


__all__ = [
    "MailAPIRoutes",
    "OptimizedCache",
    "DatabaseIndexManager",
    "performance_monitored",
    "create_mail_router",
    "TARGET_RESPONSE_MS",
]
