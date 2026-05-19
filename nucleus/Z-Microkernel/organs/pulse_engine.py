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
# Pulse Engine ≡ Engine
# 内涵 ≝ {Pulse, Engine}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, PulseEngine)}
# 功能 ⊢ {Pulse_Engine, Init_Pulse, Validate_Engine}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: microkernel
# status: active
# ---

import logging
import time
from dataclasses import dataclass

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

logger = logging.getLogger(__name__)


@dataclass
class PulseEvent:
    timestamp: float
    source: str
    metrics: dict
    health: str = "healthy"


class PulseEngine(BaseMembrane):
    """Heartbeat / liveness monitoring for system components."""

    def __init__(self, metadata_path: str = "pulse_engine"):
        super().__init__(metadata_path=metadata_path)
        self._history: dict[str, list[PulseEvent]] = {}
        self._registered: set[str] = set()

    # ------------------------------------------------------------------
    # Registration
    # ------------------------------------------------------------------

    def register_source(self, source: str) -> None:
        self._registered.add(source)
        self._history.setdefault(source, [])

    # ------------------------------------------------------------------
    # Emit
    # ------------------------------------------------------------------

    def emit_pulse(
        self,
        source: str,
        metrics: dict,
        health: str = "healthy",
    ) -> None:
        pulse = PulseEvent(
            timestamp=time.time(),
            source=source,
            metrics=metrics,
            health=health,
        )
        self._history.setdefault(source, []).append(pulse)
        if source not in self._registered:
            self._registered.add(source)

    # ------------------------------------------------------------------
    # Query
    # ------------------------------------------------------------------

    def get_latest_pulse(self, source: str | None = None) -> PulseEvent | None:
        if source is not None:
            history = self._history.get(source, [])
            return history[-1] if history else None
        latest: PulseEvent | None = None
        for history in self._history.values():
            if history and (latest is None or history[-1].timestamp > latest.timestamp):
                latest = history[-1]
        return latest

    def get_pulse_history(
        self, source: str, count: int = 10
    ) -> list[PulseEvent]:
        return self._history.get(source, [])[-count:]

    def get_system_health(self) -> dict:
        health_map: dict[str, str] = {}
        for source in self._registered:
            history = self._history.get(source, [])
            if history:
                health_map[source] = history[-1].health
            else:
                health_map[source] = "unknown"
        return health_map

    def check_liveness(
        self, source: str, max_age_seconds: float = 30
    ) -> bool:
        history = self._history.get(source, [])
        if not history:
            return False
        return (time.time() - history[-1].timestamp) <= max_age_seconds

    def get_stale_sources(
        self, max_age_seconds: float = 30
    ) -> list[str]:
        now = time.time()
        stale: list[str] = []
        for source in self._registered:
            history = self._history.get(source, [])
            if not history or (now - history[-1].timestamp) > max_age_seconds:
                stale.append(source)
        return sorted(stale)
