from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L3
---
"""
"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Engineer'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L2
Constraint: "[!!] RULE_S_METACOGNITION"
Keywords: [metacognition, self-reflection, rule-s, scheduler, periodic, insights]
Updated: 2025-01-01
---

MetacognitionScheduler — Rule-S (Recursive Self-Reflection) runtime implementation.

Physical Law from docs/archive/root_cleanup_20260428/SOUL.md / docs/00-overview/:
  "Periodic backprop: L3/L4 experience crystallizes into L2+ meta-rules.
   System must periodically sense its own state, reflect, and update its
   behavioral rules."

This scheduler:
  - Runs periodic self-reflection cycles (configurable interval, default 3600s)
  - Each cycle: gathers system stats (test counts, SLO status, recent audit events)
  - Generates a structured "reflection report" with insights
  - Stores insights as JSON records in SQLite
  - Can be triggered manually (trigger_reflection()) for testing / ops
  - Integrates with AuditQueryEngine and SLORecorder for data gathering
  - Threaded background scheduler — never blocks the main thread
  - Respects an ``enabled`` flag so tests can disable the background loop
"""


import importlib
import json
import logging
import sqlite3
import threading
import uuid

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# MetacognitionScheduler ≡ Organ
# 内涵 ≝ {Self_Reflection, Rule_S, Periodic_Backprop}
# 外延 ≝ {s | s ∈ Z-Microkernel ∧ implements(s, RuleS)}
# 功能 ⊢ {Reflect, GatherStats, StoreInsights, ScheduleCycle}
# =============================================================================
from contextlib import closing
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

_log = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

DEFAULT_INTERVAL_SECONDS: int = 3600
DEFAULT_DB_PATH: str = "data/db/organs/metacognition/insights.db"

_DDL = """
CREATE TABLE IF NOT EXISTS reflection_insights (
    id              TEXT PRIMARY KEY,
    cycle_at        TEXT NOT NULL,
    interval_s      INTEGER NOT NULL,
    stats           TEXT NOT NULL,
    insights        TEXT NOT NULL,
    raw_report      TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_reflection_cycle_at
    ON reflection_insights (cycle_at);
"""


# ---------------------------------------------------------------------------
# Data classes
# ---------------------------------------------------------------------------


@dataclass
class SystemStats:
    """Point-in-time snapshot gathered during each reflection cycle."""

    slo_endpoints: int = 0
    slo_passing: int = 0
    slo_failing: int = 0
    audit_event_count: int = 0
    audit_warn_count: int = 0
    audit_error_count: int = 0
    cycle_timestamp: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class ReflectionReport:
    """Output of a single Rule-S reflection cycle."""

    report_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    cycle_at: str = field(default_factory=lambda: datetime.now(UTC).isoformat())
    interval_s: int = DEFAULT_INTERVAL_SECONDS
    stats: SystemStats = field(default_factory=SystemStats)
    insights: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "report_id": self.report_id,
            "cycle_at": self.cycle_at,
            "interval_s": self.interval_s,
            "stats": self.stats.to_dict(),
            "insights": self.insights,
        }


# ---------------------------------------------------------------------------
# MetacognitionScheduler
# ---------------------------------------------------------------------------


class MetacognitionScheduler:
    """Rule-S periodic self-reflection scheduler.

    Runs in a daemon thread and triggers a reflection cycle every
    ``interval_s`` seconds.  Each cycle:
      1. Gathers ``SystemStats`` from SLORecorder and AuditQueryEngine.
      2. Derives ``insights`` (qualitative assessments of system health).
      3. Persists a ``ReflectionReport`` to SQLite.
      4. Fires any registered ``on_reflection`` callbacks.

    Parameters
    ----------
    interval_s:
        Seconds between automatic reflection cycles (default 3600).
    db_path:
        Path to the SQLite insights database.
    slo_recorder:
        Optional pre-built SLORecorder; if None a new one is created.
    audit_engine:
        Optional pre-built AuditQueryEngine; if None a new one is created.
    enabled:
        If False the background thread is NOT started (useful in tests that
        call ``trigger_reflection()`` directly without wanting a scheduler).
    """

    def __init__(
        self,
        interval_s: int = DEFAULT_INTERVAL_SECONDS,
        db_path: str = DEFAULT_DB_PATH,
        *,
        slo_recorder=None,
        audit_engine=None,
        enabled: bool = True,
    ) -> None:
        self._interval_s = interval_s
        self._db_path = db_path
        self._enabled = enabled
        self._lock = threading.RLock()
        self._stop_event = threading.Event()
        self._thread: threading.Thread | None = None
        self._reflection_count = 0
        self._last_report: ReflectionReport | None = None
        self._callbacks: list = []

        # Lazy-import to avoid heavy startup cost; can be injected for tests
        self._slo_recorder = slo_recorder
        self._audit_engine = audit_engine

        # Ensure DB directory exists and schema is applied
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

        if enabled:
            self._start_background_thread()

    # ------------------------------------------------------------------
    # Lifecycle
    # ------------------------------------------------------------------

    def start(self) -> None:
        """(Re)start the background scheduler thread."""
        with self._lock:
            self._enabled = True
            self._stop_event.clear()
            if self._thread is None or not self._thread.is_alive():
                self._start_background_thread()

    def stop(self) -> None:
        """Signal the background thread to stop and wait for it to exit."""
        self._stop_event.set()
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=5)
        with self._lock:
            self._thread = None

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def trigger_reflection(self) -> ReflectionReport:
        """Manually execute one reflection cycle immediately.

        Thread-safe.  Returns the completed :class:`ReflectionReport`.
        """
        _log.info("[MetacognitionScheduler] manual reflection triggered")
        return self._run_reflection_cycle()

    def get_last_report(self) -> ReflectionReport | None:
        """Return the most recently generated reflection report."""
        with self._lock:
            return self._last_report

    def get_reflection_count(self) -> int:
        """Return total number of completed reflection cycles."""
        with self._lock:
            return self._reflection_count

    def register_callback(self, callback) -> None:
        """Register a callable invoked after each reflection cycle.

        The callback receives a single argument: the :class:`ReflectionReport`.
        """
        with self._lock:
            self._callbacks.append(callback)

    def list_stored_insights(self, limit: int = 20) -> list[dict[str, Any]]:
        """Return the most recent stored insight records from SQLite."""
        with closing(sqlite3.connect(self._db_path)) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute(
                "SELECT * FROM reflection_insights ORDER BY cycle_at DESC LIMIT ?",
                (limit,),
            ).fetchall()
        return [dict(r) for r in rows]

    @property
    def enabled(self) -> bool:
        return self._enabled

    @property
    def interval_s(self) -> int:
        return self._interval_s

    # ------------------------------------------------------------------
    # Internal: background thread
    # ------------------------------------------------------------------

    def _start_background_thread(self) -> None:
        self._thread = threading.Thread(
            target=self._scheduler_loop,
            name="MetacognitionScheduler",
            daemon=True,
        )
        self._thread.start()
        _log.debug(
            "[MetacognitionScheduler] background thread started (interval=%ds)",
            self._interval_s,
        )

    def _scheduler_loop(self) -> None:
        """Main loop: wait *interval_s*, then reflect; repeat until stopped."""
        _log.debug("[MetacognitionScheduler] loop entering")
        while not self._stop_event.wait(timeout=self._interval_s):
            try:
                self._run_reflection_cycle()
            except Exception:  # pragma: no cover — absorb transient errors  # noqa: BLE001
                _log.exception("[MetacognitionScheduler] error during reflection")
        _log.debug("[MetacognitionScheduler] loop exiting")

    # ------------------------------------------------------------------
    # Internal: reflection logic
    # ------------------------------------------------------------------

    def _run_reflection_cycle(self) -> ReflectionReport:
        """Execute a single reflection cycle; persist and return the report."""
        stats = self._gather_stats()
        insights = self._derive_insights(stats)

        report = ReflectionReport(
            interval_s=self._interval_s,
            stats=stats,
            insights=insights,
        )

        self._persist_report(report)

        with self._lock:
            self._last_report = report
            self._reflection_count += 1
            callbacks = list(self._callbacks)

        for cb in callbacks:
            try:
                cb(report)
            except Exception:  # pragma: no cover  # noqa: BLE001
                _log.exception("[MetacognitionScheduler] callback error")

        _log.info(
            "[MetacognitionScheduler] cycle complete — id=%s insights=%d",
            report.report_id,
            len(insights),
        )
        return report

    def _gather_stats(self) -> SystemStats:
        """Collect metrics from SLORecorder and AuditQueryEngine."""
        stats = SystemStats(cycle_timestamp=datetime.now(UTC).isoformat())

        # --- SLO stats ---
        try:
            slo = self._get_slo_recorder()
            slo_status = slo.get_slo_status()
            stats.slo_endpoints = len(slo_status)
            stats.slo_passing = sum(1 for s in slo_status.values() if s.slo_ok)
            stats.slo_failing = sum(1 for s in slo_status.values() if not s.slo_ok)
        except (sqlite3.Error, ValueError, AttributeError):
            _log.debug("[MetacognitionScheduler] SLO stats unavailable", exc_info=True)

        # --- Audit stats ---
        try:
            audit = self._get_audit_engine()
            stats.audit_event_count = audit.count()
            # Query recent warn/error events (last 100)
            recent = audit.query(limit=100)
            stats.audit_warn_count = sum(1 for e in recent if e.severity == "WARN")
            stats.audit_error_count = sum(1 for e in recent if e.severity == "ERROR")
        except (sqlite3.Error, ValueError, AttributeError):
            _log.debug("[MetacognitionScheduler] Audit stats unavailable", exc_info=True)

        return stats

    def _derive_insights(self, stats: SystemStats) -> dict[str, Any]:
        """Derive qualitative insights from gathered stats.

        Each key is a stable insight name; the value is a structured
        assessment dict.  New insight types can be added here as the
        system evolves (L2+ meta-rule crystallisation).
        """
        insights: dict[str, Any] = {}

        # --- SLO health assessment ---
        if stats.slo_endpoints > 0:
            slo_health_pct = stats.slo_passing / stats.slo_endpoints * 100
            insights["slo_health"] = {
                "endpoints_total": stats.slo_endpoints,
                "endpoints_passing": stats.slo_passing,
                "endpoints_failing": stats.slo_failing,
                "health_pct": round(slo_health_pct, 1),
                "status": "healthy"
                if slo_health_pct >= 90
                else ("degraded" if slo_health_pct >= 50 else "critical"),
            }
        else:
            insights["slo_health"] = {
                "endpoints_total": 0,
                "status": "no_data",
            }

        # --- Audit signal assessment ---
        error_ratio = (
            stats.audit_error_count / stats.audit_event_count
            if stats.audit_event_count > 0
            else 0.0
        )
        insights["audit_signal"] = {
            "total_events": stats.audit_event_count,
            "warn_count": stats.audit_warn_count,
            "error_count": stats.audit_error_count,
            "error_ratio": round(error_ratio, 4),
            "signal_quality": (
                "clean" if error_ratio == 0 else "noisy" if error_ratio < 0.05 else "alarming"
            ),
        }

        # --- System maturity heuristic ---
        # Crystallises Rule-S insight: high event count + low error ratio = mature
        maturity_score = max(
            0.0,
            min(1.0, stats.audit_event_count / 100 * (1.0 - error_ratio)),
        )
        insights["system_maturity"] = {
            "score": round(maturity_score, 4),
            "level": (
                "nascent"
                if maturity_score < 0.25
                else "developing"
                if maturity_score < 0.60
                else "mature"
                if maturity_score < 0.90
                else "crystallised"
            ),
        }

        # --- Reflection cadence insight ---
        insights["reflection_cadence"] = {
            "interval_s": self._interval_s,
            "cycle_at": stats.cycle_timestamp,
            "assessment": (
                "real_time"
                if self._interval_s < 300
                else "frequent"
                if self._interval_s < 1800
                else "standard"
                if self._interval_s <= 3600
                else "infrequent"
            ),
        }

        return insights

    # ------------------------------------------------------------------
    # Internal: persistence
    # ------------------------------------------------------------------

    def _init_db(self) -> None:
        with closing(sqlite3.connect(self._db_path)) as conn:
            conn.executescript(_DDL)
            conn.commit()

    def _persist_report(self, report: ReflectionReport) -> None:
        """Write the report to the insights SQLite table."""
        d = report.to_dict()
        with closing(sqlite3.connect(self._db_path)) as conn:
            conn.execute(
                """
                INSERT INTO reflection_insights
                    (id, cycle_at, interval_s, stats, insights, raw_report)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    report.report_id,
                    report.cycle_at,
                    report.interval_s,
                    json.dumps(d["stats"]),
                    json.dumps(d["insights"]),
                    json.dumps(d),
                ),
            )
            conn.commit()

    # ------------------------------------------------------------------
    # Internal: lazy dependency resolution
    # ------------------------------------------------------------------

    def _get_slo_recorder(self) -> Any:
        if self._slo_recorder is None:
            self._slo_recorder = importlib.import_module(
                "organs.D_Monitoring.organs.slo_recorder"
            ).SLORecorder()
        return self._slo_recorder

    def _get_audit_engine(self) -> Any:
        if self._audit_engine is None:
            self._audit_engine = importlib.import_module(
                "organs.D_Governance.organs.audit_query"
            ).AuditQueryEngine()
        return self._audit_engine
