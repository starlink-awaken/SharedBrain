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
# Sli Slo Automation ≡ Module
# 内涵 ≝ {Sli, Slo, Automation}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, SliSloAutomation)}
# 功能 ⊢ {Sli_Slo, Slo_Automation, Automation_Init}
# =============================================================================

"""
---
Type: Organ
Layer: L4
Domain: D-Monitoring
Status: ACTIVE
Updated: 2026-03-17
Authority: 5
Keywords: [monitoring, sli, slo, automation, reporting, error-budget]
---

SLI/SLO automation with error budget tracking and automated reporting.

Provides comprehensive SLO management:
- SLO definition and configuration
- Error budget calculation and tracking
- Automated compliance reporting
- Multi-dimensional SLO evaluation
- Time-window based SLO assessment
"""


import logging
import sqlite3
import time
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import TYPE_CHECKING

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
from nucleus.Z_Microkernel.utilities.sqlite_utils import managed_connection

if TYPE_CHECKING:
    pass

logger = logging.getLogger(__name__)

# Database schema for SLO tracking
_DDL = """
CREATE TABLE IF NOT EXISTS slo_definitions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    endpoint TEXT NOT NULL UNIQUE,
    slo_type TEXT NOT NULL,
    target_value REAL NOT NULL,
    time_window_hours INTEGER NOT NULL,
    created_at REAL NOT NULL,
    updated_at REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS slo_observations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    slo_id INTEGER NOT NULL,
    timestamp REAL NOT NULL,
    sli_value REAL NOT NULL,
    success INTEGER NOT NULL,
    budget_consumed REAL NOT NULL,
    FOREIGN KEY (slo_id) REFERENCES slo_definitions(id)
);

CREATE INDEX IF NOT EXISTS idx_slo_observations_slo_timestamp
ON slo_observations(slo_id, timestamp DESC);

CREATE TABLE IF NOT EXISTS slo_reports (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    slo_id INTEGER NOT NULL,
    report_type TEXT NOT NULL,
    period_start REAL NOT NULL,
    period_end REAL NOT NULL,
    sli_value REAL NOT NULL,
    slo_compliance REAL NOT NULL,
    budget_remaining REAL NOT NULL,
    generated_at REAL NOT NULL,
    FOREIGN KEY (slo_id) REFERENCES slo_definitions(id)
);

CREATE INDEX IF NOT EXISTS idx_slo_reports_slo_period
ON slo_reports(slo_id, period_end DESC);

CREATE TABLE IF NOT EXISTS error_budget_alerts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    slo_id INTEGER NOT NULL,
    alert_type TEXT NOT NULL,
    budget_remaining REAL NOT NULL,
    triggered_at REAL NOT NULL,
    acknowledged INTEGER DEFAULT 0,
    FOREIGN KEY (slo_id) REFERENCES slo_definitions(id)
);

CREATE INDEX IF NOT EXISTS idx_error_budget_alerts_slo
ON error_budget_alerts(slo_id, triggered_at DESC);
"""


class SLOType(Enum):
    """Types of SLOs supported."""

    LATENCY = "latency"  # Response time SLO
    AVAILABILITY = "availability"  # Uptime SLO
    ERROR_RATE = "error_rate"  # Error rate SLO
    THROUGHPUT = "throughput"  # Throughput SLO
    CUSTOM = "custom"  # Custom metric SLO


class AlertType(Enum):
    """Types of error budget alerts."""

    WARNING = "warning"  # 50% budget consumed
    CRITICAL = "critical"  # 75% budget consumed
    EMERGENCY = "emergency"  # 90% budget consumed
    EXHAUSTED = "exhausted"  # 100% budget consumed


@dataclass
class SLODefinition:
    """Definition of a Service Level Objective."""

    id: int
    endpoint: str
    slo_type: SLOType
    target_value: float  # e.g., 0.95 for 95% availability
    time_window_hours: int
    created_at: float
    updated_at: float

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "id": self.id,
            "endpoint": self.endpoint,
            "slo_type": self.slo_type.value,
            "target_value": self.target_value,
            "time_window_hours": self.time_window_hours,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }


@dataclass
class ErrorBudget:
    """Error budget state for an SLO."""

    slo_id: int
    total_budget: float  # Total allowed error budget
    consumed: float  # Budget consumed so far
    remaining: float  # Remaining budget
    consumption_rate: float  # Budget consumption per hour
    estimated_exhaustion: float | None  # Estimated time of exhaustion (unix timestamp)

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "slo_id": self.slo_id,
            "total_budget": self.total_budget,
            "consumed": self.consumed,
            "remaining": self.remaining,
            "consumption_rate": self.consumption_rate,
            "estimated_exhaustion": self.estimated_exhaustion,
        }


@dataclass
class SLOReport:
    """Generated SLO compliance report."""

    slo_id: int
    report_type: str
    period_start: float
    period_end: float
    sli_value: float
    slo_compliance: float  # 0.0 to 1.0
    budget_remaining: float
    generated_at: float

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "slo_id": self.slo_id,
            "report_type": self.report_type,
            "period_start": self.period_start,
            "period_end": self.period_end,
            "sli_value": self.sli_value,
            "slo_compliance": self.slo_compliance,
            "budget_remaining": self.budget_remaining,
            "generated_at": self.generated_at,
        }


@dataclass
class SLOConfig:
    """Configuration for SLI/SLO automation.

    Attributes:
        db_path: Path to SQLite database
        warning_threshold: Warning alert threshold (budget consumed %)
        critical_threshold: Critical alert threshold (budget consumed %)
        emergency_threshold: Emergency alert threshold (budget consumed %)
        report_interval_hours: Interval for automated reports
    """

    db_path: str = "data/db/organs/monitoring/slo_automation.db"
    warning_threshold: float = 0.5  # 50%
    critical_threshold: float = 0.75  # 75%
    emergency_threshold: float = 0.90  # 90%
    report_interval_hours: int = 24


class SLISLOAutomation(BaseMembrane):
    """SLI/SLO automation with error budget tracking.

    Manages Service Level Objectives, tracks error budgets, and generates
    automated compliance reports.

    Example:
        >>> automation = SLISLOAutomation()
        >>> slo = automation.define_slo(
        ...     endpoint="bos://D-Memory/store",
        ...     slo_type=SLOType.LATENCY,
        ...     target_value=0.95,
        ...     time_window_hours=24
        ... )
        >>> automation.record_sli(slo.id, latency_ms=100.0, success=True)
    """

    def __init__(self, config: SLOConfig | None = None) -> None:
        """Initialize the SLI/SLO automation.

        Args:
            config: SLO automation configuration. If None, uses defaults.
        """
        super().__init__(metadata_path="organs/D-Monitoring/organs/sli_slo_automation.py")
        self._config = config or SLOConfig()
        self._db_path = self._config.db_path
        Path(self._db_path).parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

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
    # SLO Definition API
    # ------------------------------------------------------------------

    def define_slo(
        self,
        endpoint: str,
        slo_type: SLOType,
        target_value: float,
        time_window_hours: int = 24,
    ) -> SLODefinition:
        """Define a new Service Level Objective.

        Args:
            endpoint: The endpoint this SLO applies to
            slo_type: Type of SLO (latency, availability, etc.)
            target_value: Target value (0.0 to 1.0 for most types)
            time_window_hours: Time window for SLO evaluation

        Returns:
            The created SLODefinition
        """
        now = time.time()

        with self._conn() as conn:
            cursor = conn.execute(
                "INSERT OR REPLACE INTO slo_definitions "
                "(endpoint, slo_type, target_value, time_window_hours, created_at, updated_at) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (endpoint, slo_type.value, target_value, time_window_hours, now, now),
            )
            slo_id = cursor.lastrowid

        return SLODefinition(
            id=slo_id,
            endpoint=endpoint,
            slo_type=slo_type,
            target_value=target_value,
            time_window_hours=time_window_hours,
            created_at=now,
            updated_at=now,
        )

    def get_slo(self, endpoint: str) -> SLODefinition | None:
        """Get the SLO definition for an endpoint.

        Args:
            endpoint: The endpoint to query

        Returns:
            SLODefinition if found, None otherwise
        """
        with self._conn() as conn:
            row = conn.execute(
                "SELECT id, endpoint, slo_type, target_value, time_window_hours, "
                "created_at, updated_at FROM slo_definitions WHERE endpoint = ?",
                (endpoint,),
            ).fetchone()

        if not row:
            return None

        return SLODefinition(
            id=row[0],
            endpoint=row[1],
            slo_type=SLOType(row[2]),
            target_value=row[3],
            time_window_hours=row[4],
            created_at=row[5],
            updated_at=row[6],
        )

    def list_slos(self) -> list[SLODefinition]:
        """List all defined SLOs.

        Returns:
            List of SLODefinition objects
        """
        with self._conn() as conn:
            rows = conn.execute(
                "SELECT id, endpoint, slo_type, target_value, time_window_hours, "
                "created_at, updated_at FROM slo_definitions ORDER BY endpoint"
            ).fetchall()

        return [
            SLODefinition(
                id=row[0],
                endpoint=row[1],
                slo_type=SLOType(row[2]),
                target_value=row[3],
                time_window_hours=row[4],
                created_at=row[5],
                updated_at=row[6],
            )
            for row in rows
        ]

    def delete_slo(self, slo_id: int) -> None:
        """Delete an SLO definition.

        Args:
            slo_id: The ID of the SLO to delete
        """
        with self._conn() as conn:
            conn.execute("DELETE FROM slo_definitions WHERE id = ?", (slo_id,))
            conn.execute("DELETE FROM slo_observations WHERE slo_id = ?", (slo_id,))
            conn.execute("DELETE FROM slo_reports WHERE slo_id = ?", (slo_id,))
            conn.execute("DELETE FROM error_budget_alerts WHERE slo_id = ?", (slo_id,))

    # ------------------------------------------------------------------
    # SLI Recording API
    # ------------------------------------------------------------------

    def record_sli(
        self,
        slo_id: int,
        sli_value: float,
        success: bool = True,
    ) -> None:
        """Record an SLI observation for an SLO.

        Args:
            slo_id: The SLO to record against
            sli_value: The observed SLI value
            success: Whether the observation met the SLO target
        """
        slo = self._get_slo_by_id(slo_id)
        if not slo:
            raise ValueError(f"Unknown SLO ID: {slo_id}")

        # Calculate budget consumed
        budget_consumed = 0.0 if success else (1.0 - slo.target_value)

        now = time.time()
        with self._conn() as conn:
            conn.execute(
                "INSERT INTO slo_observations "
                "(slo_id, timestamp, sli_value, success, budget_consumed) "
                "VALUES (?, ?, ?, ?, ?)",
                (slo_id, now, sli_value, 1 if success else 0, budget_consumed),
            )

        # Check for error budget alerts
        self._check_error_budget_alerts(slo_id)

    def record_batch_sli(
        self,
        observations: list[tuple[int, float, bool]],
    ) -> None:
        """Record multiple SLI observations efficiently.

        Args:
            observations: List of (slo_id, sli_value, success) tuples
        """
        now = time.time()
        records = []

        for slo_id, sli_value, success in observations:
            slo = self._get_slo_by_id(slo_id)
            if not slo:
                continue

            budget_consumed = 0.0 if success else (1.0 - slo.target_value)
            records.append(
                (
                    slo_id,
                    now,
                    sli_value,
                    1 if success else 0,
                    budget_consumed,
                )
            )

        with self._conn() as conn:
            conn.executemany(
                "INSERT INTO slo_observations "
                "(slo_id, timestamp, sli_value, success, budget_consumed) "
                "VALUES (?, ?, ?, ?, ?)",
                records,
            )

        # Check for alerts
        for slo_id, _, _, _, _ in observations:
            self._check_error_budget_alerts(slo_id)

    # ------------------------------------------------------------------
    # Error Budget API
    # ------------------------------------------------------------------

    def get_error_budget(self, slo_id: int) -> ErrorBudget:
        """Calculate the current error budget state for an SLO.

        Args:
            slo_id: The SLO to calculate budget for

        Returns:
            ErrorBudget object with current state
        """
        slo = self._get_slo_by_id(slo_id)
        if not slo:
            raise ValueError(f"Unknown SLO ID: {slo_id}")

        # Get observations within the time window
        window_start = time.time() - (slo.time_window_hours * 3600)

        with self._conn() as conn:
            rows = conn.execute(
                "SELECT budget_consumed FROM slo_observations WHERE slo_id = ? AND timestamp >= ?",
                (slo_id, window_start),
            ).fetchall()

        # Calculate budget
        total_budget = 1.0 - slo.target_value
        consumed = sum(row[0] for row in rows)
        remaining = max(0.0, total_budget - consumed)

        # Calculate consumption rate
        if len(rows) > 1:
            # Estimate rate from recent observations
            recent_consumed = sum(row[0] for row in rows[-10:])
            rate_per_obs = recent_consumed / min(10, len(rows))
            # Assume observations are evenly distributed over time window
            consumption_rate = rate_per_obs * (len(rows) / slo.time_window_hours)
        else:
            consumption_rate = 0.0

        # Estimate exhaustion time
        estimated_exhaustion = None
        if consumption_rate > 0 and remaining > 0:
            hours_remaining = remaining / consumption_rate
            estimated_exhaustion = time.time() + (hours_remaining * 3600)

        return ErrorBudget(
            slo_id=slo_id,
            total_budget=total_budget,
            consumed=consumed,
            remaining=remaining,
            consumption_rate=consumption_rate,
            estimated_exhaustion=estimated_exhaustion,
        )

    def _check_error_budget_alerts(self, slo_id: int) -> None:
        """Check if error budget alerts should be triggered.

        Args:
            slo_id: The SLO to check
        """
        budget = self.get_error_budget(slo_id)
        total_consumed_pct = budget.consumed / budget.total_budget if budget.total_budget > 0 else 0

        now = time.time()

        # Check if alert already exists
        with self._conn() as conn:
            existing = conn.execute(
                "SELECT id FROM error_budget_alerts WHERE slo_id = ? AND acknowledged = 0",
                (slo_id,),
            ).fetchall()

        if existing:
            return  # Alert already active

        # Determine alert type
        alert_type = None
        if total_consumed_pct >= 1.0:
            alert_type = AlertType.EXHAUSTED
        elif total_consumed_pct >= self._config.emergency_threshold:
            alert_type = AlertType.EMERGENCY
        elif total_consumed_pct >= self._config.critical_threshold:
            alert_type = AlertType.CRITICAL
        elif total_consumed_pct >= self._config.warning_threshold:
            alert_type = AlertType.WARNING

        if alert_type:
            with self._conn() as conn:
                conn.execute(
                    "INSERT INTO error_budget_alerts "
                    "(slo_id, alert_type, budget_remaining, triggered_at) "
                    "VALUES (?, ?, ?, ?)",
                    (slo_id, alert_type.value, budget.remaining, now),
                )

            logger.warning(
                "Error budget alert: %s for SLO %d - %.1f%% consumed",
                alert_type.value,
                slo_id,
                total_consumed_pct * 100,
            )

    # ------------------------------------------------------------------
    # Reporting API
    # ------------------------------------------------------------------

    def generate_report(
        self,
        slo_id: int,
        report_type: str = "daily",
    ) -> SLOReport:
        """Generate an SLO compliance report.

        Args:
            slo_id: The SLO to report on
            report_type: Type of report ("daily", "weekly", "monthly")

        Returns:
            SLOReport with compliance data
        """
        slo = self._get_slo_by_id(slo_id)
        if not slo:
            raise ValueError(f"Unknown SLO ID: {slo_id}")

        # Determine period
        now = time.time()
        if report_type == "daily":
            period_start = now - 86400
        elif report_type == "weekly":
            period_start = now - (86400 * 7)
        elif report_type == "monthly":
            period_start = now - (86400 * 30)
        else:
            period_start = now - (slo.time_window_hours * 3600)

        # Get observations for period
        with self._conn() as conn:
            rows = conn.execute(
                "SELECT success FROM slo_observations WHERE slo_id = ? AND timestamp >= ?",
                (slo_id, period_start),
            ).fetchall()

        # Calculate compliance
        total = len(rows)
        successful = sum(1 for row in rows if row[0] == 1)
        sli_value = successful / total if total > 0 else 0.0
        slo_compliance = 1.0 if sli_value >= slo.target_value else sli_value / slo.target_value

        # Get error budget
        budget = self.get_error_budget(slo_id)

        report = SLOReport(
            slo_id=slo_id,
            report_type=report_type,
            period_start=period_start,
            period_end=now,
            sli_value=sli_value,
            slo_compliance=slo_compliance,
            budget_remaining=budget.remaining,
            generated_at=now,
        )

        # Store report
        with self._conn() as conn:
            conn.execute(
                "INSERT INTO slo_reports "
                "(slo_id, report_type, period_start, period_end, sli_value, "
                "slo_compliance, budget_remaining, generated_at) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    slo_id,
                    report_type,
                    period_start,
                    now,
                    sli_value,
                    slo_compliance,
                    budget.remaining,
                    now,
                ),
            )

        return report

    def get_reports(
        self,
        slo_id: int | None = None,
        limit: int = 50,
    ) -> list[SLOReport]:
        """Get generated SLO reports.

        Args:
            slo_id: Optional SLO filter
            limit: Maximum number of reports to return

        Returns:
            List of SLOReport objects
        """
        with self._conn() as conn:
            if slo_id:
                rows = conn.execute(
                    "SELECT slo_id, report_type, period_start, period_end, sli_value, "
                    "slo_compliance, budget_remaining, generated_at "
                    "FROM slo_reports "
                    "WHERE slo_id = ? "
                    "ORDER BY generated_at DESC "
                    "LIMIT ?",
                    (slo_id, limit),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT slo_id, report_type, period_start, period_end, sli_value, "
                    "slo_compliance, budget_remaining, generated_at "
                    "FROM slo_reports "
                    "ORDER BY generated_at DESC "
                    "LIMIT ?",
                    (limit,),
                ).fetchall()

        return [
            SLOReport(
                slo_id=row[0],
                report_type=row[1],
                period_start=row[2],
                period_end=row[3],
                sli_value=row[4],
                slo_compliance=row[5],
                budget_remaining=row[6],
                generated_at=row[7],
            )
            for row in rows
        ]

    def get_active_alerts(self, slo_id: int | None = None) -> list[dict]:
        """Get active error budget alerts.

        Args:
            slo_id: Optional SLO filter

        Returns:
            List of alert dictionaries
        """
        with self._conn() as conn:
            if slo_id:
                rows = conn.execute(
                    "SELECT id, slo_id, alert_type, budget_remaining, triggered_at "
                    "FROM error_budget_alerts "
                    "WHERE slo_id = ? AND acknowledged = 0 "
                    "ORDER BY triggered_at DESC",
                    (slo_id,),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT id, slo_id, alert_type, budget_remaining, triggered_at "
                    "FROM error_budget_alerts "
                    "WHERE acknowledged = 0 "
                    "ORDER BY triggered_at DESC",
                ).fetchall()

        return [
            {
                "id": row[0],
                "slo_id": row[1],
                "alert_type": row[2],
                "budget_remaining": row[3],
                "triggered_at": row[4],
            }
            for row in rows
        ]

    def acknowledge_alert(self, alert_id: int) -> None:
        """Acknowledge an error budget alert.

        Args:
            alert_id: The alert to acknowledge
        """
        with self._conn() as conn:
            conn.execute(
                "UPDATE error_budget_alerts SET acknowledged = 1 WHERE id = ?",
                (alert_id,),
            )

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _get_slo_by_id(self, slo_id: int) -> SLODefinition | None:
        """Get an SLO by ID.

        Args:
            slo_id: The SLO ID

        Returns:
            SLODefinition if found, None otherwise
        """
        with self._conn() as conn:
            row = conn.execute(
                "SELECT id, endpoint, slo_type, target_value, time_window_hours, "
                "created_at, updated_at FROM slo_definitions WHERE id = ?",
                (slo_id,),
            ).fetchone()

        if not row:
            return None

        return SLODefinition(
            id=row[0],
            endpoint=row[1],
            slo_type=SLOType(row[2]),
            target_value=row[3],
            time_window_hours=row[4],
            created_at=row[5],
            updated_at=row[6],
        )
