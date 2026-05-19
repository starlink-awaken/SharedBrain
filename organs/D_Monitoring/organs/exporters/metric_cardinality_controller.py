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
# Metric Cardinality Controller ≡ Module
# 内涵 ≝ {Metric, Cardinality, Controller}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, MetricCardinalityController)}
# 功能 ⊢ {Metric_Cardinality, Cardinality_Controller, Controller_Init}
# =============================================================================

# ---
# domain: D-Monitoring
# layer: organ
# status: active
# ---

import fnmatch
from dataclasses import dataclass
from typing import Any

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane


@dataclass
class MetricDescriptor:
    name: str
    labels: list[str]
    cardinality: int
    max_cardinality: int = 1000


@dataclass
class CardinalityPolicy:
    metric_pattern: str
    max_labels: int
    max_unique_values: int
    aggregation: str = "drop"


class MetricCardinalityController(BaseMembrane):
    """Controls metric label cardinality to prevent TSDB explosion."""

    def __init__(self) -> None:
        super().__init__(metadata_path=__file__)
        self._metrics: dict[str, MetricDescriptor] = {}
        self._policies: list[CardinalityPolicy] = []

    # -- BaseMembrane abstract methods --

    def initialize(self) -> None:
        self.status = "RUNNING"

    def shutdown(self) -> None:
        self._metrics.clear()
        self._policies.clear()
        self.status = "STOPPED"

    def validate_access(self, operation: str, context: dict[str, Any]) -> bool:
        return True

    def get_metadata(self) -> dict[str, Any]:
        return {"organ": "MetricCardinalityController", "domain": "D-Monitoring"}

    def get_registry_info(self) -> dict[str, Any]:
        return {"name": "metric_cardinality_controller", "version": "1.0.0"}

    # -- Public API --

    def register_metric(self, desc: MetricDescriptor) -> None:
        self._metrics[desc.name] = desc

    def register_policy(self, policy: CardinalityPolicy) -> None:
        self._policies.append(policy)

    def _matching_policies(self, metric_name: str) -> list[CardinalityPolicy]:
        return [p for p in self._policies if fnmatch.fnmatch(metric_name, p.metric_pattern)]

    def check_cardinality(self, metric_name: str) -> dict:
        desc = self._metrics.get(metric_name)
        if desc is None:
            return {"error": f"Unknown metric: {metric_name}"}
        policies = self._matching_policies(metric_name)
        effective_max = desc.max_cardinality
        for p in policies:
            effective_max = min(effective_max, p.max_unique_values)
        return {
            "metric": metric_name,
            "current_cardinality": desc.cardinality,
            "max_cardinality": effective_max,
            "labels": desc.labels,
            "within_limit": desc.cardinality <= effective_max,
        }

    def get_violations(self) -> list[str]:
        violations: list[str] = []
        for name in self._metrics:
            status = self.check_cardinality(name)
            if not status.get("within_limit", True):
                violations.append(name)
        return violations

    def suggest_aggregation(self, metric_name: str) -> str:
        desc = self._metrics.get(metric_name)
        if desc is None:
            return "unknown_metric"
        if desc.cardinality <= desc.max_cardinality:
            return "no_action_needed"
        if len(desc.labels) > 3:
            return "reduce_labels"
        if desc.cardinality > desc.max_cardinality * 5:
            return "drop_metric"
        return "aggregate_labels"

    def estimate_cost(self, metric_name: str) -> dict:
        desc = self._metrics.get(metric_name)
        if desc is None:
            return {"error": f"Unknown metric: {metric_name}"}
        bytes_per_series = 200
        scrape_interval = 15  # seconds
        samples_per_day = 86400 / scrape_interval
        storage_bytes = desc.cardinality * bytes_per_series * samples_per_day
        return {
            "metric": metric_name,
            "active_series": desc.cardinality,
            "estimated_daily_storage_mb": round(storage_bytes / (1024 * 1024), 2),
            "label_count": len(desc.labels),
            "query_complexity": "high" if desc.cardinality > 10000 else "medium" if desc.cardinality > 1000 else "low",
        }

    def enforce_limits(self) -> list[str]:
        enforced: list[str] = []
        for name, desc in self._metrics.items():
            policies = self._matching_policies(name)
            for policy in policies:
                if desc.cardinality > policy.max_unique_values:
                    enforced.append(name)
                    break
                if len(desc.labels) > policy.max_labels:
                    enforced.append(name)
                    break
            else:
                if desc.cardinality > desc.max_cardinality:
                    enforced.append(name)
        return enforced
