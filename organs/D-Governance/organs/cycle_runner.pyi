import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from _typeshed import Incomplete

from .phase_manager import GateCriteria, PhasePlan, WorkstreamSpec

__all__ = ["GateReviewResult", "CycleRunner", "get_cycle_runner"]

@dataclass
class GateReviewResult:
    phase_number: int
    passed: bool
    tests_passed: int
    tests_failed: int
    ruff_errors: int
    test_delta: int
    details: list[str] = field(default_factory=list)
    timestamp: float = field(default_factory=time.time)
    def summary(self) -> str: ...

class CycleRunner:
    base_dir: Incomplete
    test_command: Incomplete
    ruff_command: Incomplete
    def __init__(
        self,
        base_dir: str | Path = ".",
        test_command: list[str] | None = None,
        ruff_command: list[str] | None = None,
        cognitive_loop: Any = None,
    ) -> None: ...
    def create_plan(
        self,
        phase: int,
        title: str,
        milestones: list[str],
        purpose: str = "",
        gate_criteria: GateCriteria | None = None,
    ) -> PhasePlan: ...
    def add_workstream(self, plan: PhasePlan, ws: WorkstreamSpec) -> PhasePlan: ...
    def mark_workstream_done(
        self, plan: PhasePlan, ws_id: str, commit_sha: str = "", test_count: int = 0
    ) -> None: ...
    def run_gate_review(self, plan: PhasePlan) -> GateReviewResult: ...
    def extract_principles(self, plan: PhasePlan, principles: list[str]) -> None: ...
    def write_retrospective(self, plan: PhasePlan, retro_text: str) -> None: ...
    def archive(self, plan: PhasePlan, gate_result: GateReviewResult) -> Path: ...
    def get_plan(self, phase: int) -> PhasePlan | None: ...

def get_cycle_runner(**kwargs: Any) -> CycleRunner: ...
