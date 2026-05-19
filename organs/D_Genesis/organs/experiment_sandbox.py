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
# Experiment Sandbox ≡ Module
# 内涵 ≝ {Experiment, Sandbox}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, ExperimentSandbox)}
# 功能 ⊢ {Experiment_Sandbox, Init_Experiment, Validate_Sandbox}
# =============================================================================

# ---
# domain: D-Genesis
# layer: organ
# status: active
# ---

import logging
import time
import uuid
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except ImportError:
    class BaseMembrane:
        metadata_path = ""
        def __init__(self) -> None: pass
        def get_status(self) -> dict[str, str]: return {"status": "active"}
        def health_check(self) -> bool: return True


@dataclass
class Experiment:
    exp_id: str
    name: str
    hypothesis: str
    config: dict = field(default_factory=dict)
    status: str = "created"
    results: dict | None = None
    created_at: float = 0.0


class ExperimentSandbox(BaseMembrane):
    """Isolated sandbox for running and comparing experiments."""

    def __init__(self) -> None:
        super().__init__()
        self._experiments: dict[str, Experiment] = {}

    def create_experiment(
        self, name: str, hypothesis: str, config: dict | None = None
    ) -> Experiment:
        exp_id = uuid.uuid4().hex[:12]
        exp = Experiment(
            exp_id=exp_id,
            name=name,
            hypothesis=hypothesis,
            config=config or {},
            created_at=time.time(),
        )
        self._experiments[exp_id] = exp
        logger.info("Created experiment %s: %s", exp_id, name)
        return exp

    def start(self, exp_id: str) -> Experiment:
        exp = self._experiments.get(exp_id)
        if exp is None:
            raise KeyError(f"Experiment {exp_id} not found")
        if exp.status != "created":
            raise ValueError(f"Cannot start experiment in status '{exp.status}'")
        exp.status = "running"
        logger.info("Started experiment %s", exp_id)
        return exp

    def record_result(self, exp_id: str, results: dict) -> None:
        exp = self._experiments.get(exp_id)
        if exp is None:
            raise KeyError(f"Experiment {exp_id} not found")
        if exp.status != "running":
            raise ValueError(f"Cannot record results for experiment in status '{exp.status}'")
        exp.results = results
        logger.info("Recorded results for experiment %s", exp_id)

    def complete(self, exp_id: str) -> Experiment:
        exp = self._experiments.get(exp_id)
        if exp is None:
            raise KeyError(f"Experiment {exp_id} not found")
        if exp.status != "running":
            raise ValueError(f"Cannot complete experiment in status '{exp.status}'")
        exp.status = "completed"
        logger.info("Completed experiment %s", exp_id)
        return exp

    def fail(self, exp_id: str, reason: str) -> Experiment:
        exp = self._experiments.get(exp_id)
        if exp is None:
            raise KeyError(f"Experiment {exp_id} not found")
        if exp.status != "running":
            raise ValueError(f"Cannot fail experiment in status '{exp.status}'")
        exp.status = "failed"
        if exp.results is None:
            exp.results = {}
        exp.results["failure_reason"] = reason
        logger.info("Failed experiment %s: %s", exp_id, reason)
        return exp

    def get_experiment(self, exp_id: str) -> Experiment | None:
        return self._experiments.get(exp_id)

    def list_experiments(self, status: str | None = None) -> list[Experiment]:
        experiments = list(self._experiments.values())
        if status is not None:
            experiments = [e for e in experiments if e.status == status]
        return experiments

    def compare(self, exp_ids: list[str]) -> dict:
        results: dict[str, dict | None] = {}
        for eid in exp_ids:
            exp = self._experiments.get(eid)
            if exp is None:
                raise KeyError(f"Experiment {eid} not found")
            results[eid] = exp.results
        return {"experiments": len(exp_ids), "results": results}

    def get_best_experiment(self, metric: str) -> Experiment | None:
        best: Experiment | None = None
        best_value: float = float("-inf")
        for exp in self._experiments.values():
            if exp.results and metric in exp.results:
                val = exp.results[metric]
                if isinstance(val, (int, float)) and val > best_value:
                    best_value = val
                    best = exp
        return best
