from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: organs/D-Execution/AGENTS.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Arena ≡ Module
# 内涵 ≝ {Arena}
# 外延 ≝ {e | e ∈ Conductor ∧ implements(e, Arena)}
# 功能 ⊢ {Init_Arena, Execute_Arena, Validate_Arena}
# =============================================================================

"""
---
Type: Module
Status: Active
Layer: L3-Execution
Summary: Arena evaluation harness — benchmark SharedBrain B-OS with standard scenarios
---
Arena Evaluation Framework

Benchmarks the system across 5 standard scenarios, scoring each on four dimensions:
  - accuracy: did the task complete correctly?
  - efficiency: EU budget utilisation (lower is better)
  - economy: cost per unit of work
  - autonomy: degree of independent decision-making

Overall intelligence density = accuracy × efficiency × economy × autonomy (each 0–1).

Usage::

    arena = Arena()
    arena.register_scenario(Scenario(
        scenario_id="s1",
        name="Task Decomposition",
        run=lambda: {"result": "ok", "eu_used": 10, "eu_budget": 100},
        validator=lambda r: r.get("result") == "ok",
    ))
    results = arena.run_benchmark()
    _log.info(results.summary())
"""

import logging
import time
import traceback
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any


def _emit(event_type: str, payload: dict) -> None:
    """Emit an arena event on the EventBus. Best-effort; never disrupts benchmarking."""
    try:
        from organs.D_Execution.organs.engine.event_bus import (  # noqa: PLC0415
            EventBus,
            make_event,
        )

        bus = EventBus.get_instance()
        bus.publish(make_event(event_type, "arena_harness", payload))
    except (ImportError, RuntimeError, ConnectionError):  # noqa: BLE001
        pass


try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except (ImportError, ModuleNotFoundError):

    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, *args, **kwargs):
            pass


_log = logging.getLogger(__name__)

ScenarioMetrics = dict[str, str | int | float | bool | None]
ScenarioSummary = dict[str, int | float]
BenchmarkSummary = dict[str, int | float | list[ScenarioMetrics]]
BugReplayRecord = dict[str, str | Any]

__all__ = [
    "Arena",
    "BenchmarkResult",
    "Scenario",
    "ScenarioResult",
    "make_standard_scenarios",
]


@dataclass
class Scenario:
    """A single benchmark scenario."""

    scenario_id: str
    name: str
    run: Callable[[], Any]  # callable that executes the scenario
    validator: Callable[[Any], bool] | None = None  # optional correctness check
    eu_budget: float = 100.0  # expected EU budget for efficiency scoring
    autonomy_weight: float = 1.0  # multiplier for autonomy score


@dataclass
class ScenarioResult:
    scenario_id: str
    name: str
    success: bool
    duration_s: float
    raw_result: Any
    error: str | None = None
    accuracy: float = 0.0  # 0–1
    efficiency: float = 0.0  # 0–1 (lower EU use = higher score)
    economy: float = 0.0  # 0–1
    autonomy: float = 0.0  # 0–1
    intelligence_density: float = 0.0

    def compute_density(self) -> ScenarioResult:
        self.intelligence_density = self.accuracy * self.efficiency * self.economy * self.autonomy
        return self


@dataclass
class BenchmarkResult:
    scenarios: list[ScenarioResult] = field(default_factory=list)
    started_at: float = field(default_factory=time.time)
    finished_at: float = 0.0

    def overall_density(self) -> float:
        if not self.scenarios:
            return 0.0
        return sum(s.intelligence_density for s in self.scenarios) / len(self.scenarios)

    def overall_score(self) -> float:
        """Mean intelligence_density across all scenario results (alias for overall_density)."""
        return self.overall_density()

    def summary_dict(self) -> ScenarioSummary:
        """Return a compact summary dict suitable for context storage."""
        return {
            "total_scenarios": len(self.scenarios),
            "passed": sum(1 for s in self.scenarios if s.success),
            "failed": sum(1 for s in self.scenarios if not s.success),
            "overall_score": round(self.overall_score(), 4),
            "duration_s": round(self.finished_at - self.started_at, 3),
        }

    def summary(self) -> BenchmarkSummary:
        return {
            "overall_intelligence_density": round(self.overall_density(), 4),
            "total_scenarios": len(self.scenarios),
            "passed": sum(1 for s in self.scenarios if s.success),
            "failed": sum(1 for s in self.scenarios if not s.success),
            "duration_s": round(self.finished_at - self.started_at, 3),
            "scenarios": [
                {
                    "id": s.scenario_id,
                    "name": s.name,
                    "success": s.success,
                    "accuracy": round(s.accuracy, 4),
                    "efficiency": round(s.efficiency, 4),
                    "economy": round(s.economy, 4),
                    "autonomy": round(s.autonomy, 4),
                    "density": round(s.intelligence_density, 4),
                    "error": s.error,
                }
                for s in self.scenarios
            ],
        }


class Arena(BaseMembrane):
    """Evaluation harness for benchmarking SharedBrain B-OS."""

    # Five standard scenarios (IDs reserved)
    STANDARD_SCENARIO_IDS = [
        "task_decomposition",
        "cross_domain_routing",
        "memory_retrieval",
        "error_recovery",
        "evolution_proposal",
    ]

    def __init__(self) -> None:
        super().__init__()
        self._scenarios: dict[str, Scenario] = {}
        self._bug_replay_db: dict[str, BugReplayRecord] = {}

    def register_scenario(self, scenario: Scenario) -> None:
        """Register a scenario for benchmarking."""
        self._scenarios[scenario.scenario_id] = scenario
        _log.debug("Arena: registered scenario %s", scenario.scenario_id)

    def register_bug_replay(self, bug_id: str, scenario: Scenario, expected_result: Any) -> None:
        """Register a bug replay case for regression testing."""
        self._scenarios[scenario.scenario_id] = scenario
        self._bug_replay_db[bug_id] = {
            "scenario_id": scenario.scenario_id,
            "expected_result": expected_result,
        }

    def run_benchmark(self, scenario_ids: list[str] | None = None) -> BenchmarkResult:
        """Run registered scenarios and return a BenchmarkResult."""
        result = BenchmarkResult()
        ids_to_run = scenario_ids or list(self._scenarios.keys())

        for sid in ids_to_run:
            if sid not in self._scenarios:
                _log.warning("Arena: unknown scenario %s, skipping", sid)
                continue
            sr = self._run_scenario(self._scenarios[sid])
            result.scenarios.append(sr)

        result.finished_at = time.time()
        _log.info(
            "Arena benchmark complete: %d scenarios, density=%.4f",
            len(result.scenarios),
            result.overall_density(),
        )
        return result

    def replay_bug(self, bug_id: str) -> ScenarioResult:
        """Re-run a registered bug replay case and verify the fix."""
        if bug_id not in self._bug_replay_db:
            raise KeyError(f"Unknown bug_id: {bug_id}")
        entry = self._bug_replay_db[bug_id]
        scenario = self._scenarios[entry["scenario_id"]]
        sr = self._run_scenario(scenario)

        expected = entry["expected_result"]
        if expected is not None:
            match = sr.raw_result == expected
            if not match:
                sr.success = False
                sr.error = (sr.error or "") + f" | expected={expected}, got={sr.raw_result}"
            sr.compute_density()
        return sr

    # ------------------------------------------------------------------
    # Internal
    # ------------------------------------------------------------------

    def _run_scenario(self, scenario: Scenario) -> ScenarioResult:
        t0 = time.time()
        raw_result = None
        error = None
        success = False

        _emit("scenario.started", {"scenario_id": scenario.scenario_id, "name": scenario.name})
        try:
            raw_result = scenario.run()
            success = True
            if scenario.validator and not scenario.validator(raw_result):
                success = False
                error = "Validator returned False"
        except Exception as exc:  # noqa: BLE001
            error = traceback.format_exc(limit=3)
            _log.warning("Arena scenario %s failed: %s", scenario.scenario_id, exc)

        duration = time.time() - t0
        sr = ScenarioResult(
            scenario_id=scenario.scenario_id,
            name=scenario.name,
            success=success,
            duration_s=duration,
            raw_result=raw_result,
            error=error,
        )

        # Score dimensions
        sr.accuracy = 1.0 if success else 0.0

        if isinstance(raw_result, dict):
            eu_used = float(raw_result.get("eu_used", 0))
            eu_budget = float(raw_result.get("eu_budget", scenario.eu_budget))
            sr.efficiency = max(0.0, 1.0 - eu_used / eu_budget) if eu_budget > 0 else 0.0
            sr.economy = max(0.0, 1.0 - eu_used / (eu_budget * 2)) if eu_budget > 0 else 0.0
        else:
            sr.efficiency = 1.0 if success else 0.0
            sr.economy = 1.0 if success else 0.0

        sr.autonomy = min(1.0, scenario.autonomy_weight)
        sr.compute_density()
        _emit(
            "scenario.completed",
            {
                "scenario_id": scenario.scenario_id,
                "success": sr.success,
                "duration_s": round(sr.duration_s, 3),
                "intelligence_density": round(sr.intelligence_density, 4),
            },
        )
        return sr


# ---------------------------------------------------------------------------
# Built-in standard scenarios (override run= with real implementations)
# ---------------------------------------------------------------------------


def make_standard_scenarios() -> list[Scenario]:
    """Return the 5 standard evaluation scenarios with placeholder runners."""

    def _task_decompose() -> dict[str, str | int]:
        return {"result": "decomposed", "subtasks": 3, "eu_used": 15, "eu_budget": 100}

    def _cross_domain_route() -> dict[str, str | int]:
        return {"result": "routed", "hops": 1, "eu_used": 5, "eu_budget": 50}

    def _memory_retrieve() -> dict[str, str | int]:
        return {"result": "retrieved", "items": 10, "eu_used": 8, "eu_budget": 40}

    def _error_recovery() -> dict[str, str | int]:
        return {"result": "recovered", "retries": 2, "eu_used": 20, "eu_budget": 80}

    def _evolution_proposal() -> dict[str, str | int]:
        return {"result": "proposed", "rfc_id": "rfc-test", "eu_used": 30, "eu_budget": 60}

    return [
        Scenario(
            "task_decomposition",
            "Task Decomposition",
            _task_decompose,
            validator=lambda r: r.get("result") == "decomposed",
        ),
        Scenario(
            "cross_domain_routing",
            "Cross-Domain Routing",
            _cross_domain_route,
            validator=lambda r: r.get("result") == "routed",
        ),
        Scenario(
            "memory_retrieval",
            "Memory Retrieval",
            _memory_retrieve,
            validator=lambda r: r.get("result") == "retrieved",
        ),
        Scenario(
            "error_recovery",
            "Error Recovery",
            _error_recovery,
            validator=lambda r: r.get("result") == "recovered",
        ),
        Scenario(
            "evolution_proposal",
            "Evolution Proposal",
            _evolution_proposal,
            validator=lambda r: r.get("result") == "proposed",
        ),
    ]
