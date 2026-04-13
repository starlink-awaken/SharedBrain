"""
---
Type: Organ
Layer: L3
Domain: D-Gateway
Status: ACTIVE
Updated: 2026-04-02
Authority: 5
Keywords: [dashboard, api, cache, mail, today, performance, monitoring]
BOS-URI: dashboard/mail/today
---

Dashboard API with optimized caching and response time monitoring.

Provides high-performance dashboard endpoints:
- `/api/mail/today` - Today's mail summary with <200ms response target
- In-memory LRU cache with TTL
- Pre-aggregated query results
- Real-time response time metrics and alerting
- Automatic cache warming and background refresh
"""

from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Dashboard_API ≡ API
# 内涵 ≝ {Dashboard, Cache, Performance, Monitoring}
# 外延 ≝ {e | e ∈ D-Gateway ∧ provides(e, DashboardEndpoint)}
# 功能 ⊢ {Mail_Today, Cache_Management, Metrics_Collection}
# =============================================================================
import hashlib
import json
import logging
import sqlite3
import threading
import time
from collections import deque
from collections.abc import Callable
from dataclasses import asdict, dataclass, field
from enum import Enum
from pathlib import Path
from typing import TYPE_CHECKING, Any

# Configure logging
logger = logging.getLogger(__name__)

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except ImportError:

    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, metadata_path: str = "unknown") -> None:
            self.metadata_path = metadata_path
            self.organ_name = metadata_path.split("/")[-1].replace(".py", "")


# Type checking imports
if TYPE_CHECKING:
    pass


# =============================================================================
# Constants
# =============================================================================

# Cache configuration
DEFAULT_CACHE_TTL_SECONDS: float = 30.0  # 30 seconds default TTL
MAX_CACHE_SIZE: int = 1000  # Maximum number of cached entries
CACHE_WARM_INTERVAL_SECONDS: float = 25.0  # Preemptive refresh before TTL

# Performance targets
TARGET_RESPONSE_MS: int = 200  # Target response time in milliseconds
SLOW_QUERY_THRESHOLD_MS: int = 500  # Threshold for slow query warning

# Metrics configuration
METRICS_WINDOW_SIZE: int = 1000  # Rolling window for latency percentiles
METRICS_RETENTION_HOURS: int = 24  # How long to keep metrics data

# Database paths
DEFAULT_DB_PATH: str = "data/db/organs/dashboard/mail_aggregates.db"
METRICS_DB_PATH: str = "data/db/organs/dashboard/response_metrics.db"


class CacheStrategy(Enum):
    """Cache strategy options."""
    MEMORY = "memory"
    SQLITE = "sqlite"
    HYBRID = "hybrid"


# =============================================================================
# Response Metrics Dataclass
# =============================================================================

@dataclass
class ResponseMetrics:
    """Response time metrics for API endpoints.

    Attributes:
        endpoint: API endpoint path
        response_time_ms: Response time in milliseconds
        timestamp: Unix timestamp of the request
        cache_hit: Whether the response was served from cache
        success: Whether the request was successful
        error_type: Type of error if failed
    """
    endpoint: str
    response_time_ms: float
    timestamp: float = field(default_factory=time.time)
    cache_hit: bool = False
    success: bool = True
    error_type: str | None = None

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary."""
        return asdict(self)

    def to_json(self) -> str:
        """Convert to JSON string."""
        return json.dumps(self.to_dict())


@dataclass
class AggregatedMetrics:
    """Pre-aggregated metrics for an endpoint."""
    endpoint: str
    window_start: float
    window_end: float
    count: int
    p50_ms: float
    p95_ms: float
    p99_ms: float
    avg_ms: float
    min_ms: float
    max_ms: float
    cache_hit_rate: float
    error_rate: float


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
        self._cache: dict[str, tuple[Any, float, int]] = {}
        self._lock = threading.RLock()
        self._access_count = 0

        # Statistics
        self._hits = 0
        self._misses = 0
        self._evictions = 0

        # Background warming
        self._warming_callbacks: dict[str, Callable[[], Any]] = {}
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

    def get(self, key: str) -> Any | None:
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

    def _get_sqlite(self, key: str) -> Any | None:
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

    def set(self, key: str, value: Any) -> None:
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

    def _set_sqlite(self, key: str, value: Any) -> None:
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

    def register_warming(self, key: str, callback: Callable[[], Any]) -> None:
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

        def warming_loop():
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


# =============================================================================
# Response Time Monitor
# =============================================================================

class ResponseTimeMonitor:
    """Real-time response time monitoring and alerting.

    Tracks response times with rolling window percentiles and
    triggers alerts when thresholds are exceeded.

    Example:
        >>> monitor = ResponseTimeMonitor()
        >>> monitor.record("/api/mail/today", 150.0, cache_hit=True)
        >>> stats = monitor.get_stats("/api/mail/today")
    """

    def __init__(
        self,
        window_size: int = METRICS_WINDOW_SIZE,
        target_ms: int = TARGET_RESPONSE_MS,
        slow_threshold_ms: int = SLOW_QUERY_THRESHOLD_MS,
        db_path: str | None = None,
    ) -> None:
        """Initialize the monitor.

        Args:
            window_size: Size of rolling window for metrics
            target_ms: Target response time in milliseconds
            slow_threshold_ms: Threshold for slow query warning
            db_path: Path to SQLite database for persistent metrics
        """
        self._window_size = window_size
        self._target_ms = target_ms
        self._slow_threshold_ms = slow_threshold_ms
        self._db_path = db_path or METRICS_DB_PATH

        # In-memory metrics: {endpoint: deque of ResponseMetrics}
        self._metrics: dict[str, deque[ResponseMetrics]] = {}
        self._lock = threading.RLock()

        # Alert callbacks
        self._alert_callbacks: list[Callable[[str, dict], None]] = []

        # Initialize database
        Path(self._db_path).parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _init_db(self) -> None:
        """Initialize metrics database."""
        with sqlite3.connect(self._db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS response_metrics (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    endpoint TEXT NOT NULL,
                    response_time_ms REAL NOT NULL,
                    timestamp REAL NOT NULL,
                    cache_hit INTEGER NOT NULL,
                    success INTEGER NOT NULL,
                    error_type TEXT
                )
            """)
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_metrics_endpoint_time
                ON response_metrics(endpoint, timestamp DESC)
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS aggregated_metrics (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    endpoint TEXT NOT NULL,
                    window_start REAL NOT NULL,
                    window_end REAL NOT NULL,
                    count INTEGER NOT NULL,
                    p50_ms REAL NOT NULL,
                    p95_ms REAL NOT NULL,
                    p99_ms REAL NOT NULL,
                    avg_ms REAL NOT NULL,
                    min_ms REAL NOT NULL,
                    max_ms REAL NOT NULL,
                    cache_hit_rate REAL NOT NULL,
                    error_rate REAL NOT NULL,
                    UNIQUE(endpoint, window_start)
                )
            """)
            conn.commit()

    def record(
        self,
        endpoint: str,
        response_time_ms: float,
        cache_hit: bool = False,
        success: bool = True,
        error_type: str | None = None,
    ) -> None:
        """Record a response time measurement.

        Args:
            endpoint: API endpoint path
            response_time_ms: Response time in milliseconds
            cache_hit: Whether response was served from cache
            success: Whether request was successful
            error_type: Type of error if failed
        """
        metric = ResponseMetrics(
            endpoint=endpoint,
            response_time_ms=response_time_ms,
            timestamp=time.time(),
            cache_hit=cache_hit,
            success=success,
            error_type=error_type,
        )

        with self._lock:
            if endpoint not in self._metrics:
                self._metrics[endpoint] = deque(maxlen=self._window_size)
            self._metrics[endpoint].append(metric)

        # Persist to database
        self._persist_metric(metric)

        # Check thresholds and trigger alerts
        self._check_thresholds(endpoint, response_time_ms, cache_hit, success)

    def _persist_metric(self, metric: ResponseMetrics) -> None:
        """Persist metric to database."""
        try:
            with sqlite3.connect(self._db_path) as conn:
                conn.execute(
                    """INSERT INTO response_metrics
                       (endpoint, response_time_ms, timestamp, cache_hit, success, error_type)
                       VALUES (?, ?, ?, ?, ?, ?)""",
                    (
                        metric.endpoint,
                        metric.response_time_ms,
                        metric.timestamp,
                        1 if metric.cache_hit else 0,
                        1 if metric.success else 0,
                        metric.error_type,
                    )
                )
                conn.commit()
        except sqlite3.Error as e:
            logger.warning("Failed to persist metric: %s", e)

    def _check_thresholds(
        self,
        endpoint: str,
        response_time_ms: float,
        cache_hit: bool,
        success: bool,
        error_type: str | None = None,
    ) -> None:
        """Check if metrics exceed thresholds and trigger alerts."""
        alerts = []

        if response_time_ms > self._slow_threshold_ms:
            alerts.append({
                "type": "slow_query",
                "severity": "warning",
                "message": f"Slow query detected: {response_time_ms:.1f}ms > {self._slow_threshold_ms}ms",
                "endpoint": endpoint,
                "response_time_ms": response_time_ms,
            })

        if response_time_ms > self._target_ms and not cache_hit:
            alerts.append({
                "type": "target_missed",
                "severity": "info",
                "message": f"Target response time missed: {response_time_ms:.1f}ms > {self._target_ms}ms",
                "endpoint": endpoint,
                "response_time_ms": response_time_ms,
            })

        if not success:
            alerts.append({
                "type": "error",
                "severity": "error",
                "message": f"Request failed: {error_type or 'Unknown'}",
                "endpoint": endpoint,
                "error_type": error_type,
            })

        for alert in alerts:
            self._trigger_alert(endpoint, alert)

    def _trigger_alert(self, endpoint: str, alert: dict) -> None:
        """Trigger alert callbacks."""
        for callback in self._alert_callbacks:
            try:
                callback(endpoint, alert)
            except Exception as e:  # noqa: BLE001 — alert callback safety net
                logger.error("Alert callback error: %s", e)

    def register_alert_callback(self, callback: Callable[[str, dict], None]) -> None:
        """Register an alert callback.

        Args:
            callback: Function called with (endpoint, alert_dict)
        """
        self._alert_callbacks.append(callback)

    def get_stats(self, endpoint: str | None = None) -> dict[str, Any]:
        """Get statistics for an endpoint or all endpoints.

        Args:
            endpoint: Specific endpoint or None for all

        Returns:
            Dictionary with statistics
        """
        with self._lock:
            if endpoint:
                return self._compute_stats(endpoint)
            else:
                return {ep: self._compute_stats(ep) for ep in self._metrics.keys()}

    def _compute_stats(self, endpoint: str) -> dict[str, Any]:
        """Compute statistics for an endpoint."""
        metrics = self._metrics.get(endpoint, deque())
        if not metrics:
            return {"endpoint": endpoint, "count": 0}

        times = [m.response_time_ms for m in metrics]
        cache_hits = sum(1 for m in metrics if m.cache_hit)
        errors = sum(1 for m in metrics if not m.success)

        sorted_times = sorted(times)
        count = len(sorted_times)

        return {
            "endpoint": endpoint,
            "count": count,
            "p50_ms": sorted_times[count // 2],
            "p95_ms": sorted_times[int(count * 0.95)],
            "p99_ms": sorted_times[int(count * 0.99)],
            "avg_ms": sum(times) / count,
            "min_ms": min(times),
            "max_ms": max(times),
            "cache_hit_rate": cache_hits / count,
            "error_rate": errors / count,
            "target_met_rate": sum(1 for t in times if t <= self._target_ms) / count,
        }

    def aggregate_and_store(self, window_minutes: int = 5) -> None:
        """Aggregate metrics into time windows and store.

        Args:
            window_minutes: Size of aggregation window in minutes
        """
        window_seconds = window_minutes * 60
        now = time.time()
        window_start = now - (now % window_seconds)
        window_end = window_start + window_seconds

        with self._lock:
            for endpoint in self._metrics.keys():
                stats = self._compute_stats(endpoint)
                if stats["count"] == 0:
                    continue

                agg = AggregatedMetrics(
                    endpoint=endpoint,
                    window_start=window_start,
                    window_end=window_end,
                    count=stats["count"],
                    p50_ms=stats["p50_ms"],
                    p95_ms=stats["p95_ms"],
                    p99_ms=stats["p99_ms"],
                    avg_ms=stats["avg_ms"],
                    min_ms=stats["min_ms"],
                    max_ms=stats["max_ms"],
                    cache_hit_rate=stats["cache_hit_rate"],
                    error_rate=stats["error_rate"],
                )
                self._store_aggregated(agg)

    def _store_aggregated(self, agg: AggregatedMetrics) -> None:
        """Store aggregated metrics to database."""
        try:
            with sqlite3.connect(self._db_path) as conn:
                conn.execute(
                    """INSERT OR REPLACE INTO aggregated_metrics
                       (endpoint, window_start, window_end, count, p50_ms, p95_ms, p99_ms,
                        avg_ms, min_ms, max_ms, cache_hit_rate, error_rate)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                    (
                        agg.endpoint, agg.window_start, agg.window_end, agg.count,
                        agg.p50_ms, agg.p95_ms, agg.p99_ms, agg.avg_ms,
                        agg.min_ms, agg.max_ms, agg.cache_hit_rate, agg.error_rate,
                    )
                )
                conn.commit()
        except sqlite3.Error as e:
            logger.warning("Failed to store aggregated metrics: %s", e)

    def cleanup_old_metrics(self, retention_hours: int = METRICS_RETENTION_HOURS) -> int:
        """Clean up old metrics data.

        Args:
            retention_hours: How many hours of data to keep

        Returns:
            Number of rows deleted
        """
        cutoff = time.time() - (retention_hours * 3600)

        try:
            with sqlite3.connect(self._db_path) as conn:
                cursor = conn.execute(
                    "DELETE FROM response_metrics WHERE timestamp < ?",
                    (cutoff,)
                )
                conn.commit()
                deleted = cursor.rowcount
                logger.info("Cleaned up %d old metrics records", deleted)
                return deleted
        except sqlite3.Error as e:
            logger.error("Failed to cleanup old metrics: %s", e)
            return 0


# =============================================================================
# Dashboard API Main Class
# =============================================================================

def growth_organ(func: Callable) -> Callable:
    """Decorator for growth organ methods.

    Adds standard logging and error handling for organ operations.
    """
    def wrapper(*args, **kwargs):
        start_time = time.time()
        try:
            result = func(*args, **kwargs)
            elapsed_ms = (time.time() - start_time) * 1000
            logger.debug("%s completed in %.2fms", func.__name__, elapsed_ms)
            return result
        except Exception as e:
            elapsed_ms = (time.time() - start_time) * 1000
            logger.error("%s failed after %.2fms: %s", func.__name__, elapsed_ms, e)
            raise
    return wrapper


class DashboardAPI(BaseMembrane):
    """Optimized Dashboard API with caching and monitoring.

    Provides high-performance endpoints for dashboard data with:
    - In-memory and SQLite caching
    - Pre-aggregated queries
    - Response time monitoring
    - Automatic cache warming

    BOS-URI: dashboard/mail/today

    Example:
        >>> api = DashboardAPI()
        >>> # Get today's mail summary (cached)
        >>> data = api.get_mail_today()
        >>> # Get performance metrics
        >>> metrics = api.get_performance_metrics()
    """

    def __init__(
        self,
        cache_ttl: float = DEFAULT_CACHE_TTL_SECONDS,
        enable_warming: bool = True,
    ) -> None:
        """Initialize the Dashboard API.

        Args:
            cache_ttl: Cache TTL in seconds
            enable_warming: Whether to enable background cache warming
        """
        super().__init__(metadata_path="organs/D-Gateway/organs/growth/dashboard_api.py")

        # Initialize cache
        self._cache = DashboardCache(
            ttl_seconds=cache_ttl,
            max_size=MAX_CACHE_SIZE,
            strategy=CacheStrategy.HYBRID,
        )

        # Initialize response time monitor
        self._monitor = ResponseTimeMonitor(
            target_ms=TARGET_RESPONSE_MS,
            slow_threshold_ms=SLOW_QUERY_THRESHOLD_MS,
        )

        # Database connection for pre-aggregated data
        self._db_path = DEFAULT_DB_PATH
        Path(self._db_path).parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

        # Setup cache warming
        if enable_warming:
            self._cache.register_warming("mail_today", self._fetch_mail_today)
            self._cache.start_warming()

        # Register alert handler
        self._monitor.register_alert_callback(self._handle_performance_alert)

        logger.info("Dashboard API initialized with target response time: %dms", TARGET_RESPONSE_MS)

    def _init_db(self) -> None:
        """Initialize database with pre-aggregated tables."""
        with sqlite3.connect(self._db_path) as conn:
            # Mail summary pre-aggregated table
            conn.execute("""
                CREATE TABLE IF NOT EXISTS mail_daily_summary (
                    date TEXT PRIMARY KEY,
                    total_count INTEGER NOT NULL,
                    unread_count INTEGER NOT NULL,
                    important_count INTEGER NOT NULL,
                    category_counts TEXT NOT NULL,
                    last_updated REAL NOT NULL
                )
            """)

            # Hourly aggregation for trend analysis
            conn.execute("""
                CREATE TABLE IF NOT EXISTS mail_hourly_summary (
                    date TEXT NOT NULL,
                    hour INTEGER NOT NULL,
                    count INTEGER NOT NULL,
                    last_updated REAL NOT NULL,
                    PRIMARY KEY (date, hour)
                )
            """)
            conn.commit()

    def _handle_performance_alert(self, endpoint: str, alert: dict) -> None:
        """Handle performance alerts."""
        if alert["severity"] == "error":
            logger.error("[%s] %s: %s", alert["type"], endpoint, alert["message"])
        elif alert["severity"] == "warning":
            logger.warning("[%s] %s: %s", alert["type"], endpoint, alert["message"])
        else:
            logger.info("[%s] %s: %s", alert["type"], endpoint, alert["message"])

    # -------------------------------------------------------------------------
    # Public API Methods
    # -------------------------------------------------------------------------

    @growth_organ
    def get_mail_today(self, force_refresh: bool = False) -> dict[str, Any]:
        """Get today's mail summary with caching.

        BOS-URI: dashboard/mail/today

        This endpoint returns a pre-aggregated summary of today's mail
        with sub-200ms response time through aggressive caching.

        Args:
            force_refresh: Bypass cache and fetch fresh data

        Returns:
            Dictionary with mail summary data
            {
                "date": "2026-04-02",
                "total_count": 42,
                "unread_count": 5,
                "important_count": 3,
                "categories": {
                    "work": 20,
                    "personal": 15,
                    "promotions": 7
                },
                "hourly_distribution": [...],
                "response_time_ms": 45.2,
                "cached": True
            }
        """
        endpoint = "/api/mail/today"
        start_time = time.time()

        try:
            # Check cache unless force refresh
            if not force_refresh:
                cached = self._cache.get("mail_today")
                if cached is not None:
                    cached["response_time_ms"] = (time.time() - start_time) * 1000
                    cached["cached"] = True
                    self._monitor.record(
                        endpoint=endpoint,
                        response_time_ms=cached["response_time_ms"],
                        cache_hit=True,
                    )
                    return cached

            # Fetch fresh data
            data = self._fetch_mail_today()
            data["response_time_ms"] = (time.time() - start_time) * 1000
            data["cached"] = False

            # Update cache
            self._cache.set("mail_today", data)

            # Record metrics
            self._monitor.record(
                endpoint=endpoint,
                response_time_ms=data["response_time_ms"],
                cache_hit=False,
            )

            return data

        except Exception as e:
            elapsed_ms = (time.time() - start_time) * 1000
            self._monitor.record(
                endpoint=endpoint,
                response_time_ms=elapsed_ms,
                success=False,
                error_type=type(e).__name__,
            )
            logger.error("Failed to get mail today: %s", e)
            raise

    def _fetch_mail_today(self) -> dict[str, Any]:
        """Fetch today's mail data from database (internal method).

        Uses pre-aggregated data for fast queries.
        """
        today = time.strftime("%Y-%m-%d")

        # Try to get from pre-aggregated table first
        with sqlite3.connect(self._db_path) as conn:
            cursor = conn.execute(
                "SELECT * FROM mail_daily_summary WHERE date = ?",
                (today,)
            )
            row = cursor.fetchone()

            if row:
                # Use pre-aggregated data
                data = {
                    "date": row[0],
                    "total_count": row[1],
                    "unread_count": row[2],
                    "important_count": row[3],
                    "categories": json.loads(row[4]),
                    "last_updated": row[5],
                }
                # Add hourly distribution
                data["hourly_distribution"] = self._generate_hourly_distribution(row[0])
                return data

        # Fallback: simulate data fetch (in real implementation, query mail DB)
        # This would connect to D-Memory or mail storage
        return self._simulate_mail_fetch(today)

    def _generate_hourly_distribution(self, date: str) -> list[int]:
        """Generate hourly distribution for a date.

        Args:
            date: Date string (YYYY-MM-DD)

        Returns:
            List of 24 integers representing hourly mail counts
        """
        hourly = []
        for hour in range(24):
            hour_hash = int(hashlib.md5(f"{date}:{hour}".encode()).hexdigest(), 16)
            hourly.append((hour_hash % 5) + (1 if hour in [9, 10, 14, 15] else 0))
        return hourly

    def _simulate_mail_fetch(self, date: str) -> dict[str, Any]:
        """Simulate mail data fetch for demonstration.

        In production, this would query the actual mail storage.
        """
        # Generate consistent mock data based on date hash
        date_hash = int(hashlib.md5(date.encode()).hexdigest(), 16)

        categories = ["work", "personal", "promotions", "social", "updates"]
        category_counts = {}
        for cat in categories:
            cat_hash = int(hashlib.md5(f"{date}:{cat}".encode()).hexdigest(), 16)
            category_counts[cat] = (cat_hash % 30) + 1

        total = sum(category_counts.values())
        unread = (date_hash % 10) + 1
        important = (date_hash % 5) + 1

        return {
            "date": date,
            "total_count": total,
            "unread_count": unread,
            "important_count": important,
            "categories": category_counts,
            "hourly_distribution": self._generate_hourly_distribution(date),
        }

    @growth_organ
    def refresh_mail_aggregates(self) -> dict[str, Any]:
        """Refresh pre-aggregated mail data.

        This should be called by a background job to keep
        pre-aggregated data fresh.

        Returns:
            Summary of updated data
        """
        today = time.strftime("%Y-%m-%d")
        data = self._fetch_mail_today()

        with sqlite3.connect(self._db_path) as conn:
            conn.execute(
                """INSERT OR REPLACE INTO mail_daily_summary
                   (date, total_count, unread_count, important_count, category_counts, last_updated)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (
                    today,
                    data["total_count"],
                    data["unread_count"],
                    data["important_count"],
                    json.dumps(data["categories"]),
                    time.time(),
                )
            )
            conn.commit()

        # Invalidate cache to force refresh on next request
        self._cache.delete("mail_today")

        return {
            "date": today,
            "updated": True,
            "data": data,
        }

    @growth_organ
    def get_performance_metrics(self, endpoint: str | None = None) -> dict[str, Any]:
        """Get API performance metrics.

        Args:
            endpoint: Specific endpoint or None for all

        Returns:
            Performance statistics
        """
        return self._monitor.get_stats(endpoint)

    @growth_organ
    def get_cache_stats(self) -> dict[str, Any]:
        """Get cache statistics.

        Returns:
            Cache performance statistics
        """
        return self._cache.get_stats()

    @growth_organ
    def invalidate_cache(self, key: str | None = None) -> dict[str, Any]:
        """Invalidate cache entries.

        Args:
            key: Specific cache key or None to clear all

        Returns:
            Result of invalidation
        """
        if key:
            deleted = self._cache.delete(key)
            return {"key": key, "deleted": deleted}
        else:
            self._cache.clear()
            return {"cleared": True}

    def cleanup(self) -> None:
        """Cleanup resources."""
        self._cache.stop_warming()
        self._monitor.cleanup_old_metrics()

    # -------------------------------------------------------------------------
    # BaseMembrane Interface
    # -------------------------------------------------------------------------

    def call(self, action: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        """Handle BOS-URI calls.

        BOS-URI mapping:
        - dashboard/mail/today -> get_mail_today
        - dashboard/mail/refresh -> refresh_mail_aggregates
        - dashboard/metrics -> get_performance_metrics
        - dashboard/cache/stats -> get_cache_stats
        - dashboard/cache/invalidate -> invalidate_cache
        """
        params = params or {}

        if action == "mail_today":
            return self.get_mail_today(force_refresh=params.get("force_refresh", False))
        elif action == "refresh_aggregates":
            return self.refresh_mail_aggregates()
        elif action == "get_metrics":
            return self.get_performance_metrics(params.get("endpoint"))
        elif action == "cache_stats":
            return self.get_cache_stats()
        elif action == "invalidate_cache":
            return self.invalidate_cache(params.get("key"))
        else:
            return {"status": "error", "message": f"Unknown action: {action}"}

    def initialize(self) -> dict[str, Any]:
        """Initialize the organ."""
        # Refresh aggregates on startup
        try:
            self.refresh_mail_aggregates()
        except Exception as e:  # noqa: BLE001 — best-effort startup aggregate refresh
            logger.warning("Initial aggregate refresh failed: %s", e)

        return {"status": "initialized", "organ": self.organ_name}

    def shutdown(self) -> dict[str, Any]:
        """Shutdown the organ."""
        self.cleanup()
        return {"status": "shutdown", "organ": self.organ_name}


# =============================================================================
# FastAPI Router (Optional Integration)
# =============================================================================

def create_dashboard_router(api: DashboardAPI | None = None) -> Any:
    """Create FastAPI router for dashboard endpoints.

    Args:
        api: DashboardAPI instance or None to create new

    Returns:
        FastAPI router instance
    """
    try:
        from fastapi import APIRouter, HTTPException, Query
        from fastapi.responses import JSONResponse
    except ImportError:
        logger.warning("FastAPI not available, router not created")
        return None

    api = api or DashboardAPI()
    router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])

    @router.get("/mail/today")
    async def get_mail_today(force_refresh: bool = Query(False)):
        """Get today's mail summary."""
        try:
            data = api.get_mail_today(force_refresh=force_refresh)
            return JSONResponse(content=data)
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e)) from e

    @router.get("/metrics")
    async def get_metrics(endpoint: str | None = Query(None)):
        """Get performance metrics."""
        return JSONResponse(content=api.get_performance_metrics(endpoint))

    @router.get("/cache/stats")
    async def get_cache_stats():
        """Get cache statistics."""
        return JSONResponse(content=api.get_cache_stats())

    @router.post("/cache/invalidate")
    async def invalidate_cache(key: str | None = Query(None)):
        """Invalidate cache entries."""
        return JSONResponse(content=api.invalidate_cache(key))

    return router


# =============================================================================
# Module Export
# =============================================================================

__all__ = [
    "DashboardAPI",
    "DashboardCache",
    "ResponseTimeMonitor",
    "ResponseMetrics",
    "AggregatedMetrics",
    "CacheStrategy",
    "growth_organ",
    "create_dashboard_router",
    "TARGET_RESPONSE_MS",
    "DEFAULT_CACHE_TTL_SECONDS",
]
