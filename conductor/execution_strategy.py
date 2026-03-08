"""Execution Strategies for B-OS orchestration.

Different scenarios call for different organizational forms:
- ParallelWorkstream: dispatch N agents simultaneously (our default)
- WaterfallPhase: sequential stages with hard gates
- AgileSprint: time-boxed with backlog + velocity
- SwarmExploration: unbounded parallel with coordinator synthesis
- DebateCouncil: multi-perspective deliberation before acting
- HarnessEvaluation: Arena-driven evaluation with scoring
"""
from __future__ import annotations

import time
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum


class StrategyMode(str, Enum):
    PARALLEL_WORKSTREAM = "parallel_workstream"  # N agents, each gets a WS spec
    WATERFALL = "waterfall"  # sequential phases with gates
    AGILE_SPRINT = "agile_sprint"  # 2-week sprint backlog+velocity
    SWARM = "swarm"  # unbounded parallel + synthesis
    DEBATE_COUNCIL = "debate_council"  # multi-perspective deliberation
    HARNESS_EVAL = "harness_eval"  # arena-based scoring


@dataclass
class StrategyContext:
    """Shared context passed into every strategy execution."""

    phase_number: int
    title: str
    workstreams: list[dict]  # list of workstream specs
    committee_roles: list[str]  # available role names
    baseline_tests: int = 0
    constraints: dict = field(default_factory=dict)  # e.g., {"max_agents": 4}
    metadata: dict = field(default_factory=dict)


@dataclass
class StrategyResult:
    mode: StrategyMode
    phase_number: int
    workstreams_dispatched: int
    workstreams_completed: int
    elapsed_s: float
    notes: list[str] = field(default_factory=list)
    artifacts: list[str] = field(default_factory=list)


class ExecutionStrategy(ABC):
    """Abstract base for all execution strategies."""

    mode: StrategyMode

    @abstractmethod
    def plan(self, ctx: StrategyContext) -> list[dict]:
        """Return ordered list of execution units (workstream dicts)."""

    @abstractmethod
    def describe(self) -> str:
        """Human-readable description of this strategy."""

    def recommend_for(self, ctx: StrategyContext) -> float:
        """Return 0-1 confidence this strategy fits the context."""
        return 0.5

    def execute_dry_run(self, ctx: StrategyContext) -> StrategyResult:
        """Simulate execution without side effects."""
        t0 = time.monotonic()
        units = self.plan(ctx)
        return StrategyResult(
            mode=self.mode,
            phase_number=ctx.phase_number,
            workstreams_dispatched=len(units),
            workstreams_completed=0,
            elapsed_s=time.monotonic() - t0,
            notes=[f"Dry-run: {len(units)} units planned"],
        )


class ParallelWorkstreamStrategy(ExecutionStrategy):
    """Dispatch all workstreams simultaneously — max parallelism.

    Best for: Independent workstreams with no ordering requirements.
    We used this for ALL 6 phases (WS-A/B/.../WS-X all fired at once).
    """

    mode = StrategyMode.PARALLEL_WORKSTREAM

    def __init__(self, max_parallel: int = 8) -> None:
        self.max_parallel = max_parallel

    def plan(self, ctx: StrategyContext) -> list[dict]:
        return [{"batch": i // self.max_parallel, **ws} for i, ws in enumerate(ctx.workstreams)]

    def recommend_for(self, ctx: StrategyContext) -> float:
        ws = ctx.workstreams
        deps = sum(len(w.get("depends_on", [])) for w in ws)
        return 0.9 if deps == 0 else max(0.3, 0.9 - deps * 0.1)

    def describe(self) -> str:
        return (
            "Parallel Workstream: all workstreams dispatched simultaneously. "
            f"Max {self.max_parallel} agents at once. "
            "Best for independent work with no sequential dependencies."
        )


class WaterfallStrategy(ExecutionStrategy):
    """Sequential phases with hard gate between each stage.

    Best for: Work with strict ordering requirements (phase A must finish before B).
    """

    mode = StrategyMode.WATERFALL

    def plan(self, ctx: StrategyContext) -> list[dict]:
        # Group by depends_on depth
        stages: list[list[dict]] = []
        remaining = list(ctx.workstreams)
        done_ids: set[str] = set()

        while remaining:
            batch = [
                ws for ws in remaining if all(d in done_ids for d in ws.get("depends_on", []))
            ]
            if not batch:
                batch = remaining[:1]  # avoid infinite loop
            stages.append(batch)
            done_ids.update(ws.get("id", "") for ws in batch)
            remaining = [ws for ws in remaining if ws not in batch]

        result = []
        for i, stage in enumerate(stages):
            for ws in stage:
                result.append({"stage": i, "gate_before_next": True, **ws})
        return result

    def recommend_for(self, ctx: StrategyContext) -> float:
        ws = ctx.workstreams
        deps = sum(len(w.get("depends_on", [])) for w in ws)
        return min(0.9, 0.3 + deps * 0.15)

    def describe(self) -> str:
        return (
            "Waterfall: sequential stages with hard gate review between each. "
            "Stage N+1 only starts after Stage N passes gate. "
            "Best for work with strict ordering or compliance requirements."
        )


class AgileSprintStrategy(ExecutionStrategy):
    """Time-boxed sprint with backlog prioritization and velocity tracking.

    Best for: Ongoing delivery with changing priorities.
    """

    mode = StrategyMode.AGILE_SPRINT

    def __init__(self, sprint_capacity: int = 3) -> None:
        self.sprint_capacity = sprint_capacity

    def plan(self, ctx: StrategyContext) -> list[dict]:
        backlog = sorted(ctx.workstreams, key=lambda w: w.get("priority", 5))
        sprints = []
        for i in range(0, len(backlog), self.sprint_capacity):
            sprint_items = backlog[i : i + self.sprint_capacity]
            sprints.extend({"sprint": i // self.sprint_capacity + 1, **ws} for ws in sprint_items)
        return sprints

    def recommend_for(self, ctx: StrategyContext) -> float:
        return 0.7 if len(ctx.workstreams) > 6 else 0.4

    def describe(self) -> str:
        return (
            f"Agile Sprint: {self.sprint_capacity} workstreams per sprint. "
            "Backlog prioritized by priority field. "
            "Sprint retrospective between each. Best for large backlogs."
        )


class SwarmStrategy(ExecutionStrategy):
    """Unbounded parallel exploration — all agents fire, coordinator synthesizes.

    Best for: Open-ended exploration, brainstorming, research phases.
    """

    mode = StrategyMode.SWARM

    def plan(self, ctx: StrategyContext) -> list[dict]:
        return [
            {"swarm_index": i, "coordinator": i == 0, **ws}
            for i, ws in enumerate(ctx.workstreams)
        ]

    def recommend_for(self, ctx: StrategyContext) -> float:
        return 0.8 if ctx.constraints.get("exploratory", False) else 0.2

    def describe(self) -> str:
        return (
            "Swarm: all agents dispatched simultaneously with no capacity limit. "
            "First agent becomes coordinator and synthesizes results. "
            "Best for exploration, research, open-ended design phases."
        )


class DebateCouncilStrategy(ExecutionStrategy):
    """Multi-perspective deliberation round before any implementation.

    Best for: High-stakes decisions requiring adversarial review.
    Round 1: Each role advocates their position.
    Round 2: Cross-examination and challenges.
    Round 3: Synthesis and decision.
    """

    mode = StrategyMode.DEBATE_COUNCIL

    def __init__(self, rounds: int = 3) -> None:
        self.rounds = rounds

    def plan(self, ctx: StrategyContext) -> list[dict]:
        result = []
        for round_n in range(1, self.rounds + 1):
            for i, role in enumerate(ctx.committee_roles):
                result.append(
                    {
                        "type": "debate",
                        "round": round_n,
                        "role": role,
                        "ws_index": i,
                    }
                )
        return result

    def recommend_for(self, ctx: StrategyContext) -> float:
        return 0.85 if ctx.constraints.get("high_stakes", False) else 0.15

    def describe(self) -> str:
        return (
            f"Debate Council: {self.rounds} rounds of multi-perspective deliberation. "
            "Each role advocates, challenges, then synthesizes. "
            "Best for high-stakes architecture decisions."
        )


class HarnessEvaluationStrategy(ExecutionStrategy):
    """Arena-based strategy — evaluate multiple candidate implementations.

    Best for: Choosing between competing approaches (A/B execution).
    """

    mode = StrategyMode.HARNESS_EVAL

    def plan(self, ctx: StrategyContext) -> list[dict]:
        return [{"harness": True, "eval_index": i, **ws} for i, ws in enumerate(ctx.workstreams)]

    def recommend_for(self, ctx: StrategyContext) -> float:
        return 0.75 if ctx.constraints.get("eval_mode", False) else 0.1

    def describe(self) -> str:
        return (
            "Harness Evaluation: each workstream treated as a candidate. "
            "Results scored by Arena before selection. "
            "Best for choosing between competing implementations."
        )


class StrategySelector:
    """Recommends the best strategy for a given context."""

    ALL_STRATEGIES: list[ExecutionStrategy] = [
        ParallelWorkstreamStrategy(),
        WaterfallStrategy(),
        AgileSprintStrategy(),
        SwarmStrategy(),
        DebateCouncilStrategy(),
        HarnessEvaluationStrategy(),
    ]

    @classmethod
    def recommend(cls, ctx: StrategyContext) -> ExecutionStrategy:
        scored = [(s.recommend_for(ctx), s) for s in cls.ALL_STRATEGIES]
        return max(scored, key=lambda x: x[0])[1]

    @classmethod
    def get(cls, mode: StrategyMode) -> ExecutionStrategy:
        for s in cls.ALL_STRATEGIES:
            if s.mode == mode:
                return s
        raise ValueError(f"Strategy {mode!r} not found")

    @classmethod
    def all_modes(cls) -> list[StrategyMode]:
        return [s.mode for s in cls.ALL_STRATEGIES]


# Convenience re-export for type annotations
__all__ = [
    "AgileSprintStrategy",
    "DebateCouncilStrategy",
    "ExecutionStrategy",
    "HarnessEvaluationStrategy",
    "ParallelWorkstreamStrategy",
    "StrategyContext",
    "StrategyMode",
    "StrategyResult",
    "StrategySelector",
    "SwarmStrategy",
    "WaterfallStrategy",
]
