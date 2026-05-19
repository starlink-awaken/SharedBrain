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
# Sla Calculator ≡ Module
# 内涵 ≝ {Sla, Calculator}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, SlaCalculator)}
# 功能 ⊢ {Sla_Calculator, Init_Sla, Validate_Calculator}
# =============================================================================

"""
---
Type: Organ
Status: ACTIVE
Version: 0.0.0
Owner: '@Sisyphus'
Layer: L3
Domain: D-Monitoring
Summary: 'SLA calculator with availability tracking, history, breach alerting'
Tags: [sla, monitoring, availability]
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---

SLACalculator — P15 proper SLA tracking with 99.5% target.

Provides a rolling-window availability calculator, SQLite-backed history
persistence, breach detection, and alert callbacks.
"""


import logging
import sqlite3
import threading
import time
from collections.abc import Callable
from pathlib import Path

from nucleus.Z_Microkernel.utilities.sqlite_utils import managed_connection

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except (ImportError, ModuleNotFoundError):

    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, *args: object, **kwargs: object) -> None:
            pass


_log = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# DDL
# ---------------------------------------------------------------------------

_DDL = """
CREATE TABLE IF NOT EXISTS sla_events (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    service     TEXT    NOT NULL,
    success     INTEGER NOT NULL,  -- 1 = success, 0 = failure
    latency_ms  REAL    NOT NULL DEFAULT 0.0,
    recorded_at REAL    NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_sla_service_time
    ON sla_events (service, recorded_at);
"""


class SLACalculator(BaseMembrane):
    """99.5% availability calculator with rolling window, history persistence,
    breach detection, and alert callbacks.

    Args:
        db_path:      Path to SQLite database.  Defaults to an in-memory DB
                      when *None* (useful for testing without tmp_path).
        window_hours: Rolling window for availability calculation (default 24 h).
    """

    TARGET_SLA: float = 0.995  # 99.5%

    def __init__(
        self,
        db_path: str | None = None,
        window_hours: int = 24,
    ) -> None:
        super().__init__()
        self._db_path: str = db_path or ":memory:"
        self._window_hours: int = window_hours
        self._alert_callbacks: list[Callable[[str, float, float], None]] = []
        self._lock = threading.Lock()

        if db_path:
            Path(db_path).parent.mkdir(parents=True, exist_ok=True)

        self._init_db()

    # ------------------------------------------------------------------
    # DB helpers
    # ------------------------------------------------------------------

    def _init_db(self) -> None:
        with self._conn() as conn:
            conn.executescript(_DDL)

    def _conn(self) -> object:
        return managed_connection(sqlite3.connect(self._db_path, check_same_thread=False))

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def record_event(
        self,
        service: str,
        success: bool,
        latency_ms: float = 0.0,
    ) -> None:
        """Record a service call event.

        After recording, fires any registered alert callbacks if the rolling
        availability has dropped below *TARGET_SLA*.

        Args:
            service:    Logical service name / identifier.
            success:    True if the call succeeded.
            latency_ms: Optional call latency in milliseconds.
        """
        now = time.time()
        with self._lock:
            with self._conn() as conn:
                conn.execute(
                    "INSERT INTO sla_events (service, success, latency_ms, recorded_at) "
                    "VALUES (?, ?, ?, ?)",
                    (service, 1 if success else 0, float(latency_ms), now),
                )

        # Fire alerts outside the DB lock to avoid re-entrancy deadlocks
        avail = self.get_availability(service)
        if avail < self.TARGET_SLA:
            self._fire_alerts(service, avail)

    def get_availability(
        self,
        service: str,
        window_hours: int | None = None,
    ) -> float:
        """Return 0.0–1.0 availability for *service* in rolling window.

        Args:
            service:      Service name.
            window_hours: Override the instance-level rolling window.

        Returns:
            Float in [0.0, 1.0].  Returns 1.0 when no events are recorded
            (no failures observed).
        """
        wh = window_hours if window_hours is not None else self._window_hours
        cutoff = time.time() - wh * 3600

        with self._conn() as conn:
            row = conn.execute(
                "SELECT COUNT(*), SUM(success) FROM sla_events "
                "WHERE service = ? AND recorded_at >= ?",
                (service, cutoff),
            ).fetchone()

        total = row[0] or 0
        successes = row[1] or 0

        if total == 0:
            return 1.0  # no data → assume healthy

        return successes / total

    def get_sla_status(self, service: str) -> dict:
        """Return SLA compliance status for *service*.

        Returns:
            Dict with keys: service, availability, target, breaching,
            total_events, failures.
        """
        wh = self._window_hours
        cutoff = time.time() - wh * 3600

        with self._conn() as conn:
            row = conn.execute(
                "SELECT COUNT(*), SUM(success) FROM sla_events "
                "WHERE service = ? AND recorded_at >= ?",
                (service, cutoff),
            ).fetchone()

        total = row[0] or 0
        successes = row[1] or 0
        failures = total - successes
        avail = (successes / total) if total > 0 else 1.0

        return {
            "service": service,
            "availability": avail,
            "target": self.TARGET_SLA,
            "breaching": avail < self.TARGET_SLA,
            "total_events": total,
            "failures": failures,
        }

    def get_history(self, service: str, limit: int = 100) -> list[dict]:
        """Return recent events for *service* ordered newest-first.

        Returns:
            List of dicts with keys: id, service, success, latency_ms,
            recorded_at.
        """
        with self._conn() as conn:
            rows = conn.execute(
                "SELECT id, service, success, latency_ms, recorded_at "
                "FROM sla_events WHERE service = ? "
                "ORDER BY recorded_at DESC LIMIT ?",
                (service, limit),
            ).fetchall()

        return [
            {
                "id": r[0],
                "service": r[1],
                "success": bool(r[2]),
                "latency_ms": r[3],
                "recorded_at": r[4],
            }
            for r in rows
        ]

    def register_alert_callback(
        self,
        callback: Callable[[str, float, float], None],
    ) -> None:
        """Register a function called on SLA breach.

        The callback signature is ``fn(service, availability, target)``
        where *availability* is the current rolling availability and
        *target* is :attr:`TARGET_SLA`.

        Args:
            callback: Callable receiving (service: str, availability: float,
                      target: float).
        """
        self._alert_callbacks.append(callback)

    def get_all_services(self) -> list[str]:
        """Return sorted list of all tracked service names."""
        with self._conn() as conn:
            rows = conn.execute(
                "SELECT DISTINCT service FROM sla_events ORDER BY service"
            ).fetchall()
        return [r[0] for r in rows]

    def get_breach_report(self) -> list[dict]:
        """Return list of currently breaching services with SLA details."""
        services = self.get_all_services()
        return [
            self.get_sla_status(svc)
            for svc in services
            if self.get_availability(svc) < self.TARGET_SLA
        ]

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _fire_alerts(self, service: str, availability: float) -> None:
        for cb in self._alert_callbacks:
            try:
                cb(service, availability, self.TARGET_SLA)
            except Exception as e:  # noqa: BLE001 – callbacks must not crash us
                _log.warning("SLA alert callback failed: %s", e)
