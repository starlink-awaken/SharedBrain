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
# Dashboard Metrics ≡ Dashboard
# 内涵 ≝ {Dashboard, Metrics}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, DashboardMetrics)}
# 功能 ⊢ {Dashboard_Metrics, Init_Dashboard, Validate_Metrics}
# =============================================================================

# ---
# domain: D-Gateway
# layer: organ
# status: active
# ---
"""
Dashboard response-time metrics — recording, percentile computation, alerting.

Extracted from dashboard_api.py to reduce module size.
"""


import json
import logging
import sqlite3
import threading
import time
from collections import deque
from collections.abc import Callable
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

# =============================================================================
# Constants
# =============================================================================

TARGET_RESPONSE_MS: int = 200  # Target response time in milliseconds
SLOW_QUERY_THRESHOLD_MS: int = 500  # Threshold for slow query warning
METRICS_WINDOW_SIZE: int = 1000  # Rolling window for latency percentiles
METRICS_RETENTION_HOURS: int = 24  # How long to keep metrics data
METRICS_DB_PATH: str = "data/db/organs/dashboard/response_metrics.db"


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


__all__ = [
    "ResponseMetrics",
    "AggregatedMetrics",
    "ResponseTimeMonitor",
    "TARGET_RESPONSE_MS",
    "SLOW_QUERY_THRESHOLD_MS",
    "METRICS_WINDOW_SIZE",
    "METRICS_RETENTION_HOURS",
    "METRICS_DB_PATH",
]
