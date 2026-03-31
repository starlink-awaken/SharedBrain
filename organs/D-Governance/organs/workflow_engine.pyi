import time
from collections.abc import Generator
from contextlib import contextmanager
from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any

from _typeshed import Incomplete

from nucleus.Z_Spore.interfaces.trace_context import TraceContext
from nucleus.Z_Spore.interfaces.trace_context import start_trace as start_trace
from nucleus.Z_Microkernel.organs.traced_decorator import traced as traced

class WorkflowPhase(StrEnum):
    OBSERVE = "observe"
    THINK = "think"
    PLAN = "plan"
    EXECUTE = "execute"
    VERIFY = "verify"
    LEARN = "learn"

class WorkflowStatus(StrEnum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    DONE = "done"
    BLOCKED = "blocked"
    FAILED = "failed"

@dataclass
class WorkstreamSpec:
    ws_id: str
    title: str
    owner: str = ...
    description: str = ...
    tasks: list[str] = field(default_factory=list)
    status: WorkflowStatus = ...
    result: dict[str, Any] = field(default_factory=dict)
    started_at: float | None = ...
    completed_at: float | None = ...
    tests_added: int = ...
    commit: str = ...
    def start(self) -> None: ...
    def complete(self, commit: str = "", tests_added: int = 0) -> None: ...
    @property
    def duration_s(self) -> float | None: ...

@dataclass
class GateReview:
    phase_name: str
    test_count: int = ...
    test_baseline: int = ...
    ruff_errors: int = ...
    passed: bool = ...
    notes: list[str] = field(default_factory=list)
    reviewed_at: float = field(default_factory=time.time)
    @property
    def tests_added(self) -> int: ...
    def check_gate(self, min_tests_added: int = 0, max_ruff_errors: int = 0) -> bool: ...

@dataclass
class Retrospective:
    phase_name: str
    what_went_well: list[str] = field(default_factory=list)
    what_to_improve: list[str] = field(default_factory=list)
    principles_extracted: list[str] = field(default_factory=list)
    tech_debt_opened: list[str] = field(default_factory=list)
    tech_debt_closed: list[str] = field(default_factory=list)
    archived_at: float = field(default_factory=time.time)

@dataclass
class PhaseContext:
    phase: WorkflowPhase
    data: dict[str, Any] = field(default_factory=dict)
    workstreams: list[WorkstreamSpec] = field(default_factory=list)
    started_at: float = field(default_factory=time.time)
    def record(self, key: str, value: Any) -> None: ...
    def add_workstream(
        self,
        ws_id: str,
        title: str,
        owner: str = "",
        description: str = "",
        tasks: list[str] | None = None,
    ) -> WorkstreamSpec: ...

class WorkflowEngine:
    PHASE_ORDER: Incomplete
    name: Incomplete
    description: Incomplete
    workflow_id: Incomplete
    trace_ctx: TraceContext | None
    def __init__(
        self, name: str, description: str = "", trace_ctx: TraceContext | None = None
    ) -> None: ...
    @contextmanager
    def phase(
        self, phase: WorkflowPhase, trace_ctx: TraceContext | None = None
    ) -> Generator[PhaseContext]: ...
    def get_phase(self, phase: WorkflowPhase) -> PhaseContext | None: ...
    def add_gate_review(self, gate: GateReview) -> None: ...
    def add_retrospective(self, retro: Retrospective) -> None: ...
    def get_all_workstreams(self) -> list[WorkstreamSpec]: ...
    def get_workstream(self, ws_id: str) -> WorkstreamSpec | None: ...
    @property
    def completed_phases(self) -> list[WorkflowPhase]: ...
    @property
    def total_tests_added(self) -> int: ...
    def get_summary(self) -> dict[str, Any]: ...
    def format_report(self) -> str: ...
