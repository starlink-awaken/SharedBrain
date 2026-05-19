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
# Anomaly Detector ≡ Module
# 内涵 ≝ {Anomaly, Detector}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, AnomalyDetector)}
# 功能 ⊢ {Anomaly_Detector, Init_Anomaly, Validate_Detector}
# =============================================================================

"""
---
Type: Organ
Layer: L4
Domain: D-Monitoring
Status: ACTIVE
Updated: 2026-03-17
Authority: 5
Keywords: [monitoring, anomaly, detection, statistics, trends, alerting]
---

Statistical anomaly detection for metric monitoring.

Provides intelligent anomaly detection capabilities:
- Statistical anomaly detection (z-score, IQR)
- Trend analysis and forecasting
- Dynamic threshold-based alerting
- Multi-dimensional anomaly scoring
- Adaptive baseline computation
"""


import json
import logging
import sqlite3
import statistics
import time
from collections import deque
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import TYPE_CHECKING

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
from nucleus.Z_Microkernel.utilities.sqlite_utils import managed_connection

if TYPE_CHECKING:
    pass

logger = logging.getLogger(__name__)

# Database schema for anomaly history
_DDL = """
CREATE TABLE IF NOT EXISTS anomaly_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    endpoint TEXT NOT NULL,
    anomaly_type TEXT NOT NULL,
    severity TEXT NOT NULL,
    score REAL NOT NULL,
    baseline REAL NOT NULL,
    observed REAL NOT NULL,
    detected_at REAL NOT NULL,
    resolved_at REAL,
    context TEXT
);

CREATE INDEX IF NOT EXISTS idx_anomaly_history_endpoint
ON anomaly_history(endpoint, detected_at DESC);

CREATE TABLE IF NOT EXISTS baselines (
    endpoint TEXT NOT NULL,
    metric_name TEXT NOT NULL,
    baseline_value REAL NOT NULL,
    std_dev REAL NOT NULL,
    sample_count INTEGER NOT NULL,
    computed_at REAL NOT NULL,
    PRIMARY KEY (endpoint, metric_name)
);

CREATE TABLE IF NOT EXISTS trend_data (
    endpoint TEXT NOT NULL,
    metric_name TEXT NOT NULL,
    timestamp REAL NOT NULL,
    value REAL NOT NULL,
    PRIMARY KEY (endpoint, metric_name, timestamp)
);

CREATE INDEX IF NOT EXISTS idx_trend_data_endpoint
ON trend_data(endpoint, metric_name, timestamp DESC);
"""


class AnomalyType(Enum):
    """Types of anomalies that can be detected."""

    SPIKE = "spike"  # Sudden increase in value
    DROP = "drop"  # Sudden decrease in value
    DRIFT = "drift"  # Gradual change from baseline
    PATTERN = "pattern"  # Unusual pattern detection
    OUTLIER = "outlier"  # Statistical outlier


class AnomalySeverity(Enum):
    """Severity levels for anomalies."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class AnomalyEvent:
    """An anomaly detection event."""

    endpoint: str
    anomaly_type: AnomalyType
    severity: AnomalySeverity
    score: float  # 0.0 to 1.0
    baseline: float
    observed: float
    detected_at: float
    context: dict[str, str] | None = None
    resolved_at: float | None = None

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "endpoint": self.endpoint,
            "anomaly_type": self.anomaly_type.value,
            "severity": self.severity.value,
            "score": self.score,
            "baseline": self.baseline,
            "observed": self.observed,
            "detected_at": self.detected_at,
            "context": self.context,
            "resolved_at": self.resolved_at,
        }


@dataclass
class AnomalyConfig:
    """Configuration for anomaly detection.

    Attributes:
        db_path: Path to SQLite database
        baseline_window: Window size for baseline computation (seconds)
        min_samples: Minimum samples required for baseline
        zscore_threshold: Z-score threshold for outlier detection
        iqr_multiplier: IQR multiplier for outlier detection
        trend_window: Window for trend analysis (seconds)
        spike_threshold: Multiplier for spike detection
        drop_threshold: Multiplier for drop detection
        drift_threshold: Threshold for drift detection
    """

    db_path: str = "data/db/organs/monitoring/anomaly.db"
    baseline_window: int = 3600  # 1 hour
    min_samples: int = 30
    zscore_threshold: float = 3.0
    iqr_multiplier: float = 1.5
    trend_window: int = 7200  # 2 hours
    spike_threshold: float = 2.0
    drop_threshold: float = 0.5
    drift_threshold: float = 0.3


class AnomalyDetector(BaseMembrane):
    """Statistical anomaly detection for B-OS metrics.

    Detects anomalies in latency, error rates, and other metrics using
    statistical methods and trend analysis.

    Example:
        >>> detector = AnomalyDetector()
        >>> anomaly = detector.detect_latency_anomaly(
        ...     "bos://D-Memory/store",
        ...     latency_ms=5000.0
        ... )
        >>> if anomaly:
        ...     print(f"Anomaly detected: {anomaly.severity}")
    """

    def __init__(self, config: AnomalyConfig | None = None) -> None:
        """Initialize the anomaly detector.

        Args:
            config: Anomaly detection configuration. If None, uses defaults.
        """
        super().__init__(metadata_path="organs/D-Monitoring/organs/anomaly_detector.py")
        self._config = config or AnomalyConfig()
        self._db_path = self._config.db_path
        Path(self._db_path).parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

        # In-memory caches for fast computation
        self._baseline_cache: dict[str, dict[str, tuple[float, float]]] = {}
        self._trend_cache: dict[str, deque[tuple[float, float]]] = {}

    # ------------------------------------------------------------------
    # Database initialization
    # ------------------------------------------------------------------

    def _init_db(self) -> None:
        """Initialize the database schema."""
        with managed_connection(sqlite3.connect(self._db_path)) as conn:
            conn.executescript(_DDL)

    def _conn(self) -> object:
        """Get a managed database connection."""
        return managed_connection(sqlite3.connect(self._db_path))

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def detect_latency_anomaly(
        self,
        endpoint: str,
        latency_ms: float,
    ) -> AnomalyEvent | None:
        """Detect anomalies in latency metrics.

        Args:
            endpoint: The endpoint being monitored
            latency_ms: Current latency value in milliseconds

        Returns:
            AnomalyEvent if an anomaly is detected, None otherwise
        """
        baseline, std_dev = self._get_baseline(endpoint, "latency_p95")
        if std_dev == 0:
            return None

        # Z-score based outlier detection
        zscore = abs(latency_ms - baseline) / std_dev if std_dev > 0 else 0

        if zscore > self._config.zscore_threshold:
            return AnomalyEvent(
                endpoint=endpoint,
                anomaly_type=AnomalyType.OUTLIER,
                severity=self._score_to_severity(zscore / self._config.zscore_threshold),
                score=min(zscore / self._config.zscore_threshold, 1.0),
                baseline=baseline,
                observed=latency_ms,
                detected_at=time.time(),
                context={"metric": "latency_p95", "zscore": f"{zscore:.2f}"},
            )

        # Spike detection
        if latency_ms > baseline * self._config.spike_threshold:
            return AnomalyEvent(
                endpoint=endpoint,
                anomaly_type=AnomalyType.SPIKE,
                severity=AnomalySeverity.HIGH,
                score=min(latency_ms / (baseline * self._config.spike_threshold), 1.0),
                baseline=baseline,
                observed=latency_ms,
                detected_at=time.time(),
                context={"metric": "latency_p95", "spike_ratio": f"{latency_ms / baseline:.2f}"},
            )

        # Drop detection (unexpectedly low latency)
        if latency_ms < baseline * self._config.drop_threshold:
            return AnomalyEvent(
                endpoint=endpoint,
                anomaly_type=AnomalyType.DROP,
                severity=AnomalySeverity.LOW,
                score=min((baseline - latency_ms) / baseline, 1.0),
                baseline=baseline,
                observed=latency_ms,
                detected_at=time.time(),
                context={"metric": "latency_p95", "drop_ratio": f"{latency_ms / baseline:.2f}"},
            )

        return None

    def detect_error_rate_anomaly(
        self,
        endpoint: str,
        error_rate: float,
    ) -> AnomalyEvent | None:
        """Detect anomalies in error rate metrics.

        Args:
            endpoint: The endpoint being monitored
            error_rate: Current error rate (0.0 to 1.0)

        Returns:
            AnomalyEvent if an anomaly is detected, None otherwise
        """
        baseline, std_dev = self._get_baseline(endpoint, "error_rate")
        if std_dev == 0:
            return None

        # Error rate spike detection
        if error_rate > baseline + std_dev * self._config.zscore_threshold:
            severity = AnomalySeverity.CRITICAL if error_rate > 0.1 else AnomalySeverity.HIGH
            return AnomalyEvent(
                endpoint=endpoint,
                anomaly_type=AnomalyType.SPIKE,
                severity=severity,
                score=min(error_rate, 1.0),
                baseline=baseline,
                observed=error_rate,
                detected_at=time.time(),
                context={"metric": "error_rate", "baseline_error_rate": f"{baseline:.3f}"},
            )

        return None

    def detect_trend_anomaly(
        self,
        endpoint: str,
        metric_name: str,
    ) -> AnomalyEvent | None:
        """Detect trend-based anomalies.

        Analyzes the trend of a metric over time and detects gradual
        changes (drift) or unusual patterns.

        Args:
            endpoint: The endpoint being monitored
            metric_name: Name of the metric to analyze

        Returns:
            AnomalyEvent if a trend anomaly is detected, None otherwise
        """
        trend_data = self._get_trend_data(endpoint, metric_name)
        if len(trend_data) < self._config.min_samples:
            return None

        # Compute linear regression
        timestamps = [t for t, _ in trend_data]
        values = [v for _, v in trend_data]

        # Simple linear regression
        n = len(values)
        sum_x = sum(timestamps)
        sum_y = sum(values)
        sum_xy = sum(t * v for t, v in trend_data)
        sum_x2 = sum(t * t for t in timestamps)

        # Calculate slope
        denominator = n * sum_x2 - sum_x * sum_x
        if denominator == 0:
            return None

        slope = (n * sum_xy - sum_x * sum_y) / denominator

        # Detect drift: significant slope
        if abs(slope) > self._config.drift_threshold:
            trend_type = "increasing" if slope > 0 else "decreasing"
            return AnomalyEvent(
                endpoint=endpoint,
                anomaly_type=AnomalyType.DRIFT,
                severity=AnomalySeverity.MEDIUM,
                score=min(abs(slope) / self._config.drift_threshold, 1.0),
                baseline=0.0,
                observed=slope,
                detected_at=time.time(),
                context={
                    "metric": metric_name,
                    "trend": trend_type,
                    "slope": f"{slope:.4f}",
                },
            )

        return None

    def record_observation(
        self,
        endpoint: str,
        metric_name: str,
        value: float,
    ) -> None:
        """Record a metric observation for trend analysis.

        Args:
            endpoint: The endpoint being monitored
            metric_name: Name of the metric
            value: Metric value
        """
        now = time.time()

        # Store in database
        with self._conn() as conn:
            conn.execute(
                "INSERT OR REPLACE INTO trend_data "
                "(endpoint, metric_name, timestamp, value) VALUES (?, ?, ?, ?)",
                (endpoint, metric_name, now, value),
            )

        # Update in-memory cache
        cache_key = f"{endpoint}:{metric_name}"
        if cache_key not in self._trend_cache:
            self._trend_cache[cache_key] = deque(maxlen=1000)
        self._trend_cache[cache_key].append((now, value))

        # Periodically update baselines
        self._update_baseline(endpoint, metric_name)

    def get_anomaly_history(
        self,
        endpoint: str | None = None,
        limit: int = 100,
    ) -> list[AnomalyEvent]:
        """Get historical anomaly events.

        Args:
            endpoint: Optional endpoint filter
            limit: Maximum number of events to return

        Returns:
            List of AnomalyEvent objects
        """
        with self._conn() as conn:
            if endpoint:
                rows = conn.execute(
                    "SELECT endpoint, anomaly_type, severity, score, baseline, "
                    "observed, detected_at, resolved_at, context "
                    "FROM anomaly_history "
                    "WHERE endpoint = ? "
                    "ORDER BY detected_at DESC "
                    "LIMIT ?",
                    (endpoint, limit),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT endpoint, anomaly_type, severity, score, baseline, "
                    "observed, detected_at, resolved_at, context "
                    "FROM anomaly_history "
                    "ORDER BY detected_at DESC "
                    "LIMIT ?",
                    (limit,),
                ).fetchall()

        return [
            AnomalyEvent(
                endpoint=row[0],
                anomaly_type=AnomalyType(row[1]),
                severity=AnomalySeverity(row[2]),
                score=row[3],
                baseline=row[4],
                observed=row[5],
                detected_at=row[6],
                resolved_at=row[7],
                context=json.loads(row[8]) if row[8] else None,
            )
            for row in rows
        ]

    def resolve_anomaly(self, anomaly_id: int) -> None:
        """Mark an anomaly as resolved.

        Args:
            anomaly_id: The ID of the anomaly to resolve
        """
        with self._conn() as conn:
            conn.execute(
                "UPDATE anomaly_history SET resolved_at = ? WHERE id = ?",
                (time.time(), anomaly_id),
            )

    # ------------------------------------------------------------------
    # Private methods
    # ------------------------------------------------------------------

    def _get_baseline(
        self,
        endpoint: str,
        metric_name: str,
    ) -> tuple[float, float]:
        """Get baseline and standard deviation for a metric.

        Args:
            endpoint: The endpoint being monitored
            metric_name: Name of the metric

        Returns:
            Tuple of (baseline, std_dev)
        """
        cache_key = f"{endpoint}:{metric_name}"

        # Check cache first
        if cache_key in self._baseline_cache:
            baseline, std_dev, computed_at = self._baseline_cache[cache_key]
            if time.time() - computed_at < 300:  # Cache for 5 minutes
                return baseline, std_dev

        # Compute from database
        window_start = time.time() - self._config.baseline_window

        with self._conn() as conn:
            rows = conn.execute(
                "SELECT value FROM trend_data "
                "WHERE endpoint = ? AND metric_name = ? AND timestamp >= ? "
                "ORDER BY timestamp DESC",
                (endpoint, metric_name, window_start),
            ).fetchall()

        if len(rows) < self._config.min_samples:
            # Not enough data - return default baseline
            return 0.0, 0.0

        values = [row[0] for row in rows]

        # Compute baseline using median (more robust to outliers)
        baseline = statistics.median(values)
        std_dev = statistics.stdev(values) if len(values) > 1 else 0.0

        # Cache the result
        self._baseline_cache[cache_key] = (baseline, std_dev, time.time())

        return baseline, std_dev

    def _get_trend_data(
        self,
        endpoint: str,
        metric_name: str,
    ) -> list[tuple[float, float]]:
        """Get trend data for a metric.

        Args:
            endpoint: The endpoint being monitored
            metric_name: Name of the metric

        Returns:
            List of (timestamp, value) tuples
        """
        window_start = time.time() - self._config.trend_window

        # Try in-memory cache first
        cache_key = f"{endpoint}:{metric_name}"
        if cache_key in self._trend_cache:
            cached = [(t, v) for t, v in self._trend_cache[cache_key] if t >= window_start]
            if len(cached) >= self._config.min_samples:
                return cached

        # Fall back to database
        with self._conn() as conn:
            rows = conn.execute(
                "SELECT timestamp, value FROM trend_data "
                "WHERE endpoint = ? AND metric_name = ? AND timestamp >= ? "
                "ORDER BY timestamp ASC",
                (endpoint, metric_name, window_start),
            ).fetchall()

        return list(rows)

    def _update_baseline(
        self,
        endpoint: str,
        metric_name: str,
    ) -> None:
        """Update the stored baseline for a metric."""
        baseline, std_dev = self._get_baseline(endpoint, metric_name)
        now = time.time()

        with self._conn() as conn:
            conn.execute(
                "INSERT OR REPLACE INTO baselines "
                "(endpoint, metric_name, baseline_value, std_dev, sample_count, computed_at) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (
                    endpoint,
                    metric_name,
                    baseline,
                    std_dev,
                    self._config.min_samples,
                    now,
                ),
            )

    def _record_anomaly(self, anomaly: AnomalyEvent) -> int:
        """Record an anomaly event in the database.

        Args:
            anomaly: The anomaly event to record

        Returns:
            The ID of the inserted record
        """
        with self._conn() as conn:
            cursor = conn.execute(
                "INSERT INTO anomaly_history "
                "(endpoint, anomaly_type, severity, score, baseline, observed, "
                "detected_at, resolved_at, context) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    anomaly.endpoint,
                    anomaly.anomaly_type.value,
                    anomaly.severity.value,
                    anomaly.score,
                    anomaly.baseline,
                    anomaly.observed,
                    anomaly.detected_at,
                    anomaly.resolved_at,
                    str(anomaly.context) if anomaly.context else None,
                ),
            )
            return cursor.lastrowid

    @staticmethod
    def _score_to_severity(score: float) -> AnomalySeverity:
        """Convert an anomaly score to a severity level.

        Args:
            score: Anomaly score (0.0 to 1.0+)

        Returns:
            AnomalySeverity enum value
        """
        if score >= 2.0:
            return AnomalySeverity.CRITICAL
        elif score >= 1.5:
            return AnomalySeverity.HIGH
        elif score >= 1.0:
            return AnomalySeverity.MEDIUM
        else:
            return AnomalySeverity.LOW

    def compute_iqr_outliers(
        self,
        endpoint: str,
        metric_name: str,
    ) -> list[float]:
        """Compute outliers using IQR (Interquartile Range) method.

        Args:
            endpoint: The endpoint being monitored
            metric_name: Name of the metric

        Returns:
            List of outlier values
        """
        values = [v for _, v in self._get_trend_data(endpoint, metric_name)]

        if len(values) < self._config.min_samples:
            return []

        # Compute quartiles
        sorted_values = sorted(values)
        n = len(sorted_values)

        q1_idx = n // 4
        q3_idx = 3 * n // 4

        q1 = sorted_values[q1_idx]
        q3 = sorted_values[q3_idx]
        iqr = q3 - q1

        # Compute outlier bounds
        lower_bound = q1 - self._config.iqr_multiplier * iqr
        upper_bound = q3 + self._config.iqr_multiplier * iqr

        # Find outliers
        outliers = [v for v in values if v < lower_bound or v > upper_bound]

        return outliers
