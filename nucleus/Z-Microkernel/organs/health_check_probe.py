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
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Health Check Probe ≡ Module
# 内涵 ≝ {Health, Check, Probe}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, HealthCheckProbe)}
# 功能 ⊢ {Health_Check, Check_Probe, Probe_Init}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: microkernel
# status: active
# ---

import logging
import time
from collections import deque
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except ImportError as exc:
    raise RuntimeError(
        "HealthCheckProbe requires BaseMembrane; refusing to degrade silently "
        "to an in-module stub."
    ) from exc


logger = logging.getLogger(__name__)

_HEALTH_CHECK_OPERATIONAL_ERRORS = (
    AttributeError,
    OSError,
    RuntimeError,
    TypeError,
    ValueError,
)


@dataclass
class ProbeResult:
    component: str
    healthy: bool
    latency_ms: float
    message: str = ""
    details: dict = field(default_factory=dict)
    timestamp: str = field(default_factory=lambda: datetime.now(UTC).isoformat())

    def to_observability_envelope(self) -> dict[str, Any]:
        """Normalize probe output for product-facing troubleshooting."""

        failure: dict[str, str] | None = None
        error_type = self.details.get("error_type")
        if error_type is not None:
            failure = {"type": str(error_type), "message": self.message}

        if self.healthy:
            status = "ok"
            severity = "info"
        elif failure is not None:
            status = "error"
            severity = "error"
        else:
            status = "degraded"
            severity = "warning"

        return {
            "envelope_version": "1.0",
            "signal": "health",
            "component": self.component,
            "status": status,
            "severity": severity,
            "message": self.message,
            "timestamp": self.timestamp,
            "failure": failure,
            "context": {
                "healthy": self.healthy,
                "latency_ms": self.latency_ms,
                "details": self.details,
            },
        }


class HealthCheckProbe(BaseMembrane):
    """Probes registered components for health and tracks history."""

    MAX_HISTORY = 100

    def __init__(self, metadata_path: str = "health_check_probe") -> None:
        super().__init__(metadata_path=metadata_path)
        self._checks: dict[str, Callable[[], bool]] = {}
        self._history: dict[str, deque[ProbeResult]] = {}
        self._synthetic: dict[str, float] = {}

    def register_check(self, component: str, check_fn: Callable[[], bool]) -> None:
        self._checks[component] = check_fn
        self._history.setdefault(component, deque(maxlen=self.MAX_HISTORY))
        logger.info("Registered health check for %s", component)

    def check(self, component: str) -> ProbeResult:
        if component not in self._checks:
            return ProbeResult(
                component=component,
                healthy=False,
                latency_ms=0.0,
                message=f"No check registered for {component!r}",
            )

        start = time.monotonic()
        try:
            healthy = bool(self._checks[component]())
        except _HEALTH_CHECK_OPERATIONAL_ERRORS as exc:
            latency = (time.monotonic() - start) * 1000
            result = ProbeResult(
                component=component,
                healthy=False,
                latency_ms=latency,
                message=str(exc),
                details={"error_type": type(exc).__name__},
            )
        else:
            latency = (time.monotonic() - start) * 1000
            msg = ""

            threshold = self._synthetic.get(component)
            if threshold is not None and latency > threshold:
                healthy = False
                msg = f"Latency {latency:.1f}ms exceeds threshold {threshold:.1f}ms"

            result = ProbeResult(
                component=component,
                healthy=healthy,
                latency_ms=latency,
                message=msg,
            )

        self._history.setdefault(component, deque(maxlen=self.MAX_HISTORY)).append(
            result
        )
        return result

    def check_all(self) -> list[ProbeResult]:
        return [self.check(component) for component in self._checks]

    def get_aggregate_health(self) -> dict:
        results = self.check_all()
        healthy_count = sum(1 for r in results if r.healthy)
        total = len(results)
        return {
            "overall": "healthy" if healthy_count == total and total > 0 else "degraded",
            "healthy_count": healthy_count,
            "total": total,
            "components": {r.component: r.healthy for r in results},
        }

    def get_degraded_components(self) -> list[str]:
        results = self.check_all()
        return [r.component for r in results if not r.healthy]

    def get_check_history(
        self, component: str, count: int = 10
    ) -> list[ProbeResult]:
        history = self._history.get(component, deque())
        items = list(history)
        return items[-count:]

    def register_synthetic(
        self, component: str, latency_threshold_ms: float
    ) -> None:
        self._synthetic[component] = latency_threshold_ms
        logger.info(
            "Registered synthetic threshold for %s: %.1fms",
            component,
            latency_threshold_ms,
        )
