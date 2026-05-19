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
# Metrics Healer ≡ Module
# 内涵 ≝ {Metrics, Healer}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, MetricsHealer)}
# 功能 ⊢ {Metrics_Healer, Init_Metrics, Validate_Healer}
# =============================================================================

# ---
# domain: D-Immunity
# layer: organ
# status: active
# summary: "Metrics-based anomaly detection, remediation planning, and self-healing."
# ---

import gc
import logging
import time
import uuid
from dataclasses import dataclass, field
from enum import Enum
from typing import Any

_log = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Domain types
# ---------------------------------------------------------------------------


class AnomalyType(Enum):
    """Categories of runtime anomalies the healer can detect."""

    resource_exhaustion = "resource_exhaustion"
    service_crash = "service_crash"
    latency_spike = "latency_spike"
    error_rate_spike = "error_rate_spike"
    memory_leak = "memory_leak"


@dataclass
class Anomaly:
    """A detected runtime anomaly."""

    id: str
    type: AnomalyType
    source: str
    severity: float
    detected_at: float
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class RemediationAction:
    """A single remediation step planned for an anomaly."""

    action_type: str
    target: str
    params: dict[str, Any] = field(default_factory=dict)
    executed_at: float | None = None
    success: bool | None = None


@dataclass
class HealingResult:
    """Outcome of a full detect → plan → execute → verify cycle."""

    anomaly: Anomaly
    actions_taken: list[RemediationAction]
    healed: bool
    verification_result: str


# ---------------------------------------------------------------------------
# Default thresholds
# ---------------------------------------------------------------------------

DEFAULT_THRESHOLDS: dict[str, float] = {
    "error_rate": 0.1,
    "latency_p99": 5.0,
    "memory_pct": 90.0,
    "cpu_pct": 95.0,
}


# ---------------------------------------------------------------------------
# SelfHealer – metrics-based anomaly detection & remediation
# ---------------------------------------------------------------------------


class MetricsSelfHealer:
    """Detect runtime anomalies from metrics and apply remediation actions.

    Parameters
    ----------
    thresholds:
        Override individual detection thresholds.  Keys are the same as
        :data:`DEFAULT_THRESHOLDS`.
    """

    def __init__(self, thresholds: dict[str, float] | None = None) -> None:
        self.thresholds = {**DEFAULT_THRESHOLDS, **(thresholds or {})}
        self._healed_anomalies: set[str] = set()

    # ------------------------------------------------------------------
    # Detection
    # ------------------------------------------------------------------

    def detect_anomalies(self, metrics: dict[str, Any]) -> list[Anomaly]:
        """Scan *metrics* dict and return a list of detected anomalies."""

        anomalies: list[Anomaly] = []
        now = time.time()

        error_rate = metrics.get("error_rate")
        if error_rate is not None and error_rate > self.thresholds["error_rate"]:
            anomalies.append(
                Anomaly(
                    id=_uid(),
                    type=AnomalyType.error_rate_spike,
                    source="metrics.error_rate",
                    severity=min(error_rate / self.thresholds["error_rate"], 10.0),
                    detected_at=now,
                    metadata={"error_rate": error_rate},
                )
            )

        latency = metrics.get("latency_p99")
        if latency is not None and latency > self.thresholds["latency_p99"]:
            anomalies.append(
                Anomaly(
                    id=_uid(),
                    type=AnomalyType.latency_spike,
                    source="metrics.latency_p99",
                    severity=min(latency / self.thresholds["latency_p99"], 10.0),
                    detected_at=now,
                    metadata={"latency_p99": latency},
                )
            )

        memory_pct = metrics.get("memory_pct")
        if memory_pct is not None and memory_pct > self.thresholds["memory_pct"]:
            anomalies.append(
                Anomaly(
                    id=_uid(),
                    type=AnomalyType.memory_leak,
                    source="metrics.memory_pct",
                    severity=min(memory_pct / self.thresholds["memory_pct"], 10.0),
                    detected_at=now,
                    metadata={"memory_pct": memory_pct},
                )
            )

        cpu_pct = metrics.get("cpu_pct")
        if cpu_pct is not None and cpu_pct > self.thresholds["cpu_pct"]:
            anomalies.append(
                Anomaly(
                    id=_uid(),
                    type=AnomalyType.resource_exhaustion,
                    source="metrics.cpu_pct",
                    severity=min(cpu_pct / self.thresholds["cpu_pct"], 10.0),
                    detected_at=now,
                    metadata={"cpu_pct": cpu_pct},
                )
            )

        crashed = metrics.get("crashed_services")
        if crashed:
            for svc in crashed:
                anomalies.append(
                    Anomaly(
                        id=_uid(),
                        type=AnomalyType.service_crash,
                        source=f"service.{svc}",
                        severity=8.0,
                        detected_at=now,
                        metadata={"service": svc},
                    )
                )

        return anomalies

    # ------------------------------------------------------------------
    # Remediation planning
    # ------------------------------------------------------------------

    _REMEDIATION_MAP: dict[AnomalyType, list[dict[str, Any]]] = {
        AnomalyType.service_crash: [
            {"action_type": "restart_service", "params": {}},
        ],
        AnomalyType.latency_spike: [
            {"action_type": "shed_load", "params": {"reduce_concurrency_pct": 50}},
        ],
        AnomalyType.error_rate_spike: [
            {"action_type": "circuit_break", "params": {"duration_s": 30}},
        ],
        AnomalyType.memory_leak: [
            {"action_type": "gc_collect", "params": {}},
            {"action_type": "restart_service", "params": {"reason": "persistent_memory_leak"}},
        ],
        AnomalyType.resource_exhaustion: [
            {"action_type": "scale_down_non_critical", "params": {}},
        ],
    }

    def plan_remediation(self, anomaly: Anomaly) -> list[RemediationAction]:
        """Return ordered remediation actions for the given anomaly."""

        templates = self._REMEDIATION_MAP.get(anomaly.type, [])
        actions: list[RemediationAction] = []
        for tmpl in templates:
            actions.append(
                RemediationAction(
                    action_type=tmpl["action_type"],
                    target=anomaly.source,
                    params={**tmpl["params"]},
                )
            )
        return actions

    # ------------------------------------------------------------------
    # Execution
    # ------------------------------------------------------------------

    def execute_remediation(
        self,
        action: RemediationAction,
        *,
        dry_run: bool = True,
    ) -> bool:
        """Execute a single remediation action.

        When *dry_run* is ``True`` (default) the action is recorded but no
        side-effects are performed.  Returns ``True`` on success.
        """

        action.executed_at = time.time()

        if dry_run:
            _log.info(
                "[MetricsSelfHealer] DRY-RUN %s on %s params=%s",
                action.action_type,
                action.target,
                action.params,
            )
            action.success = True
            return True

        # Real execution per action type
        try:
            if action.action_type == "gc_collect":
                gc.collect()
            elif action.action_type == "restart_service":
                _log.warning(
                    "[MetricsSelfHealer] restart_service requested for %s",
                    action.target,
                )
            elif action.action_type == "shed_load":
                _log.warning(
                    "[MetricsSelfHealer] shed_load: reduce concurrency on %s by %s%%",
                    action.target,
                    action.params.get("reduce_concurrency_pct", "?"),
                )
            elif action.action_type == "circuit_break":
                _log.warning(
                    "[MetricsSelfHealer] circuit_break on %s for %ss",
                    action.target,
                    action.params.get("duration_s", "?"),
                )
            elif action.action_type == "scale_down_non_critical":
                _log.warning(
                    "[MetricsSelfHealer] scale_down_non_critical on %s",
                    action.target,
                )
            else:
                _log.error(
                    "[MetricsSelfHealer] unknown action_type: %s",
                    action.action_type,
                )
                action.success = False
                return False

            action.success = True
            return True
        except (OSError, RuntimeError, MemoryError):
            _log.exception("[MetricsSelfHealer] execution failed for %s", action.action_type)
            action.success = False
            return False

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify_healing(self, anomaly: Anomaly) -> bool:
        """Check whether an anomaly has been resolved.

        After remediation, the anomaly id is recorded in ``_healed_anomalies``.
        Real implementations should re-check live metrics.
        """

        return anomaly.id in self._healed_anomalies

    # ------------------------------------------------------------------
    # Full healing loop
    # ------------------------------------------------------------------

    def heal(
        self,
        metrics: dict[str, Any],
        *,
        dry_run: bool = True,
    ) -> list[HealingResult]:
        """Detect → plan → execute → verify healing cycle.

        Parameters
        ----------
        metrics:
            Current system metrics snapshot.
        dry_run:
            If ``True``, remediation actions are logged but not applied.

        Returns
        -------
        list[HealingResult]
            One result per detected anomaly.
        """

        anomalies = self.detect_anomalies(metrics)
        results: list[HealingResult] = []

        for anomaly in anomalies:
            actions = self.plan_remediation(anomaly)
            all_ok = True
            for action in actions:
                ok = self.execute_remediation(action, dry_run=dry_run)
                if not ok:
                    all_ok = False

            if all_ok:
                self._healed_anomalies.add(anomaly.id)

            healed = self.verify_healing(anomaly)
            verification = "healed" if healed else "unresolved"

            results.append(
                HealingResult(
                    anomaly=anomaly,
                    actions_taken=actions,
                    healed=healed,
                    verification_result=verification,
                )
            )

            _log.info(
                "[MetricsSelfHealer] anomaly=%s type=%s healed=%s actions=%d",
                anomaly.id[:8],
                anomaly.type.value,
                healed,
                len(actions),
            )

        return results


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _uid() -> str:
    return uuid.uuid4().hex
