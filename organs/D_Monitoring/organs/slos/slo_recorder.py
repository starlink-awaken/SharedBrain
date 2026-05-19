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
# Slo Recorder ≡ Module
# 内涵 ≝ {Slo, Recorder}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, SloRecorder)}
# 功能 ⊢ {Slo_Recorder, Init_Slo, Validate_Recorder}
# =============================================================================

"""
---
Type: Organ
Layer: L4
Domain: D-Monitoring
Status: ACTIVE
Updated: 2026-03-08
Authority: 5
Keywords: [slo, recording, availability, p95, td-015]
---

SLORecorder — fixes TD-015 by providing real SLO recording.

Wraps the existing SLODashboard, persists observations to SQLite,
evaluates against configurable thresholds, and exposes get_slo_status()
for the ``bos health`` command.
"""


import math
import sqlite3
import time
from dataclasses import dataclass
from pathlib import Path

from nucleus.Z_Microkernel.utilities.sqlite_utils import managed_connection
from organs.D_Monitoring.slo_dashboard import SLODashboard, get_slo_dashboard

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except ImportError:  # pragma: no cover — fallback stub for isolated environments

    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, metadata_path: str = "unknown") -> None:
            self.metadata_path = metadata_path


@dataclass
class SLOStatus:
    """SLO compliance status for a single endpoint."""

    endpoint: str
    p95_ms: float
    availability: float
    sample_count: int
    p95_ok: bool
    availability_ok: bool
    slo_ok: bool


_DDL = """
CREATE TABLE IF NOT EXISTS slo_records (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    endpoint    TEXT    NOT NULL,
    latency_ms  REAL    NOT NULL,
    success     INTEGER NOT NULL,
    recorded_at REAL    NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_slo_endpoint_time
    ON slo_records (endpoint, recorded_at);
"""

# Default SLO thresholds
_DEFAULT_P95_MS = 500.0
_DEFAULT_AVAILABILITY = 0.99


def _percentile(sorted_values: list[float], p: float) -> float:
    if not sorted_values:
        return 0.0
    n = len(sorted_values)
    idx = int(math.ceil(p / 100.0 * n)) - 1
    return sorted_values[max(0, min(idx, n - 1))]


class SLORecorder(BaseMembrane):
    """Records SLO observations and evaluates compliance.

    Fixes TD-015: the existing SLODashboard.record() was never called.
    This class is the authoritative recording entry-point and additionally
    persists data to SQLite for durable reporting.

    Args:
        db_path:              Path to the SQLite database.
        p95_threshold_ms:     P95 latency SLO (default: 500 ms).
        availability_threshold: Availability SLO (default: 99%).
        dashboard:            Existing SLODashboard to call; defaults to the
                              process-global singleton.
    """

    def __init__(
        self,
        db_path: str = "data/db/organs/monitoring/slo.db",
        p95_threshold_ms: float = _DEFAULT_P95_MS,
        availability_threshold: float = _DEFAULT_AVAILABILITY,
        dashboard: SLODashboard | None = None,
    ) -> None:
        super().__init__(metadata_path="organs/D-Monitoring/organs/slo_recorder.py")
        self._db_path = db_path
        self._p95_threshold = p95_threshold_ms
        self._avail_threshold = availability_threshold
        self._dashboard = dashboard or get_slo_dashboard()

        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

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

    def record(self, endpoint: str, latency_ms: float, success: bool) -> None:
        """Record a single request observation.

        This is the **missing call** that fixes TD-015.  Notifies the
        existing SLODashboard and persists to SQLite.

        Args:
            endpoint:   The request URI / endpoint path.
            latency_ms: Total request latency in milliseconds.
            success:    True if the request completed without error.
        """
        # --- FIX TD-015: Call the existing dashboard (was never called) ---
        self._dashboard.record(endpoint, latency_ms)
        # ------------------------------------------------------------------

        now = time.time()
        with self._conn() as conn:
            conn.execute(
                "INSERT INTO slo_records (endpoint, latency_ms, success, recorded_at) "
                "VALUES (?, ?, ?, ?)",
                (endpoint, latency_ms, 1 if success else 0, now),
            )

    def get_slo_status(self, window_minutes: int = 60) -> dict[str, SLOStatus]:
        """Return SLO compliance status for all tracked endpoints.

        Queries the last *window_minutes* of data and evaluates against
        configured thresholds.

        Returns:
            Mapping of endpoint → :class:`SLOStatus`.
        """
        window_start = time.time() - window_minutes * 60
        with self._conn() as conn:
            endpoints = [
                row[0]
                for row in conn.execute(
                    "SELECT DISTINCT endpoint FROM slo_records WHERE recorded_at >= ?",
                    (window_start,),
                ).fetchall()
            ]

        result: dict[str, SLOStatus] = {}
        for ep in endpoints:
            with self._conn() as conn:
                rows = conn.execute(
                    "SELECT latency_ms, success FROM slo_records "
                    "WHERE endpoint = ? AND recorded_at >= ?",
                    (ep, window_start),
                ).fetchall()

            if not rows:
                continue

            latencies = sorted(r[0] for r in rows)
            n = len(rows)
            success_count = sum(1 for r in rows if r[1] == 1)
            availability = success_count / n if n > 0 else 0.0
            p95 = _percentile(latencies, 95)

            p95_ok = p95 < self._p95_threshold
            avail_ok = availability >= self._avail_threshold

            result[ep] = SLOStatus(
                endpoint=ep,
                p95_ms=p95,
                availability=availability,
                sample_count=n,
                p95_ok=p95_ok,
                availability_ok=avail_ok,
                slo_ok=p95_ok and avail_ok,
            )

        return result
