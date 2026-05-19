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
# Metrics Collector ≡ Module
# 内涵 ≝ {Metrics, Collector}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, MetricsCollector)}
# 功能 ⊢ {Metrics_Collector, Init_Metrics, Validate_Collector}
# =============================================================================

"""
---
Type: Organ
Layer: L4
Domain: D-Monitoring
Status: ACTIVE
Updated: 2026-03-08
Authority: 5
Keywords: [metrics, collection, tracing, p95, slo]
---

MetricsCollector — collects TraceContext data, aggregates P50/P95/P99
with 5-minute rolling windows, and persists to SQLite.
"""


import math
import sqlite3
import time
from dataclasses import dataclass
from pathlib import Path

from nucleus.Z_Microkernel.utilities.sqlite_utils import managed_connection
from nucleus.Z_Spore.interfaces.trace_context import TraceContext

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except ImportError:  # pragma: no cover

    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, metadata_path: str = "unknown") -> None:
            self.metadata_path = metadata_path


@dataclass
class MetricStats:
    """Aggregated metric statistics for a given endpoint and time window."""

    endpoint: str
    p50_ms: float
    p95_ms: float
    p99_ms: float
    success_rate: float
    sample_count: int
    window_start: float


def _percentile(sorted_values: list[float], p: float) -> float:
    """Compute the p-th percentile from a pre-sorted list."""
    if not sorted_values:
        return 0.0
    n = len(sorted_values)
    idx = int(math.ceil(p / 100.0 * n)) - 1
    return sorted_values[max(0, min(idx, n - 1))]


_DDL = """
CREATE TABLE IF NOT EXISTS metrics (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    endpoint    TEXT    NOT NULL,
    latency_ms  REAL    NOT NULL,
    success     INTEGER NOT NULL,
    domain      TEXT,
    recorded_at REAL    NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_metrics_endpoint_time
    ON metrics (endpoint, recorded_at);
"""


class MetricsCollector(BaseMembrane):
    """Collects TraceContext observations and persists them to SQLite.

    Provides P50/P95/P99 aggregation over a configurable rolling window,
    and in-process Prometheus text-format counters for daemon-level metrics.

    Args:
        db_path: Path to the SQLite database file. The parent directory is
            created automatically if it does not exist.
    """

    def __init__(
        self,
        db_path: str = "data/db/organs/monitoring/metrics.db",
    ) -> None:
        super().__init__(metadata_path="organs/D-Monitoring/organs/metrics_collector.py")
        self._db_path = db_path
        _db_file = Path(db_path)
        _db_file.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()
        # Prometheus-style in-process counters / gauges
        self._rpc_calls_total: int = 0
        self._rpc_errors_total: int = 0
        self._agent_spawns_total: int = 0
        self._agent_spawn_failures_total: int = 0
        self._active_agents_count: int = 0
        self._rpc_latency_p99_seconds: float = 0.0

    # ------------------------------------------------------------------
    # DB bootstrap
    # ------------------------------------------------------------------

    def _init_db(self) -> None:
        with managed_connection(sqlite3.connect(self._db_path)) as conn:
            conn.executescript(_DDL)

    def _conn(self) -> object:
        return managed_connection(sqlite3.connect(self._db_path))

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def collect(self, trace: TraceContext) -> None:
        """Extract metrics from a TraceContext and persist to SQLite.

        The total request latency is derived from the first span's duration.
        Traces with no finished spans are silently ignored.

        Args:
            trace: A finished (or partially finished) TraceContext.
        """
        if not trace.spans:
            return

        # Use root span duration as the authoritative latency.
        # Fall back to the first span with an ended_at.
        latency_ms: float | None = None
        endpoint = trace.root_span
        domain: str | None = None
        success = True

        for span in trace.spans:
            if span.ended_at is None:
                continue
            if latency_ms is None:
                latency_ms = span.duration_ms
            # Extract tags
            if "endpoint" in span.tags:
                endpoint = span.tags["endpoint"]
            if "domain" in span.tags:
                domain = span.tags["domain"]
            if span.tags.get("success", "true").lower() == "false":
                success = False

        if latency_ms is None:
            # No finished spans — compute elapsed from started_at
            now = time.monotonic()
            latency_ms = (now - trace.spans[0].started_at) * 1000.0
            # Mark spans finished
            for span in trace.spans:
                if span.ended_at is None:
                    span.ended_at = now

        now_wall = time.time()
        with self._conn() as conn:
            conn.execute(
                "INSERT INTO metrics (endpoint, latency_ms, success, domain, recorded_at) "
                "VALUES (?, ?, ?, ?, ?)",
                (endpoint, latency_ms, 1 if success else 0, domain, now_wall),
            )

    def record(self, endpoint: str, latency_ms: float, success: bool = True) -> None:
        """Convenience wrapper: record a single observation without building a TraceContext.

        Creates a minimal synthetic TraceContext with one finished span and delegates
        to ``collect()``.

        Args:
            endpoint:   Route identifier, e.g. ``"/api/health"`` or ``"bos://D-X/action"``.
            latency_ms: Total request latency in milliseconds (≥ 0).
            success:    Whether the request succeeded (default True).
        """
        import uuid  # already available in stdlib — fine as no-op

        from nucleus.Z_Spore.interfaces.trace_context import (  # noqa: PLC0415
            TraceContext,
            TraceSpan,
        )

        trace = TraceContext(trace_id=str(uuid.uuid4()), root_span=endpoint)
        now = time.monotonic()
        span = TraceSpan(
            span_id=str(uuid.uuid4())[:8],
            name=endpoint,
            started_at=now - latency_ms / 1000.0,
            ended_at=now,
            tags={
                "endpoint": endpoint,
                "success": str(success).lower(),
            },
        )
        trace.spans.append(span)
        self.collect(trace)

    def get_stats(
        self,
        endpoint: str,
        window_minutes: int = 5,
    ) -> MetricStats | None:
        """Return aggregated P50/P95/P99 stats for *endpoint* in a time window.

        Args:
            endpoint:       The endpoint path to query.
            window_minutes: Rolling window size in minutes (default: 5).

        Returns:
            :class:`MetricStats` if samples exist, else ``None``.
        """
        window_start = time.time() - window_minutes * 60
        with self._conn() as conn:
            rows = conn.execute(
                "SELECT latency_ms, success FROM metrics "
                "WHERE endpoint = ? AND recorded_at >= ? "
                "ORDER BY latency_ms",
                (endpoint, window_start),
            ).fetchall()

        if not rows:
            return None

        latencies = sorted(r[0] for r in rows)
        success_count = sum(1 for r in rows if r[1] == 1)
        n = len(rows)

        return MetricStats(
            endpoint=endpoint,
            p50_ms=_percentile(latencies, 50),
            p95_ms=_percentile(latencies, 95),
            p99_ms=_percentile(latencies, 99),
            success_rate=success_count / n if n > 0 else 0.0,
            sample_count=n,
            window_start=window_start,
        )

    # ------------------------------------------------------------------
    # Prometheus counter helpers
    # ------------------------------------------------------------------

    def increment_rpc_calls(self, error: bool = False) -> None:
        """Increment RPC call counters. Pass error=True for failed calls."""
        self._rpc_calls_total += 1
        if error:
            self._rpc_errors_total += 1

    def increment_agent_spawns(self, failure: bool = False) -> None:
        """Increment agent spawn counters. Pass failure=True on spawn error."""
        self._agent_spawns_total += 1
        if failure:
            self._agent_spawn_failures_total += 1

    def set_active_agents(self, count: int) -> None:
        """Set the current number of active agents (gauge)."""
        self._active_agents_count = max(0, count)

    def set_rpc_latency_p99(self, seconds: float) -> None:
        """Update the last-observed P99 RPC latency in seconds (gauge)."""
        self._rpc_latency_p99_seconds = max(0.0, seconds)

    # ------------------------------------------------------------------
    # Prometheus text exposition
    # ------------------------------------------------------------------

    def get_prometheus_text(self) -> str:
        """Return in-process counters and gauges in Prometheus text format.

        Emits the following metrics:

        * ``bos_rpc_calls_total`` — cumulative RPC call count (counter)
        * ``bos_rpc_errors_total`` — cumulative RPC error count (counter)
        * ``bos_agent_spawns_total`` — cumulative agent spawn count (counter)
        * ``bos_agent_spawn_failures_total`` — cumulative spawn failures (counter)
        * ``bos_active_agents_count`` — current active agent count (gauge)
        * ``bos_rpc_latency_p99_seconds`` — last P99 latency observation (gauge)

        Returns:
            Multi-line string in Prometheus text exposition format 0.0.4.
        """
        lines: list[str] = [
            "# HELP bos_rpc_calls_total Total RPC calls received",
            "# TYPE bos_rpc_calls_total counter",
            f"bos_rpc_calls_total {self._rpc_calls_total}",
            "# HELP bos_rpc_errors_total Total RPC errors",
            "# TYPE bos_rpc_errors_total counter",
            f"bos_rpc_errors_total {self._rpc_errors_total}",
            "# HELP bos_agent_spawns_total Total agent spawn attempts",
            "# TYPE bos_agent_spawns_total counter",
            f"bos_agent_spawns_total {self._agent_spawns_total}",
            "# HELP bos_agent_spawn_failures_total Total agent spawn failures",
            "# TYPE bos_agent_spawn_failures_total counter",
            f"bos_agent_spawn_failures_total {self._agent_spawn_failures_total}",
            "# HELP bos_active_agents_count Number of currently active agents",
            "# TYPE bos_active_agents_count gauge",
            f"bos_active_agents_count {self._active_agents_count}",
            "# HELP bos_rpc_latency_p99_seconds P99 RPC latency in seconds",
            "# TYPE bos_rpc_latency_p99_seconds gauge",
            f"bos_rpc_latency_p99_seconds {self._rpc_latency_p99_seconds}",
        ]
        return "\n".join(lines) + "\n"
