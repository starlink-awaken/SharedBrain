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
# Slo Registry ≡ Module
# 内涵 ≝ {Slo, Registry}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, SloRegistry)}
# 功能 ⊢ {Slo_Registry, Init_Slo, Validate_Registry}
# =============================================================================

# ---
# domain: D-Monitoring
# layer: organ
# status: active
# ---

import time
from dataclasses import dataclass
from typing import Any

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane


@dataclass
class SLODefinition:
    slo_id: str
    service: str
    metric: str
    target: float
    window_seconds: int
    description: str


@dataclass
class ErrorBudget:
    slo_id: str
    total_budget: float
    consumed: float
    remaining: float
    burn_rate: float


@dataclass
class _Measurement:
    value: float
    timestamp: float


class SLORegistry(BaseMembrane):
    """Service Level Objective registry with error budget tracking."""

    def __init__(self) -> None:
        super().__init__(metadata_path=__file__)
        self._slos: dict[str, SLODefinition] = {}
        self._measurements: dict[str, list[_Measurement]] = {}

    # -- BaseMembrane abstract methods --

    def initialize(self) -> None:
        self.status = "RUNNING"

    def shutdown(self) -> None:
        self._slos.clear()
        self._measurements.clear()
        self.status = "STOPPED"

    def validate_access(self, operation: str, context: dict[str, Any]) -> bool:
        return True

    def get_metadata(self) -> dict[str, Any]:
        return {"organ": "SLORegistry", "domain": "D-Monitoring"}

    def get_registry_info(self) -> dict[str, Any]:
        return {"name": "slo_registry", "version": "1.0.0"}

    # -- Public API --

    def register_slo(self, slo: SLODefinition) -> None:
        self._slos[slo.slo_id] = slo
        self._measurements.setdefault(slo.slo_id, [])

    def get_slo(self, slo_id: str) -> SLODefinition | None:
        return self._slos.get(slo_id)

    def list_slos(self, service: str | None = None) -> list[SLODefinition]:
        if service is None:
            return list(self._slos.values())
        return [s for s in self._slos.values() if s.service == service]

    def record_measurement(
        self, slo_id: str, value: float, timestamp: float | None = None
    ) -> None:
        if slo_id not in self._slos:
            raise KeyError(f"Unknown SLO: {slo_id}")
        ts = timestamp if timestamp is not None else time.time()
        self._measurements[slo_id].append(_Measurement(value=value, timestamp=ts))

    def _window_measurements(self, slo_id: str) -> list[_Measurement]:
        slo = self._slos[slo_id]
        cutoff = time.time() - slo.window_seconds
        return [m for m in self._measurements.get(slo_id, []) if m.timestamp >= cutoff]

    def get_error_budget(self, slo_id: str) -> ErrorBudget:
        slo = self._slos[slo_id]
        total_budget = 1.0 - slo.target  # e.g. 0.001 for 99.9%
        measurements = self._window_measurements(slo_id)
        if not measurements:
            return ErrorBudget(
                slo_id=slo_id,
                total_budget=total_budget,
                consumed=0.0,
                remaining=total_budget,
                burn_rate=0.0,
            )
        violations = sum(1 for m in measurements if m.value < slo.target)
        consumed = violations / len(measurements) if measurements else 0.0
        remaining = max(0.0, total_budget - consumed)
        burn_rate = self.get_burn_rate(slo_id)
        return ErrorBudget(
            slo_id=slo_id,
            total_budget=total_budget,
            consumed=consumed,
            remaining=remaining,
            burn_rate=burn_rate,
        )

    def get_burn_rate(self, slo_id: str) -> float:
        slo = self._slos[slo_id]
        total_budget = 1.0 - slo.target
        if total_budget == 0:
            return 0.0
        measurements = self._window_measurements(slo_id)
        if not measurements:
            return 0.0
        violations = sum(1 for m in measurements if m.value < slo.target)
        consumed = violations / len(measurements)
        return consumed / total_budget

    def get_breaching_slos(self) -> list[str]:
        result: list[str] = []
        for slo_id in self._slos:
            budget = self.get_error_budget(slo_id)
            if budget.total_budget > 0 and budget.remaining < budget.total_budget * 0.10:
                result.append(slo_id)
        return result

    def get_compliance_report(self) -> dict:
        report: dict[str, Any] = {"total_slos": len(self._slos), "slos": {}}
        breaching = set(self.get_breaching_slos())
        for slo_id, slo in self._slos.items():
            budget = self.get_error_budget(slo_id)
            report["slos"][slo_id] = {
                "service": slo.service,
                "target": slo.target,
                "budget_remaining": budget.remaining,
                "burn_rate": budget.burn_rate,
                "breaching": slo_id in breaching,
            }
        report["compliant"] = len(self._slos) - len(breaching)
        report["breaching"] = len(breaching)
        return report
