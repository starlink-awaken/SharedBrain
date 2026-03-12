"""
---
Type: Organ
Layer: L4
Domain: D-Monitoring
Status: ACTIVE
Updated: 2026-03-08
Authority: 5
Keywords: [alerting, routing, suppression, levels, slo]
---

AlertRouter — evaluates MetricStats and SLOStatus to produce graded Alerts,
applies 5-minute suppression, and routes to the appropriate recipient role.

Alert levels (numeric, comparable):
  INFO = 0, WARNING = 1, CRITICAL = 2, EMERGENCY = 3
"""

from __future__ import annotations

import enum
import sqlite3
import time
from dataclasses import dataclass
from pathlib import Path

from nucleus.Z_Microkernel.utilities.sqlite_utils import managed_connection

try:
    from nucleus.interfaces.trace_context import TraceContext, get_current_trace
    from nucleus.Z_Microkernel.organs.traced_decorator import traced
    _TRACING_AVAILABLE = True
except ImportError:
    _TRACING_AVAILABLE = False
    TraceContext = None  # type: ignore[assignment,misc]
    def get_current_trace():  # type: ignore[misc]
        return None
    def traced(func=None, *, domain=''):  # type: ignore[misc]
        if func is not None:
            return func
        return lambda f: f

from organs.D_Monitoring.organs.metrics_collector import MetricStats
from organs.D_Monitoring.organs.slo_recorder import SLOStatus

try:
    from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
except ImportError:  # pragma: no cover
    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, metadata_path: str = "unknown") -> None:
            self.metadata_path = metadata_path


class AlertLevel(int, enum.Enum):
    """Numeric alert severity levels (higher = more severe)."""

    INFO = 0
    WARNING = 1
    CRITICAL = 2
    EMERGENCY = 3


@dataclass
class Alert:
    """A triggered alert with routing metadata."""

    level: AlertLevel
    domain: str
    endpoint: str
    message: str
    timestamp: float
    suppressed_until: float  # 0.0 = not suppressed


# Suppression window: 5 minutes
_SUPPRESSION_SECONDS = 300.0

# Thresholds for alert escalation
_P95_WARNING_MS = 500.0      # p95 > 500ms → WARNING
_P95_CRITICAL_MS = 1000.0    # p95 > 1000ms → CRITICAL
_P95_EMERGENCY_MS = 3000.0   # p95 > 3000ms → EMERGENCY

_ERROR_WARNING = 0.05        # >5% error rate → WARNING
_ERROR_CRITICAL = 0.15       # >15% error rate → CRITICAL
_ERROR_EMERGENCY = 0.50      # >50% error rate → EMERGENCY


_DDL = """
CREATE TABLE IF NOT EXISTS alert_suppression (
    alert_key       TEXT    PRIMARY KEY,
    suppressed_until REAL   NOT NULL
);
"""


class AlertRouter(BaseMembrane):
    """Evaluates metrics and SLO status to produce graded, suppressed Alerts.

    Args:
        db_path: Path to the SQLite database for suppression state.
    """

    def __init__(
        self,
        db_path: str = "data/db/organs/monitoring/alerts.db",
    ) -> None:
        super().__init__(metadata_path="organs/D-Monitoring/organs/alert_router.py")
        self._db_path = db_path
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    # ------------------------------------------------------------------
    # DB bootstrap
    # ------------------------------------------------------------------

    def _init_db(self) -> None:
        with managed_connection(sqlite3.connect(self._db_path)) as conn:
            conn.executescript(_DDL)

    def _conn(self):
        return managed_connection(sqlite3.connect(self._db_path))

    # ------------------------------------------------------------------
    # Suppression helpers
    # ------------------------------------------------------------------

    def _is_suppressed(self, alert_key: str) -> bool:
        with self._conn() as conn:
            row = conn.execute(
                "SELECT suppressed_until FROM alert_suppression WHERE alert_key = ?",
                (alert_key,),
            ).fetchone()
        if row is None:
            return False
        return time.time() < row[0]

    def _suppress(self, alert_key: str) -> float:
        until = time.time() + _SUPPRESSION_SECONDS
        with self._conn() as conn:
            conn.execute(
                "INSERT OR REPLACE INTO alert_suppression (alert_key, suppressed_until) "
                "VALUES (?, ?)",
                (alert_key, until),
            )
        return until

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def evaluate(
        self,
        metric_stats: MetricStats,
        slo_status: SLOStatus,
        trace_ctx: TraceContext | None = None,
    ) -> list[Alert]:
        """Evaluate metrics and SLO status, return alerts (respecting suppression).

        Args:
            metric_stats: Aggregated P50/P95/P99 stats from MetricsCollector.
            slo_status:   Current SLO compliance status from SLORecorder.
            trace_ctx:    Optional distributed TraceContext for observability.

        Returns:
            List of Alert objects (may be empty if everything is healthy or
            all breaches are suppressed).
        """
        # Attach a trace span for this evaluation if tracing is available.
        _effective_trace: TraceContext | None = trace_ctx or get_current_trace()
        _eval_span = None
        if _effective_trace is not None:
            _eval_span = _effective_trace.add_span(
                "alert_router.evaluate", endpoint=metric_stats.endpoint
            )
        now = time.time()
        alerts: list[Alert] = []
        endpoint = metric_stats.endpoint

        # --- Latency alert ---
        lat_level = self._latency_alert_level(metric_stats.p95_ms)
        if lat_level is not None:
            key = f"latency:{endpoint}"
            suppressed_until = 0.0
            if self._is_suppressed(key):
                # Still emit the alert but mark it suppressed
                suppressed_until = self._get_suppressed_until(key)
            else:
                suppressed_until = self._suppress(key)

            alerts.append(
                Alert(
                    level=lat_level,
                    domain="D-Monitoring",
                    endpoint=endpoint,
                    message=(
                        f"Latency breach: p95={metric_stats.p95_ms:.0f}ms "
                        f"(threshold={_P95_WARNING_MS:.0f}ms)"
                    ),
                    timestamp=now,
                    suppressed_until=suppressed_until,
                )
            )

        # --- Error rate alert ---
        error_rate = 1.0 - metric_stats.success_rate
        err_level = self._error_alert_level(error_rate)
        if err_level is not None:
            key = f"error_rate:{endpoint}"
            suppressed_until = 0.0
            if self._is_suppressed(key):
                suppressed_until = self._get_suppressed_until(key)
            else:
                suppressed_until = self._suppress(key)

            alerts.append(
                Alert(
                    level=err_level,
                    domain="D-Monitoring",
                    endpoint=endpoint,
                    message=(
                        f"Error rate breach: {error_rate * 100:.1f}% errors "
                        f"(availability={metric_stats.success_rate * 100:.1f}%)"
                    ),
                    timestamp=now,
                    suppressed_until=suppressed_until,
                )
            )

        # --- Combined EMERGENCY: both latency AND availability breached severely ---
        if (
            metric_stats.p95_ms >= _P95_EMERGENCY_MS
            and error_rate >= _ERROR_EMERGENCY
        ):
            key = f"emergency:{endpoint}"
            if not self._is_suppressed(key):
                suppressed_until = self._suppress(key)
                alerts.append(
                    Alert(
                        level=AlertLevel.EMERGENCY,
                        domain="D-Monitoring",
                        endpoint=endpoint,
                        message=(
                            f"EMERGENCY: p95={metric_stats.p95_ms:.0f}ms, "
                            f"error_rate={error_rate * 100:.1f}%"
                        ),
                        timestamp=now,
                        suppressed_until=suppressed_until,
                    )
                )

        if _effective_trace is not None and _eval_span is not None:
            _effective_trace.finish_span(_eval_span)
        return alerts

    def evaluate_batch(
        self,
        metric_stats_list: list[MetricStats],
        slo_status_map: dict[str, SLOStatus],
    ) -> list[Alert]:
        """Evaluate a batch of endpoints and return all alerts.

        For each MetricStats in *metric_stats_list*, looks up the corresponding
        SLOStatus by ``metric_stats.endpoint`` in *slo_status_map*.  If no SLO
        record exists for an endpoint, a synthetic "unknown" SLOStatus is used
        (all checks pass — no false positives).

        Args:
            metric_stats_list: One MetricStats per endpoint to evaluate.
            slo_status_map:    Dict mapping endpoint → SLOStatus (from SLORecorder.get_slo_status()).

        Returns:
            Flat list of Alert objects across all endpoints.
        """
        all_alerts: list[Alert] = []
        for stats in metric_stats_list:
            slo = slo_status_map.get(stats.endpoint)
            if slo is None:
                # No SLO data → synthesize a passing status so latency alerts still fire
                slo = SLOStatus(
                    endpoint=stats.endpoint,
                    p95_ms=stats.p95_ms,
                    availability=stats.success_rate,
                    sample_count=stats.sample_count,
                    p95_ok=True,
                    availability_ok=True,
                    slo_ok=True,
                )
            all_alerts.extend(self.evaluate(stats, slo))
        return all_alerts

    def route(self, alert: Alert) -> str:
        """Map an alert level to the responsible recipient role.

        - INFO / WARNING  → ``@Operator``
        - CRITICAL / EMERGENCY → ``@Prime``

        Args:
            alert: The alert to route.

        Returns:
            Recipient role string.
        """
        if alert.level >= AlertLevel.CRITICAL:
            return "@Prime"
        return "@Operator"

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _latency_alert_level(self, p95_ms: float) -> AlertLevel | None:
        if p95_ms >= _P95_EMERGENCY_MS:
            return AlertLevel.EMERGENCY
        if p95_ms >= _P95_CRITICAL_MS:
            return AlertLevel.CRITICAL
        if p95_ms >= _P95_WARNING_MS:
            return AlertLevel.WARNING
        return None

    def _error_alert_level(self, error_rate: float) -> AlertLevel | None:
        if error_rate >= _ERROR_EMERGENCY:
            return AlertLevel.EMERGENCY
        if error_rate >= _ERROR_CRITICAL:
            return AlertLevel.CRITICAL
        if error_rate >= _ERROR_WARNING:
            return AlertLevel.WARNING
        return None

    def _get_suppressed_until(self, alert_key: str) -> float:
        with self._conn() as conn:
            row = conn.execute(
                "SELECT suppressed_until FROM alert_suppression WHERE alert_key = ?",
                (alert_key,),
            ).fetchone()
        return row[0] if row else 0.0
