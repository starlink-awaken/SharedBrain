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
# Dashboard Cache ≡ Dashboard
# 内涵 ≝ {Dashboard, Cache}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, DashboardCache)}
# 功能 ⊢ {Dashboard_Cache, Init_Dashboard, Validate_Cache}
# =============================================================================

# ---
# domain: D-Gateway
# layer: organ
# status: active
# ---
"""
Dashboard cache layer — LRU + TTL cache with optional SQLite persistence.

Extracted from dashboard_api.py to reduce module size.
"""


import json
import logging
import sqlite3
import threading
import time
from collections.abc import Callable
from enum import Enum
from pathlib import Path

logger = logging.getLogger(__name__)

# =============================================================================
# Constants
# =============================================================================

DEFAULT_CACHE_TTL_SECONDS: float = 30.0  # 30 seconds default TTL
MAX_CACHE_SIZE: int = 1000  # Maximum number of cached entries
CACHE_WARM_INTERVAL_SECONDS: float = 25.0  # Preemptive refresh before TTL

DEFAULT_DB_PATH: str = "data/db/organs/dashboard/mail_aggregates.db"


class CacheStrategy(Enum):
    """Cache strategy options."""
    MEMORY = "memory"
    SQLITE = "sqlite"
    HYBRID = "hybrid"


# =============================================================================
# Dashboard Cache Implementation
# =============================================================================

class DashboardCache:
    """High-performance LRU cache with TTL for dashboard data.

    Features:
    - Thread-safe operations
    - TTL-based expiration
    - LRU eviction when size limit reached
    - Background warming support
    - Statistics tracking

    Example:
        >>> cache = DashboardCache(ttl_seconds=30.0, max_size=1000)
        >>> cache.set("key", {"data": "value"})
        >>> data = cache.get("key")  # Returns cached value or None
    """

    def __init__(
        self,
        ttl_seconds: float = DEFAULT_CACHE_TTL_SECONDS,
        max_size: int = MAX_CACHE_SIZE,
        strategy: CacheStrategy = CacheStrategy.MEMORY,
        db_path: str | None = None,
    ) -> None:
        """Initialize the cache.

        Args:
            ttl_seconds: Time-to-live for cache entries
            max_size: Maximum number of entries before LRU eviction
            strategy: Cache storage strategy
            db_path: Path to SQLite database for persistent cache
        """
        self._ttl = ttl_seconds
        self._max_size = max_size
        self._strategy = strategy
        self._db_path = db_path or DEFAULT_DB_PATH

        # In-memory cache: {key: (value, timestamp, access_count)}
        self._cache: dict[str, tuple[object, float, int]] = {}
        self._lock = threading.RLock()
        self._access_count = 0

        # Statistics
        self._hits = 0
        self._misses = 0
        self._evictions = 0

        # Background warming
        self._warming_callbacks: dict[str, Callable[[], object]] = {}
        self._warming_thread: threading.Thread | None = None
        self._stop_warming = threading.Event()

        if strategy in (CacheStrategy.SQLITE, CacheStrategy.HYBRID):
            self._init_sqlite_cache()

    def _init_sqlite_cache(self) -> None:
        """Initialize SQLite cache table."""
        Path(self._db_path).parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(self._db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS cache_entries (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL,
                    timestamp REAL NOT NULL,
                    expires_at REAL NOT NULL
                )
            """)
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_cache_expires
                ON cache_entries(expires_at)
            """)

    def get(self, key: str) -> object | None:
        """Get value from cache.

        Args:
            key: Cache key

        Returns:
            Cached value or None if not found/expired
        """
        with self._lock:
            self._access_count += 1

            # Check memory cache first
            if key in self._cache:
                value, timestamp, _ = self._cache[key]
                if time.time() - timestamp < self._ttl:
                    # Update access count for LRU
                    self._cache[key] = (value, timestamp, self._access_count)
                    self._hits += 1
                    return value
                else:
                    # Expired
                    del self._cache[key]

            # Try SQLite if using hybrid strategy
            if self._strategy in (CacheStrategy.SQLITE, CacheStrategy.HYBRID):
                value = self._get_sqlite(key)
                if value is not None:
                    # Promote to memory cache
                    self._cache[key] = (value, time.time(), self._access_count)
                    self._hits += 1
                    return value

            self._misses += 1
            return None

    def _get_sqlite(self, key: str) -> object | None:
        """Get value from SQLite cache."""
        try:
            with sqlite3.connect(self._db_path) as conn:
                cursor = conn.execute(
                    "SELECT value, expires_at FROM cache_entries WHERE key = ?",
                    (key,)
                )
                row = cursor.fetchone()
                if row:
                    value_str, expires_at = row
                    if time.time() < expires_at:
                        return json.loads(value_str)
                    else:
                        # Expired, delete it
                        conn.execute("DELETE FROM cache_entries WHERE key = ?", (key,))
                        conn.commit()
        except sqlite3.Error as e:
            logger.warning("SQLite cache read error: %s", e)
        return None

    def set(self, key: str, value: object) -> None:
        """Set value in cache.

        Args:
            key: Cache key
            value: Value to cache (must be JSON serializable for SQLite)
        """
        with self._lock:
            # Evict oldest entries if at capacity
            while len(self._cache) >= self._max_size:
                self._evict_lru()

            self._cache[key] = (value, time.time(), self._access_count)

            # Also persist to SQLite if using hybrid
            if self._strategy in (CacheStrategy.SQLITE, CacheStrategy.HYBRID):
                self._set_sqlite(key, value)

    def _set_sqlite(self, key: str, value: object) -> None:
        """Persist value to SQLite cache."""
        try:
            with sqlite3.connect(self._db_path) as conn:
                expires_at = time.time() + self._ttl
                conn.execute(
                    """INSERT OR REPLACE INTO cache_entries (key, value, timestamp, expires_at)
                       VALUES (?, ?, ?, ?)""",
                    (key, json.dumps(value), time.time(), expires_at)
                )
                conn.commit()
        except (sqlite3.Error, TypeError) as e:
            logger.warning("SQLite cache write error: %s", e)

    def _evict_lru(self) -> None:
        """Evict least recently used entry."""
        if not self._cache:
            return

        # Find entry with lowest access count
        lru_key = min(self._cache.keys(), key=lambda k: self._cache[k][2])
        del self._cache[lru_key]
        self._evictions += 1

    def delete(self, key: str) -> bool:
        """Delete entry from cache.

        Args:
            key: Cache key to delete

        Returns:
            True if key existed and was deleted
        """
        with self._lock:
            if key in self._cache:
                del self._cache[key]

                if self._strategy in (CacheStrategy.SQLITE, CacheStrategy.HYBRID):
                    try:
                        with sqlite3.connect(self._db_path) as conn:
                            conn.execute("DELETE FROM cache_entries WHERE key = ?", (key,))
                            conn.commit()
                    except sqlite3.Error as e:
                        logger.warning("SQLite cache delete error: %s", e)
                return True
            return False

    def clear(self) -> None:
        """Clear all cache entries."""
        with self._lock:
            self._cache.clear()

            if self._strategy in (CacheStrategy.SQLITE, CacheStrategy.HYBRID):
                try:
                    with sqlite3.connect(self._db_path) as conn:
                        conn.execute("DELETE FROM cache_entries")
                        conn.commit()
                except sqlite3.Error as e:
                    logger.warning("SQLite cache clear error: %s", e)

    def get_stats(self) -> dict[str, Any]:
        """Get cache statistics.

        Returns:
            Dictionary with cache statistics
        """
        with self._lock:
            total_requests = self._hits + self._misses
            hit_rate = self._hits / total_requests if total_requests > 0 else 0.0

            return {
                "size": len(self._cache),
                "max_size": self._max_size,
                "hits": self._hits,
                "misses": self._misses,
                "evictions": self._evictions,
                "hit_rate": hit_rate,
                "ttl_seconds": self._ttl,
                "strategy": self._strategy.value,
            }

    def register_warming(self, key: str, callback: Callable[[], object]) -> None:
        """Register a warming callback for a key.

        Args:
            key: Cache key to warm
            callback: Function that returns the value to cache
        """
        self._warming_callbacks[key] = callback

    def start_warming(self, interval: float = CACHE_WARM_INTERVAL_SECONDS) -> None:
        """Start background cache warming.

        Args:
            interval: Seconds between warming cycles
        """
        if self._warming_thread is not None and self._warming_thread.is_alive():
            return

        self._stop_warming.clear()

        def warming_loop() -> None:
            while not self._stop_warming.is_set():
                try:
                    for key, callback in list(self._warming_callbacks.items()):
                        try:
                            value = callback()
                            self.set(key, value)
                            logger.debug("Warmed cache for key: %s", key)
                        except Exception as e:  # noqa: BLE001 — daemon warming loop safety net
                            logger.warning("Cache warming failed for %s: %s", key, e)
                except Exception as e:  # noqa: BLE001 — daemon warming loop safety net
                    logger.error("Cache warming loop error: %s", e)

                self._stop_warming.wait(interval)

        self._warming_thread = threading.Thread(target=warming_loop, daemon=True)
        self._warming_thread.start()
        logger.info("Started cache warming with interval %.1fs", interval)

    def stop_warming(self) -> None:
        """Stop background cache warming."""
        self._stop_warming.set()
        if self._warming_thread:
            self._warming_thread.join(timeout=5.0)


__all__ = [
    "CacheStrategy",
    "DashboardCache",
    "DEFAULT_CACHE_TTL_SECONDS",
    "MAX_CACHE_SIZE",
    "CACHE_WARM_INTERVAL_SECONDS",
    "DEFAULT_DB_PATH",
]
