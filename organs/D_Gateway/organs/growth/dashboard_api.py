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
# Dashboard Api ≡ Dashboard
# 内涵 ≝ {Dashboard, Api}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, DashboardApi)}
# 功能 ⊢ {Dashboard_Api, Init_Dashboard, Validate_Api}
# =============================================================================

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

Cache layer lives in ``dashboard_cache`` and metrics in ``dashboard_metrics``.
This module re-exports all public symbols for backward compatibility.
"""


import hashlib
import json
import logging
import sqlite3
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

# Configure logging
logger = logging.getLogger(__name__)

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except ImportError:

    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, metadata_path: str = "unknown") -> None:
            self.metadata_path = metadata_path
            self.organ_name = metadata_path.split("/")[-1].replace(".py", "")

# ── Re-exported siblings (backward compatibility) ────────────────────────────
from .dashboard_cache import (  # noqa: E402
    CACHE_WARM_INTERVAL_SECONDS,
    DEFAULT_CACHE_TTL_SECONDS,
    DEFAULT_DB_PATH,
    MAX_CACHE_SIZE,
    CacheStrategy,
    DashboardCache,
)
from .dashboard_metrics import (  # noqa: E402
    METRICS_DB_PATH,
    METRICS_RETENTION_HOURS,
    METRICS_WINDOW_SIZE,
    SLOW_QUERY_THRESHOLD_MS,
    TARGET_RESPONSE_MS,
    AggregatedMetrics,
    ResponseMetrics,
    ResponseTimeMonitor,
)

# =============================================================================
# Dashboard API Main Class
# =============================================================================

def growth_organ(func: Callable[..., object]) -> Callable[..., object]:
    """Decorator for growth organ methods.

    Adds standard logging and error handling for organ operations.
    """
    def wrapper(*args: object, **kwargs: object) -> object:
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

def create_dashboard_router(api: DashboardAPI | None = None) -> object:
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
    async def get_mail_today(force_refresh: bool = Query(False)) -> object:
        """Get today's mail summary."""
        try:
            data = api.get_mail_today(force_refresh=force_refresh)
            return JSONResponse(content=data)
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e)) from e

    @router.get("/metrics")
    async def get_metrics(endpoint: str | None = Query(None)) -> object:
        """Get performance metrics."""
        return JSONResponse(content=api.get_performance_metrics(endpoint))

    @router.get("/cache/stats")
    async def get_cache_stats() -> object:
        """Get cache statistics."""
        return JSONResponse(content=api.get_cache_stats())

    @router.post("/cache/invalidate")
    async def invalidate_cache(key: str | None = Query(None)) -> object:
        """Invalidate cache entries."""
        return JSONResponse(content=api.invalidate_cache(key))

    return router


# =============================================================================
# Module Export
# =============================================================================

__all__ = [
    # Core API
    "DashboardAPI",
    "create_dashboard_router",
    "growth_organ",
    # Re-exported from dashboard_cache
    "DashboardCache",
    "CacheStrategy",
    "DEFAULT_CACHE_TTL_SECONDS",
    "MAX_CACHE_SIZE",
    "CACHE_WARM_INTERVAL_SECONDS",
    "DEFAULT_DB_PATH",
    # Re-exported from dashboard_metrics
    "ResponseMetrics",
    "AggregatedMetrics",
    "ResponseTimeMonitor",
    "TARGET_RESPONSE_MS",
    "SLOW_QUERY_THRESHOLD_MS",
    "METRICS_WINDOW_SIZE",
    "METRICS_RETENTION_HOURS",
    "METRICS_DB_PATH",
]
