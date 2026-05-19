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
# Synapse Health Probe ≡ Module
# 内涵 ≝ {Synapse, Health, Probe}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, SynapseHealthProbe)}
# 功能 ⊢ {Synapse_Health, Health_Probe, Probe_Init}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: mesh
# status: active
# description: Health probing for synapse connections in the mesh layer
# ---

import enum
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime


class HealthStatus(enum.Enum):
    """Status of a synapse health check."""

    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNHEALTHY = "unhealthy"
    UNKNOWN = "unknown"


@dataclass
class ProbeResult:
    """Result of a single health probe."""

    synapse_id: str
    status: HealthStatus
    latency_ms: float
    last_check: datetime
    error_msg: str | None = None


class SynapseHealthProbe:
    """Probes and tracks health of synapse connections.

    Thread-safe implementation for monitoring synapse health with
    automatic degradation and recovery support.
    """

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._synapses: dict[str, Callable[[], bool]] = {}
        self._history: dict[str, list[ProbeResult]] = {}
        self._status_overrides: dict[str, HealthStatus] = {}
        self._capabilities: dict[str, dict[str, object]] = {}
        self._thresholds: dict[str, float] = {}

    def register_synapse(
        self,
        synapse_id: str,
        check_fn: Callable[[], bool],
        capabilities: dict[str, object] | None = None,
    ) -> None:
        """Register a synapse with its health-check callable."""
        with self._lock:
            if synapse_id in self._synapses:
                raise ValueError(f"Synapse {synapse_id!r} already registered")
            self._synapses[synapse_id] = check_fn
            self._history[synapse_id] = []
            self._capabilities[synapse_id] = capabilities or {}

    def unregister_synapse(self, synapse_id: str) -> None:
        """Remove a synapse from monitoring."""
        with self._lock:
            if synapse_id not in self._synapses:
                raise KeyError(f"Synapse {synapse_id!r} not registered")
            del self._synapses[synapse_id]
            self._history.pop(synapse_id, None)
            self._status_overrides.pop(synapse_id, None)
            self._capabilities.pop(synapse_id, None)
            self._thresholds.pop(synapse_id, None)

    def probe(self, synapse_id: str) -> ProbeResult:
        """Probe a single synapse and return the result."""
        with self._lock:
            if synapse_id not in self._synapses:
                raise KeyError(f"Synapse {synapse_id!r} not registered")
            check_fn = self._synapses[synapse_id]

        start = time.monotonic()
        error_msg: str | None = None
        status: HealthStatus
        try:
            ok = check_fn()
            latency_ms = (time.monotonic() - start) * 1000
            status = HealthStatus.HEALTHY if ok else HealthStatus.UNHEALTHY
        except (OSError, RuntimeError, ConnectionError, TimeoutError) as exc:
            latency_ms = (time.monotonic() - start) * 1000
            status = HealthStatus.UNHEALTHY
            error_msg = str(exc)

        with self._lock:
            override = self._status_overrides.get(synapse_id)
            if override is not None:
                status = override

            result = ProbeResult(
                synapse_id=synapse_id,
                status=status,
                latency_ms=latency_ms,
                last_check=datetime.now(UTC),
                error_msg=error_msg,
            )
            if synapse_id in self._history:
                self._history[synapse_id].append(result)
            return result

    def probe_all(self) -> dict[str, ProbeResult]:
        """Probe all registered synapses."""
        with self._lock:
            ids = list(self._synapses.keys())
        results: dict[str, ProbeResult] = {}
        for sid in ids:
            results[sid] = self.probe(sid)
        return results

    def get_degraded(self) -> list[str]:
        """Return list of synapse IDs currently in DEGRADED status."""
        with self._lock:
            degraded: list[str] = []
            for sid, history in self._history.items():
                if history and history[-1].status == HealthStatus.DEGRADED:
                    degraded.append(sid)
                elif self._status_overrides.get(sid) == HealthStatus.DEGRADED:
                    degraded.append(sid)
            return degraded

    def auto_degrade(self, synapse_id: str, threshold_ms: float) -> None:
        """Mark synapse as degraded if latest latency exceeds threshold."""
        with self._lock:
            if synapse_id not in self._synapses:
                raise KeyError(f"Synapse {synapse_id!r} not registered")
            self._thresholds[synapse_id] = threshold_ms
            history = self._history.get(synapse_id, [])
            if history and history[-1].latency_ms > threshold_ms:
                self._status_overrides[synapse_id] = HealthStatus.DEGRADED
                history[-1] = ProbeResult(
                    synapse_id=synapse_id,
                    status=HealthStatus.DEGRADED,
                    latency_ms=history[-1].latency_ms,
                    last_check=history[-1].last_check,
                    error_msg=history[-1].error_msg,
                )

    def auto_recover(self, synapse_id: str) -> None:
        """Mark synapse as healthy if latest probe succeeded."""
        with self._lock:
            if synapse_id not in self._synapses:
                raise KeyError(f"Synapse {synapse_id!r} not registered")
            history = self._history.get(synapse_id, [])
            if history and history[-1].status in (
                HealthStatus.HEALTHY,
                HealthStatus.DEGRADED,
            ):
                self._status_overrides.pop(synapse_id, None)
                history[-1] = ProbeResult(
                    synapse_id=synapse_id,
                    status=HealthStatus.HEALTHY,
                    latency_ms=history[-1].latency_ms,
                    last_check=history[-1].last_check,
                    error_msg=None,
                )

    def get_health_history(self, synapse_id: str, limit: int = 10) -> list[ProbeResult]:
        """Return recent probe history for a synapse."""
        with self._lock:
            if synapse_id not in self._synapses:
                raise KeyError(f"Synapse {synapse_id!r} not registered")
            history = self._history.get(synapse_id, [])
            return list(history[-limit:])

    def capability_declaration(self, synapse_id: str) -> dict[str, object]:
        """Return declared capabilities for a synapse."""
        with self._lock:
            if synapse_id not in self._synapses:
                raise KeyError(f"Synapse {synapse_id!r} not registered")
            return dict(self._capabilities.get(synapse_id, {}))
