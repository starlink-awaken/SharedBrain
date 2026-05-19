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
# Alert Aggregator ≡ Module
# 内涵 ≝ {Alert, Aggregator}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, AlertAggregator)}
# 功能 ⊢ {Alert_Aggregator, Init_Alert, Validate_Aggregator}
# =============================================================================

"""
---
Type: Organ
Layer: L4
Domain: D-Monitoring
Status: ACTIVE
Updated: 2026-03-17
Authority: 5
Keywords: [monitoring, alert, aggregation, deduplication, grouping, silence]
---

Alert aggregation with deduplication, grouping, and silence rules.

Provides intelligent alert management:
- Alert deduplication and merging
- Smart grouping by similarity
- Configurable silence rules
- Alert correlation and causality
- Multi-channel notification routing
"""


import hashlib
import logging
import sqlite3
import time
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import TYPE_CHECKING

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
from nucleus.Z_Microkernel.utilities.sqlite_utils import managed_connection

if TYPE_CHECKING:
    from collections.abc import Callable

logger = logging.getLogger(__name__)

# Database schema for alert aggregation
_DDL = """
CREATE TABLE IF NOT EXISTS alert_groups (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    group_key TEXT NOT NULL UNIQUE,
    group_name TEXT NOT NULL,
    created_at REAL NOT NULL,
    updated_at REAL NOT NULL,
    alert_count INTEGER DEFAULT 0,
    severity TEXT NOT NULL,
    status TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_alert_groups_key
ON alert_groups(group_key);

CREATE INDEX IF NOT EXISTS idx_alert_groups_status
ON alert_groups(status, updated_at DESC);

CREATE TABLE IF NOT EXISTS aggregated_alerts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    group_id INTEGER NOT NULL,
    alert_id TEXT NOT NULL,
    endpoint TEXT NOT NULL,
    severity TEXT NOT NULL,
    message TEXT NOT NULL,
    timestamp REAL NOT NULL,
    context TEXT,
    resolved INTEGER DEFAULT 0,
    resolved_at REAL,
    FOREIGN KEY (group_id) REFERENCES alert_groups(id)
);

CREATE INDEX IF NOT EXISTS idx_aggregated_alerts_group
ON aggregated_alerts(group_id, timestamp DESC);

CREATE TABLE IF NOT EXISTS silence_rules (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    matcher JSON NOT NULL,
    start_time REAL NOT NULL,
    end_time REAL NOT NULL,
    created_by TEXT NOT NULL,
    comment TEXT,
    active INTEGER DEFAULT 1
);

CREATE INDEX IF NOT EXISTS idx_silence_rules_active
ON silence_rules(active, end_time);

CREATE TABLE IF NOT EXISTS alert_correlations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    root_alert_id TEXT NOT NULL,
    correlated_alert_id TEXT NOT NULL,
    correlation_type TEXT NOT NULL,
    confidence REAL NOT NULL,
    created_at REAL NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_alert_correlations_root
ON alert_correlations(root_alert_id, created_at DESC);
"""


class AlertSeverity(Enum):
    """Alert severity levels."""

    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"
    EMERGENCY = "emergency"


class AlertStatus(Enum):
    """Status of an alert group."""

    ACTIVE = "active"
    ACKNOWLEDGED = "acknowledged"
    RESOLVED = "resolved"
    SILENCED = "silenced"


class CorrelationType(Enum):
    """Types of alert correlations."""

    CAUSAL = "causal"  # One alert caused another
    TEMPORAL = "temporal"  # Alerts occurred at similar times
    TOPOLOGICAL = "topological"  # Alerts from related components
    SEMANTIC = "semantic"  # Alerts with similar messages


@dataclass
class Alert:
    """Raw alert from monitoring systems."""

    alert_id: str
    endpoint: str
    severity: AlertSeverity
    message: str
    timestamp: float
    context: dict[str, str] | None = None
    labels: dict[str, str] | None = None

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "alert_id": self.alert_id,
            "endpoint": self.endpoint,
            "severity": self.severity.value,
            "message": self.message,
            "timestamp": self.timestamp,
            "context": self.context,
            "labels": self.labels,
        }


@dataclass
class AlertGroup:
    """Group of correlated alerts."""

    id: int
    group_key: str
    group_name: str
    created_at: float
    updated_at: float
    alert_count: int
    severity: AlertSeverity
    status: AlertStatus
    alerts: list[Alert] = field(default_factory=list)

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "id": self.id,
            "group_key": self.group_key,
            "group_name": self.group_name,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "alert_count": self.alert_count,
            "severity": self.severity.value,
            "status": self.status.value,
            "alerts": [a.to_dict() for a in self.alerts],
        }


@dataclass
class SilenceRule:
    """Rule for silencing matching alerts."""

    id: int
    name: str
    matcher: dict[str, str]  # Key-value pairs to match
    start_time: float
    end_time: float
    created_by: str
    comment: str | None = None
    active: bool = True

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "id": self.id,
            "name": self.name,
            "matcher": self.matcher,
            "start_time": self.start_time,
            "end_time": self.end_time,
            "created_by": self.created_by,
            "comment": self.comment,
            "active": self.active,
        }


@dataclass
class AggregatorConfig:
    """Configuration for alert aggregation.

    Attributes:
        db_path: Path to SQLite database
        dedup_window: Time window for deduplication (seconds)
        group_window: Time window for grouping (seconds)
        max_group_size: Maximum alerts per group
        max_group_age: Maximum age of a group before auto-resolve (hours)
        similarity_threshold: Threshold for semantic similarity (0.0 to 1.0)
    """

    db_path: str = "data/db/organs/monitoring/alert_aggregation.db"
    dedup_window: int = 300  # 5 minutes
    group_window: int = 1800  # 30 minutes
    max_group_size: int = 100
    max_group_age: int = 24  # 24 hours
    similarity_threshold: float = 0.8


class AlertAggregator(BaseMembrane):
    """Alert aggregation with deduplication and intelligent grouping.

    Reduces alert fatigue by:
    - Deduplicating similar alerts within a time window
    - Grouping related alerts by similarity
    - Applying silence rules
    - Detecting alert correlations

    Example:
        >>> aggregator = AlertAggregator()
        >>> aggregator.add_silence_rule(
        ...     name="maintenance",
        ...     matcher={"endpoint": "bos://D-Memory/*"},
        ...     duration_hours=2
        ... )
        >>> groups = aggregator.process_alert(alert)
    """

    def __init__(self, config: AggregatorConfig | None = None) -> None:
        """Initialize the alert aggregator.

        Args:
            config: Aggregator configuration. If None, uses defaults.
        """
        super().__init__(metadata_path="organs/D-Monitoring/organs/alert_aggregator.py")
        self._config = config or AggregatorConfig()
        self._db_path = self._config.db_path
        Path(self._db_path).parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

        # Notification handlers
        self._handlers: dict[AlertSeverity, list[Callable]] = {
            severity: [] for severity in AlertSeverity
        }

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

    def process_alert(self, alert: Alert) -> AlertGroup | None:
        """Process an incoming alert through aggregation pipeline.

        Pipeline:
        1. Check silence rules
        2. Check for duplicates
        3. Find or create group
        4. Detect correlations
        5. Trigger notifications

        Args:
            alert: The alert to process

        Returns:
            AlertGroup if the alert was processed, None if silenced/duplicated
        """
        # 1. Check silence rules
        if self._is_silenced(alert):
            logger.info("Alert %s silenced by rules", alert.alert_id)
            return None

        # 2. Check for duplicates
        if self._is_duplicate(alert):
            logger.debug("Alert %s is a duplicate", alert.alert_id)
            return None

        # 3. Find or create group
        group = self._find_or_create_group(alert)

        # 4. Add alert to group
        self._add_alert_to_group(group, alert)

        # 5. Detect correlations
        self._detect_correlations(alert)

        # 6. Trigger notifications
        self._trigger_notifications(group)

        return group

    def create_silence_rule(
        self,
        name: str,
        matcher: dict[str, str],
        duration_hours: float,
        created_by: str = "system",
        comment: str | None = None,
    ) -> SilenceRule:
        """Create a new silence rule.

        Args:
            name: Unique name for the rule
            matcher: Key-value pairs to match against alerts
            duration_hours: Duration of the silence rule
            created_by: Who created this rule
            comment: Optional comment

        Returns:
            The created SilenceRule
        """
        now = time.time()
        start_time = now
        end_time = now + (duration_hours * 3600)

        import json

        with self._conn() as conn:
            cursor = conn.execute(
                "INSERT INTO silence_rules "
                "(name, matcher, start_time, end_time, created_by, comment, active) "
                "VALUES (?, ?, ?, ?, ?, ?, 1)",
                (name, json.dumps(matcher), start_time, end_time, created_by, comment),
            )
            rule_id = cursor.lastrowid

        return SilenceRule(
            id=rule_id,
            name=name,
            matcher=matcher,
            start_time=start_time,
            end_time=end_time,
            created_by=created_by,
            comment=comment,
            active=True,
        )

    def list_silence_rules(self, active_only: bool = True) -> list[SilenceRule]:
        """List silence rules.

        Args:
            active_only: If True, only return active rules

        Returns:
            List of SilenceRule objects
        """
        import json

        with self._conn() as conn:
            if active_only:
                now = time.time()
                rows = conn.execute(
                    "SELECT id, name, matcher, start_time, end_time, created_by, comment, active "
                    "FROM silence_rules "
                    "WHERE active = 1 AND end_time > ? "
                    "ORDER BY end_time ASC",
                    (now,),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT id, name, matcher, start_time, end_time, created_by, comment, active "
                    "FROM silence_rules "
                    "ORDER BY end_time ASC",
                ).fetchall()

        return [
            SilenceRule(
                id=row[0],
                name=row[1],
                matcher=json.loads(row[2]),
                start_time=row[3],
                end_time=row[4],
                created_by=row[5],
                comment=row[6],
                active=bool(row[7]),
            )
            for row in rows
        ]

    def delete_silence_rule(self, rule_id: int) -> None:
        """Delete a silence rule.

        Args:
            rule_id: The rule ID to delete
        """
        with self._conn() as conn:
            conn.execute("DELETE FROM silence_rules WHERE id = ?", (rule_id,))

    def get_active_groups(self) -> list[AlertGroup]:
        """Get all active alert groups.

        Returns:
            List of active AlertGroup objects
        """
        with self._conn() as conn:
            rows = conn.execute(
                "SELECT id, group_key, group_name, created_at, updated_at, "
                "alert_count, severity, status "
                "FROM alert_groups "
                "WHERE status IN ('active', 'acknowledged') "
                "ORDER BY updated_at DESC"
            ).fetchall()

        groups = []
        for row in rows:
            group = AlertGroup(
                id=row[0],
                group_key=row[1],
                group_name=row[2],
                created_at=row[3],
                updated_at=row[4],
                alert_count=row[5],
                severity=AlertSeverity(row[6]),
                status=AlertStatus(row[7]),
            )
            # Load alerts for this group
            group.alerts = self._get_alerts_for_group(group.id)
            groups.append(group)

        return groups

    def acknowledge_group(self, group_id: int) -> None:
        """Acknowledge an alert group.

        Args:
            group_id: The group to acknowledge
        """
        with self._conn() as conn:
            conn.execute(
                "UPDATE alert_groups SET status = 'acknowledged', updated_at = ? WHERE id = ?",
                (time.time(), group_id),
            )

    def resolve_group(self, group_id: int) -> None:
        """Resolve an alert group.

        Args:
            group_id: The group to resolve
        """
        now = time.time()
        with self._conn() as conn:
            conn.execute(
                "UPDATE alert_groups SET status = 'resolved', updated_at = ? WHERE id = ?",
                (now, group_id),
            )
            conn.execute(
                "UPDATE aggregated_alerts SET resolved = 1, resolved_at = ? WHERE group_id = ?",
                (now, group_id),
            )

    def register_handler(
        self,
        severity: AlertSeverity,
        handler: Callable[[AlertGroup], None],
    ) -> None:
        """Register a notification handler for a severity level.

        Args:
            severity: The severity level to handle
            handler: Callable that receives an AlertGroup
        """
        self._handlers[severity].append(handler)

    # ------------------------------------------------------------------
    # Private methods
    # ------------------------------------------------------------------

    def _is_silenced(self, alert: Alert) -> bool:
        """Check if an alert matches any silence rules.

        Args:
            alert: The alert to check

        Returns:
            True if silenced, False otherwise
        """

        now = time.time()
        rules = self.list_silence_rules(active_only=True)

        for rule in rules:
            # Check time window
            if now < rule.start_time or now > rule.end_time:
                continue

            # Check matcher
            if self._matches_rule(alert, rule.matcher):
                return True

        return False

    def _matches_rule(self, alert: Alert, matcher: dict[str, str]) -> bool:
        """Check if an alert matches a silence rule matcher.

        Args:
            alert: The alert to check
            matcher: The matcher dict

        Returns:
            True if matches, False otherwise
        """
        # Check labels
        if alert.labels:
            for key, value in matcher.items():
                alert_value = alert.labels.get(key)
                if alert_value is None:
                    return False
                # Support wildcards
                if "*" in value:
                    pattern = value.replace("*", ".*")
                    import re

                    if not re.match(pattern, alert_value):
                        return False
                elif alert_value != value:
                    return False

        # Check context
        if alert.context:
            for key, value in matcher.items():
                if key in alert.context and alert.context[key] == value:
                    return True

        # Check standard fields
        if "endpoint" in matcher:
            endpoint_pattern = matcher["endpoint"]
            if "*" in endpoint_pattern:
                import re

                pattern = endpoint_pattern.replace("*", ".*")
                if not re.match(pattern, alert.endpoint):
                    return False
            elif alert.endpoint != matcher["endpoint"]:
                return False

        if "severity" in matcher and alert.severity.value != matcher["severity"]:
            return False

        return True

    def _is_duplicate(self, alert: Alert) -> bool:
        """Check if an alert is a duplicate of a recent alert.

        Args:
            alert: The alert to check

        Returns:
            True if duplicate, False otherwise
        """
        dedup_start = time.time() - self._config.dedup_window

        with self._conn() as conn:
            rows = conn.execute(
                "SELECT alert_id FROM aggregated_alerts "
                "WHERE endpoint = ? AND severity = ? AND message = ? "
                "AND timestamp >= ? AND resolved = 0",
                (alert.endpoint, alert.severity.value, alert.message, dedup_start),
            ).fetchall()

        return len(rows) > 0

    def _find_or_create_group(self, alert: Alert) -> AlertGroup:
        """Find an existing group or create a new one for this alert.

        Args:
            alert: The alert to group

        Returns:
            The AlertGroup
        """
        # Generate group key based on alert properties
        group_key = self._generate_group_key(alert)

        # Look for existing group
        with self._conn() as conn:
            row = conn.execute(
                "SELECT id, group_key, group_name, created_at, updated_at, "
                "alert_count, severity, status "
                "FROM alert_groups "
                "WHERE group_key = ? AND status IN ('active', 'acknowledged')",
                (group_key,),
            ).fetchone()

        if row:
            # Update existing group
            now = time.time()
            with self._conn() as conn:
                conn.execute(
                    "UPDATE alert_groups SET updated_at = ?, alert_count = alert_count + 1 "
                    "WHERE id = ?",
                    (now, row[0]),
                )

            return AlertGroup(
                id=row[0],
                group_key=row[1],
                group_name=row[2],
                created_at=row[3],
                updated_at=now,
                alert_count=row[5] + 1,
                severity=AlertSeverity(row[6]),
                status=AlertStatus(row[7]),
            )

        # Create new group
        now = time.time()
        group_name = self._generate_group_name(alert)

        with self._conn() as conn:
            cursor = conn.execute(
                "INSERT INTO alert_groups "
                "(group_key, group_name, created_at, updated_at, alert_count, severity, status) "
                "VALUES (?, ?, ?, ?, 1, ?, 'active')",
                (group_key, group_name, now, now, alert.severity.value),
            )
            group_id = cursor.lastrowid

        return AlertGroup(
            id=group_id,
            group_key=group_key,
            group_name=group_name,
            created_at=now,
            updated_at=now,
            alert_count=1,
            severity=alert.severity,
            status=AlertStatus.ACTIVE,
        )

    def _generate_group_key(self, alert: Alert) -> str:
        """Generate a grouping key for an alert.

        Groups alerts by:
        - Endpoint (normalized)
        - Severity
        - Message prefix (first 50 chars)

        Args:
            alert: The alert to generate a key for

        Returns:
            A group key string
        """
        # Normalize endpoint (remove parameters, etc.)
        endpoint_parts = alert.endpoint.split("?")[0].split("/")
        normalized_endpoint = "/".join(endpoint_parts[:3])  # Keep first 3 parts

        # Get message prefix
        message_prefix = alert.message[:50]

        # Create hash
        key_string = f"{normalized_endpoint}:{alert.severity.value}:{message_prefix}"
        return hashlib.md5(key_string.encode()).hexdigest()

    def _generate_group_name(self, alert: Alert) -> str:
        """Generate a human-readable group name.

        Args:
            alert: The alert to generate a name for

        Returns:
            A group name string
        """
        endpoint_short = alert.endpoint.split("/")[-1][:20]
        severity_upper = alert.severity.value.upper()
        return f"{severity_upper}: {endpoint_short}"

    def _add_alert_to_group(self, group: AlertGroup, alert: Alert) -> None:
        """Add an alert to a group.

        Args:
            group: The group to add to
            alert: The alert to add
        """
        import json

        with self._conn() as conn:
            conn.execute(
                "INSERT INTO aggregated_alerts "
                "(group_id, alert_id, endpoint, severity, message, timestamp, context) "
                "VALUES (?, ?, ?, ?, ?, ?, ?)",
                (
                    group.id,
                    alert.alert_id,
                    alert.endpoint,
                    alert.severity.value,
                    alert.message,
                    alert.timestamp,
                    json.dumps(alert.context) if alert.context else None,
                ),
            )

    def _get_alerts_for_group(self, group_id: int) -> list[Alert]:
        """Get all alerts for a group.

        Args:
            group_id: The group to query

        Returns:
            List of Alert objects
        """
        import json

        with self._conn() as conn:
            rows = conn.execute(
                "SELECT alert_id, endpoint, severity, message, timestamp, context "
                "FROM aggregated_alerts "
                "WHERE group_id = ? "
                "ORDER BY timestamp DESC",
                (group_id,),
            ).fetchall()

        return [
            Alert(
                alert_id=row[0],
                endpoint=row[1],
                severity=AlertSeverity(row[2]),
                message=row[3],
                timestamp=row[4],
                context=json.loads(row[5]) if row[5] else None,
            )
            for row in rows
        ]

    def _detect_correlations(self, alert: Alert) -> None:
        """Detect correlations between this alert and existing alerts.

        Args:
            alert: The alert to check for correlations
        """
        # Look for recent alerts from related endpoints
        correlation_window = self._config.group_window
        window_start = time.time() - correlation_window

        with self._conn() as conn:
            rows = conn.execute(
                "SELECT alert_id, endpoint FROM aggregated_alerts "
                "WHERE timestamp >= ? AND resolved = 0 "
                "ORDER BY timestamp DESC LIMIT 50",
                (window_start,),
            ).fetchall()

        for row in rows:
            other_alert_id, other_endpoint = row[0], row[1]

            # Check for topological correlation (same domain)
            if self._are_related_endpoints(alert.endpoint, other_endpoint):
                self._record_correlation(
                    alert.alert_id,
                    other_alert_id,
                    CorrelationType.TOPOLOGICAL,
                    confidence=0.8,
                )

    def _are_related_endpoints(self, endpoint1: str, endpoint2: str) -> bool:
        """Check if two endpoints are topologically related.

        Args:
            endpoint1: First endpoint
            endpoint2: Second endpoint

        Returns:
            True if related, False otherwise
        """
        # Extract domain
        domain1 = endpoint1.split("/")[1] if "/" in endpoint1 else ""
        domain2 = endpoint2.split("/")[1] if "/" in endpoint2 else ""

        return domain1 == domain2 and domain1 != ""

    def _record_correlation(
        self,
        alert_id: str,
        correlated_alert_id: str,
        correlation_type: CorrelationType,
        confidence: float,
    ) -> None:
        """Record a correlation between two alerts.

        Args:
            alert_id: The root alert ID
            correlated_alert_id: The correlated alert ID
            correlation_type: Type of correlation
            confidence: Confidence score (0.0 to 1.0)
        """
        with self._conn() as conn:
            conn.execute(
                "INSERT INTO alert_correlations "
                "(root_alert_id, correlated_alert_id, correlation_type, confidence, created_at) "
                "VALUES (?, ?, ?, ?, ?)",
                (alert_id, correlated_alert_id, correlation_type.value, confidence, time.time()),
            )

    def _trigger_notifications(self, group: AlertGroup) -> None:
        """Trigger notification handlers for a group.

        Args:
            group: The alert group
        """
        handlers = self._handlers.get(group.severity, [])
        for handler in handlers:
            try:
                handler(group)
            except Exception:
                logger.exception("Notification handler failed for group %d", group.id)

    def cleanup_old_groups(self) -> int:
        """Clean up old resolved groups.

        Returns:
            Number of groups cleaned up
        """
        cutoff = time.time() - (self._config.max_group_age * 3600)

        with self._conn() as conn:
            cursor = conn.execute(
                "DELETE FROM alert_groups WHERE status = 'resolved' AND updated_at < ?",
                (cutoff,),
            )
            deleted = cursor.rowcount

            # Also delete orphaned alerts
            conn.execute(
                "DELETE FROM aggregated_alerts WHERE group_id NOT IN (SELECT id FROM alert_groups)",
            )

        return deleted
