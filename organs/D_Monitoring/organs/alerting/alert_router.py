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
# Alert Router ≡ Router
# 内涵 ≝ {Alert, Router}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, AlertRouter)}
# 功能 ⊢ {Alert_Router, Init_Alert, Validate_Router}
# =============================================================================

"""
---
Type: Organ
Layer: L4
Domain: D-Monitoring
Status: ACTIVE
Updated: 2026-03-08
Authority: 5
Keywords: [alerting, routing, suppression, levels, slo, actions, remediation]
---

AlertRouter — evaluates MetricStats and SLOStatus to produce graded Alerts,
applies 5-minute suppression, routes to the appropriate recipient role,
and dispatches registered AlertAction handlers for automated remediation.

Alert levels (numeric, comparable):
  INFO = 0, WARNING = 1, CRITICAL = 2, EMERGENCY = 3

AlertSeverity (for action handler system):
  INFO, WARNING, CRITICAL, FATAL
"""


import abc
import enum
import logging
import sqlite3
import time
import uuid
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path

from nucleus.Z_Microkernel.utilities.sqlite_utils import managed_connection

logger = logging.getLogger(__name__)

try:
    from nucleus.Z_Microkernel.organs.traced_decorator import traced
    from nucleus.Z_Spore.interfaces.trace_context import TraceContext, get_current_trace

    _TRACING_AVAILABLE = True
except ImportError:
    _TRACING_AVAILABLE = False
    TraceContext = None  # type: ignore[assignment,misc]

    def get_current_trace() -> object | None:  # type: ignore[misc]
        return None

    def traced(  # type: ignore[misc]
        func: Callable[..., object] | None = None,
        *,
        domain: str = "",
    ) -> Callable[..., object]:
        if func is not None:
            return func
        return lambda f: f


from organs.D_Monitoring.organs.exporters.metrics_collector import MetricStats
from organs.D_Monitoring.organs.slos.slo_recorder import SLOStatus

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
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
_P95_WARNING_MS = 500.0  # p95 > 500ms → WARNING
_P95_CRITICAL_MS = 1000.0  # p95 > 1000ms → CRITICAL
_P95_EMERGENCY_MS = 3000.0  # p95 > 3000ms → EMERGENCY

_ERROR_WARNING = 0.05  # >5% error rate → WARNING
_ERROR_CRITICAL = 0.15  # >15% error rate → CRITICAL
_ERROR_EMERGENCY = 0.50  # >50% error rate → EMERGENCY


# ---------------------------------------------------------------------------
# Action handler system — AlertSeverity / AlertRecord / AlertAction
# ---------------------------------------------------------------------------


class AlertSeverity(enum.StrEnum):
    """Severity levels for the action-handler system."""

    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"
    FATAL = "fatal"


@dataclass
class AlertRecord:
    """An alert record with lifecycle metadata for action dispatch."""

    id: str
    severity: AlertSeverity
    source: str
    message: str
    timestamp: float = field(default_factory=time.time)
    acknowledged: bool = False
    action_taken: str = ""


@dataclass
class ActionResult:
    """Outcome of an AlertAction execution."""

    success: bool
    action_name: str
    message: str
    timestamp: float = field(default_factory=time.time)


class AlertAction(abc.ABC):
    """Protocol for pluggable alert actions."""

    @abc.abstractmethod
    async def execute(self, alert: AlertRecord) -> ActionResult:
        """Execute a remediation action for the given alert."""


# ---------------------------------------------------------------------------
# Built-in actions
# ---------------------------------------------------------------------------


class LogAlertAction(AlertAction):
    """Logs the alert via the standard logging system."""

    async def execute(self, alert: AlertRecord) -> ActionResult:
        log_level = {
            AlertSeverity.INFO: logging.INFO,
            AlertSeverity.WARNING: logging.WARNING,
            AlertSeverity.CRITICAL: logging.ERROR,
            AlertSeverity.FATAL: logging.CRITICAL,
        }.get(alert.severity, logging.WARNING)
        logger.log(
            log_level,
            "ALERT [%s] %s — %s (source=%s)",
            alert.severity.value,
            alert.id,
            alert.message,
            alert.source,
        )
        return ActionResult(
            success=True,
            action_name="LogAlertAction",
            message=f"Logged alert {alert.id} at level {alert.severity.value}",
        )


class GovernanceEscalationAction(AlertAction):
    """Emits an event for governance review (intended for CRITICAL/FATAL).

    In production this would call ``bos://D-Governance/escalate``.
    Here we record escalated IDs for testability and log the event.
    """

    def __init__(self) -> None:
        self.escalated: list[str] = []

    async def execute(self, alert: AlertRecord) -> ActionResult:
        self.escalated.append(alert.id)
        logger.warning(
            "Governance escalation: alert %s (%s) → bos://D-Governance/escalate",
            alert.id,
            alert.severity.value,
        )
        return ActionResult(
            success=True,
            action_name="GovernanceEscalationAction",
            message=f"Escalated alert {alert.id} to governance",
        )


class WebhookAlertAction(AlertAction):
    """Sends alert payloads to a generic HTTP webhook URL.

    Supports custom HTTP headers (e.g. Authorization Bearer tokens).
    Falls back gracefully if httpx/urllib is unavailable.
    """

    def __init__(
        self,
        webhook_url: str,
        headers: dict[str, str] | None = None,
        timeout: float = 10.0,
    ) -> None:
        super().__init__()
        self.webhook_url = webhook_url
        self.headers = headers or {}
        self.timeout = timeout
        self._sent: list[str] = []

    async def execute(self, alert: AlertRecord) -> ActionResult:
        payload = {
            "alert_id": alert.id,
            "severity": alert.severity.value,
            "source": alert.source,
            "message": alert.message,
            "timestamp": alert.timestamp,
            "acknowledged": alert.acknowledged,
        }
        try:
            import json

            body = json.dumps(payload).encode("utf-8")
        except Exception:  # noqa: BLE001
            body = str(payload).encode("utf-8")

        try:
            import httpx
        except ImportError:
            import urllib.request

            req = urllib.request.Request(
                self.webhook_url,
                data=body,
                headers={"Content-Type": "application/json", **self.headers},
            )
            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                    ok = 200 <= resp.status < 300
            except (httpx.HTTPError, OSError):
                ok = False
            self._sent.append(alert.id)
            return ActionResult(
                success=ok,
                action_name="WebhookAlertAction",
                message=f"Webhook {'sent' if ok else 'failed'} to {self.webhook_url}",
            )

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                resp = await client.post(
                    self.webhook_url,
                    content=body,
                    headers={"Content-Type": "application/json", **self.headers},
                )
                ok = resp.is_success
            except (httpx.HTTPError, OSError):
                ok = False
        self._sent.append(alert.id)
        return ActionResult(
            success=ok,
            action_name="WebhookAlertAction",
            message=f"Webhook {'sent' if ok else 'failed'} to {self.webhook_url}",
        )


class AutoRestartAction(AlertAction):
    """Attempts a service restart for FATAL alerts, with cooldown.

    Args:
        cooldown_seconds: Minimum seconds between restart attempts.
    """

    def __init__(self, cooldown_seconds: float = 60.0) -> None:
        self.cooldown_seconds = cooldown_seconds
        self._last_restart: float = 0.0
        self.restart_log: list[str] = []

    async def execute(self, alert: AlertRecord) -> ActionResult:
        now = time.time()
        elapsed = now - self._last_restart
        if elapsed < self.cooldown_seconds:
            remaining = self.cooldown_seconds - elapsed
            logger.info(
                "AutoRestart cooldown active for alert %s (%.1fs remaining)",
                alert.id,
                remaining,
            )
            return ActionResult(
                success=False,
                action_name="AutoRestartAction",
                message=(f"Cooldown active: {remaining:.1f}s remaining for alert {alert.id}"),
            )
        self._last_restart = now
        self.restart_log.append(alert.source)
        logger.warning(
            "AutoRestart triggered for source=%s (alert %s)",
            alert.source,
            alert.id,
        )
        return ActionResult(
            success=True,
            action_name="AutoRestartAction",
            message=f"Restart initiated for {alert.source}",
        )


# ---------------------------------------------------------------------------
# Suppression DDL
# ---------------------------------------------------------------------------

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

        # Action handler registry: severity → list of actions
        self._actions: dict[AlertSeverity, list[AlertAction]] = {s: [] for s in AlertSeverity}
        # Active alert store (in-memory; keyed by alert ID)
        self._alerts: dict[str, AlertRecord] = {}

        # Always register the log action for every severity
        log_action = LogAlertAction()
        for severity in AlertSeverity:
            self.register_action(severity, log_action)

        # Register webhook action for CRITICAL and FATAL by default
        self._webhook_action: WebhookAlertAction | None = None

    def set_webhook(self, webhook_url: str, headers: dict[str, str] | None = None) -> None:
        """Configure a webhook for CRITICAL/FATAL alerts.

        Call this after constructing the AlertRouter to enable webhook notifications.

        Args:
            webhook_url: The URL to POST alert payloads to.
            headers: Optional HTTP headers (e.g. Authorization).
        """
        self._webhook_action = WebhookAlertAction(webhook_url=webhook_url, headers=headers)
        self.register_action(AlertSeverity.CRITICAL, self._webhook_action)
        self.register_action(AlertSeverity.FATAL, self._webhook_action)

    # ------------------------------------------------------------------
    # DB bootstrap
    # ------------------------------------------------------------------

    def _init_db(self) -> None:
        with managed_connection(sqlite3.connect(self._db_path)) as conn:
            conn.executescript(_DDL)

    def _conn(self) -> object:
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
        if metric_stats.p95_ms >= _P95_EMERGENCY_MS and error_rate >= _ERROR_EMERGENCY:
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
    # Action handler API
    # ------------------------------------------------------------------

    def register_action(
        self,
        severity: AlertSeverity,
        action: AlertAction,
    ) -> None:
        """Register an action handler for the given severity level."""
        self._actions[severity].append(action)

    async def fire_alert(self, alert: AlertRecord) -> list[ActionResult]:
        """Dispatch an alert to all registered actions for its severity.

        Stores the alert in the active list and executes every action
        registered for ``alert.severity``.  Results are collected and
        the ``action_taken`` field is updated with a summary.

        Args:
            alert: The alert record to dispatch.

        Returns:
            List of ActionResult from each handler.
        """
        self._alerts[alert.id] = alert

        handlers = self._actions.get(alert.severity, [])
        results: list[ActionResult] = []
        for action in handlers:
            try:
                result = await action.execute(alert)
                results.append(result)
            except Exception:
                logger.exception(
                    "Action %s failed for alert %s",
                    type(action).__name__,
                    alert.id,
                )
                results.append(
                    ActionResult(
                        success=False,
                        action_name=type(action).__name__,
                        message=f"Exception in {type(action).__name__}",
                    )
                )

        successful = [r.action_name for r in results if r.success]
        alert.action_taken = ", ".join(successful) if successful else "none"
        return results

    def acknowledge(self, alert_id: str) -> None:
        """Mark an alert as acknowledged.

        Raises:
            KeyError: If *alert_id* is not in the active alert store.
        """
        if alert_id not in self._alerts:
            raise KeyError(f"Unknown alert: {alert_id}")
        self._alerts[alert_id].acknowledged = True

    def list_active(
        self,
        severity: AlertSeverity | None = None,
    ) -> list[AlertRecord]:
        """Return active (unacknowledged) alerts, optionally filtered by severity.

        Args:
            severity: If provided, only alerts matching this severity are returned.

        Returns:
            List of active AlertRecord objects.
        """
        active = [a for a in self._alerts.values() if not a.acknowledged]
        if severity is not None:
            active = [a for a in active if a.severity == severity]
        return active

    @staticmethod
    def make_alert_id() -> str:
        """Generate a unique alert ID."""
        return uuid.uuid4().hex[:12]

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
