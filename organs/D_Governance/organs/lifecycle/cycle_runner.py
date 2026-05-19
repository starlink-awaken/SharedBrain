from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Layer: L3
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Cycle Runner ≡ Module
# 内涵 ≝ {Cycle, Runner}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, CycleRunner)}
# 功能 ⊢ {Cycle_Runner, Init_Cycle, Validate_Runner}
# =============================================================================


"""CycleRunner — orchestrates a full B-OS execution cycle.

Canonical source (moved from conductor/cycle_runner.py).
conductor/cycle_runner.py is a thin re-export facade.

Composes Committee + ExecutionStrategy + GateReview into one coherent pipeline:
  plan() → dispatch() → gate_review() → retrospective() → archive()
"""

import logging
import re
import subprocess
import time
from dataclasses import dataclass, field
from pathlib import Path

from .phase_manager import (
    GateCriteria,
    PhasePlan,
    PhaseStatus,
    WorkstreamSpec,
    WorkstreamStatus,
)

_log = logging.getLogger(__name__)

__all__ = [
    "GateReviewResult",
    "CycleRunner",
    "get_cycle_runner",
]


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

    def summary(self) -> str:
        status = "✅ PASSED" if self.passed else "❌ FAILED"
        return (
            f"Gate Review Phase {self.phase_number}: {status}\n"
            f"  Tests: {self.tests_passed} passed, {self.tests_failed} failed\n"
            f"  Delta: +{self.test_delta} new tests\n"
            f"  Ruff: {self.ruff_errors} errors\n"
        )


class CycleRunner:
    """Orchestrates one or more B-OS execution cycles.

    Usage::

        runner = CycleRunner(base_dir=".")
        plan = runner.create_plan(phase=7, title="...", milestones=["M14"])
        plan = runner.add_workstream(plan, WorkstreamSpec(...))
        result = runner.run_gate_review(plan)
        runner.archive(plan, result)
    """

    def __init__(
        self,
        base_dir: str | Path = ".",
        test_command: list[str] | None = None,
        ruff_command: list[str] | None = None,
        cognitive_loop: object = None,
    ) -> None:
        self.base_dir = Path(base_dir)
        # Optional CognitiveLoop integration (AOP hook — never breaks if absent)
        if cognitive_loop is not None:
            self._cognitive_loop = cognitive_loop
        else:
            try:
                from organs.D_Governance.organs.cognitive.cognitive_loop import CognitiveLoop as _CL

                self._cognitive_loop = _CL()
            except (ImportError, OSError, ValueError):
                self._cognitive_loop = None
        self.test_command = test_command or [
            "python3",
            "-m",
            "pytest",
            "tests/unit/",
            "--continue-on-collection-errors",
            "--override-ini=addopts=",
            "-q",
            "--tb=no",
        ]
        self.ruff_command = ruff_command or ["python3", "-m", "ruff", "check", "."]
        self._phases: dict[int, PhasePlan] = {}
        # Gate enforcement callbacks: called with (plan, gate_result) after gate review
        self._gate_callbacks: list[callable] = []
        self._dry_run = False

    def register_gate_callback(self, callback: callable) -> None:
        """Register a callback to be invoked after gate review completes.

        The callback receives (plan: PhasePlan, gate_result: GateReviewResult) and
        is called regardless of pass/fail. Use for enforcement actions.
        """
        self._gate_callbacks.append(callback)

    def set_dry_run(self, dry_run: bool) -> None:
        """Set dry-run mode. In dry-run, callbacks are logged but not executed."""
        self._dry_run = dry_run

    def create_plan(
        self,
        phase: int,
        title: str,
        milestones: list[str],
        purpose: str = "",
        gate_criteria: GateCriteria | None = None,
    ) -> PhasePlan:
        plan = PhasePlan(
            phase_number=phase,
            title=title,
            milestones=milestones,
            purpose=purpose,
            gate_criteria=gate_criteria or GateCriteria(),
        )
        self._phases[phase] = plan
        return plan

    def add_workstream(self, plan: PhasePlan, ws: WorkstreamSpec) -> PhasePlan:
        plan.workstreams.append(ws)
        return plan

    def mark_workstream_done(
        self,
        plan: PhasePlan,
        ws_id: str,
        commit_sha: str = "",
        test_count: int = 0,
    ) -> None:
        for ws in plan.workstreams:
            if ws.id == ws_id:
                ws.status = WorkstreamStatus.DONE
                ws.commit_sha = commit_sha
                ws.test_count = test_count
                return
        raise KeyError(f"Workstream {ws_id!r} not found in phase {plan.phase_number}")

    def run_gate_review(self, plan: PhasePlan) -> GateReviewResult:
        """Run automated gate review: tests + ruff."""
        plan.status = PhaseStatus.GATE_REVIEW

        tests_passed = tests_failed = ruff_errors = 0
        details: list[str] = []

        try:
            result = subprocess.run(
                self.test_command,
                capture_output=True,
                text=True,
                timeout=300,
                cwd=self.base_dir,
            )
            output = result.stdout + result.stderr
            # Parse pytest summary line
            for line in output.splitlines():
                if "passed" in line and (
                    "failed" in line or "error" in line or line.strip().endswith("passed")
                ):
                    m = re.search(r"(\d+) passed", line)
                    if m:
                        tests_passed = int(m.group(1))
                    m = re.search(r"(\d+) failed", line)
                    if m:
                        tests_failed = int(m.group(1))
                    break
            if tests_passed == 0 and tests_failed == 0:
                for line in output.splitlines():
                    if " passed" in line:
                        m = re.search(r"(\d+) passed", line)
                        if m:
                            tests_passed = int(m.group(1))
                        break
        except (subprocess.SubprocessError, OSError) as exc:
            details.append(f"Test run failed: {exc}")

        # Run ruff
        try:
            ruff_result = subprocess.run(
                self.ruff_command,
                capture_output=True,
                text=True,
                timeout=60,
                cwd=self.base_dir,
            )
            if ruff_result.returncode != 0:
                ruff_errors = ruff_result.stdout.count("\n")
            details.append(f"Ruff: {ruff_errors} errors")
        except (subprocess.SubprocessError, OSError) as exc:
            details.append(f"Ruff check failed: {exc}")

        plan.final_tests = tests_passed

        criteria = plan.gate_criteria
        passed = (
            tests_passed >= criteria.min_tests_passed
            and tests_failed <= criteria.max_tests_failed
            and ruff_errors <= criteria.ruff_errors
            and (tests_passed - plan.baseline_tests) >= criteria.min_test_delta
        )

        if passed:
            plan.status = PhaseStatus.DONE
            plan.completed_at = time.time()

        result = GateReviewResult(
            phase_number=plan.phase_number,
            passed=passed,
            tests_passed=tests_passed,
            tests_failed=tests_failed,
            ruff_errors=ruff_errors,
            test_delta=tests_passed - plan.baseline_tests,
            details=details,
        )

        # AOP hook: record iteration in CognitiveLoop if available
        try:
            if self._cognitive_loop is not None:
                self._cognitive_loop.run_iteration(
                    {
                        "problem_type": "architecture",
                        "phase": plan.phase_number,
                        "gate_passed": passed,
                        "tests_passed": tests_passed,
                        "tests_failed": tests_failed,
                    }
                )
        except (OSError, ValueError, AttributeError, RuntimeError) as e:
            _log.warning(
                "gate review cognitive loop failed: %s", e
            )  # Never break gate review due to cognitive loop errors

        # ENFORCEMENT CALLBACK: invoke registered callbacks after gate review
        if self._gate_callbacks:
            for callback in self._gate_callbacks:
                try:
                    if self._dry_run:
                        _log.info("[CycleRunner] DRY-RUN: would invoke gate callback for phase %d (passed=%s)", plan.phase_number, passed)
                    else:
                        callback(plan, result)
                        _log.info("[CycleRunner] Gate callback invoked for phase %d (passed=%s)", plan.phase_number, passed)
                except (ValueError, TypeError, RuntimeError) as e:
                    _log.warning("[CycleRunner] Gate callback failed: %s", e)

        return result

    def extract_principles(self, plan: PhasePlan, principles: list[str]) -> None:
        plan.principles_extracted = principles

    def write_retrospective(self, plan: PhasePlan, retro_text: str) -> None:
        plan.retrospective = retro_text

    def archive(self, plan: PhasePlan, gate_result: GateReviewResult) -> Path:
        """Write final retrospective to completed/ and return path."""
        completed_dir = self.base_dir / "docs" / "exec-plans" / "completed"
        completed_dir.mkdir(parents=True, exist_ok=True)

        filename = f"Phase-{plan.phase_number}-{plan.title.replace(' ', '-')}.md"
        path = completed_dir / filename

        content = plan.to_markdown()
        content += f"\n\n## Gate Review Result\n\n{gate_result.summary()}"
        path.write_text(content, encoding="utf-8")

        plan.status = PhaseStatus.ARCHIVED
        return path

    def get_plan(self, phase: int) -> PhasePlan | None:
        return self._phases.get(phase)


# Module-level singleton
_runner: CycleRunner | None = None


def get_cycle_runner(**kwargs: object) -> CycleRunner:
    global _runner  # noqa: PLW0603
    if _runner is None:
        _runner = CycleRunner(**kwargs)
    return _runner
