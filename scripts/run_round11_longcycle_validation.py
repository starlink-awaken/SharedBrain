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
# Run Round11 Longcycle Validation ≡ Module
# 内涵 ≝ {Run, Round11, Longcycle, Validation}
# 外延 ≝ {e | e ∈ Scripts ∧ implements(e, RunRound11LongcycleValidation)}
# 功能 ⊢ {Run_Round11, Round11_Longcycle, Longcycle_Init}
# =============================================================================

# ---
# domain: scripts
# layer: tooling
# status: active
# ---

import argparse
import json
import subprocess
import sys
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path


@dataclass
class StepSpec:
    name: str
    category: str
    command: list[str]
    required_outputs: list[Path]
    timeout_s: int
    stdout_path: Path | None = None


@dataclass
class StepResult:
    name: str
    category: str
    command: str
    returncode: int
    success: bool
    started_at: str
    ended_at: str
    stdout_tail: str
    stderr_tail: str
    output_paths: list[str]


@dataclass
class CycleReport:
    cycle_id: str
    label: str
    decision: str
    core_failures: list[str]
    secondary_issues: list[str]
    release_plan_decision: str
    step_results: list[StepResult]


@dataclass
class LongCycleReport:
    timestamp: str
    scenario: str
    mode: str
    include_night_cycle: bool
    overall_decision: str
    cycles: list[CycleReport]
    summary: dict[str, int]
    timeline_path: str


def _repo_root() -> Path:
    return Path(__file__).resolve().parents[1]


def _tail(text: str, lines: int = 40) -> str:
    chunks = text.splitlines()
    return "\n".join(chunks[-lines:]) if chunks else ""


def _run_step(repo_root: Path, spec: StepSpec) -> StepResult:
    started = datetime.now(UTC).isoformat()
    completed = subprocess.run(
        spec.command,
        cwd=repo_root,
        check=False,
        capture_output=True,
        text=True,
        timeout=spec.timeout_s,
    )
    ended = datetime.now(UTC).isoformat()

    if spec.stdout_path is not None:
        spec.stdout_path.parent.mkdir(parents=True, exist_ok=True)
        spec.stdout_path.write_text(completed.stdout, encoding="utf-8")

    outputs_ok = all(path.exists() for path in spec.required_outputs)
    success = completed.returncode == 0 and outputs_ok
    return StepResult(
        name=spec.name,
        category=spec.category,
        command=" ".join(spec.command),
        returncode=completed.returncode,
        success=success,
        started_at=started,
        ended_at=ended,
        stdout_tail=_tail(completed.stdout),
        stderr_tail=_tail(completed.stderr),
        output_paths=[str(path) for path in spec.required_outputs],
    )


def _step_specs(
    *,
    python_exe: str,
    cycle_dir: Path,
    history_file: Path,
    audit_db: Path,
) -> list[StepSpec]:
    baseline_dir = cycle_dir / "baseline"
    compat_dir = cycle_dir / "compat"
    eval_dir = cycle_dir / "eval"
    release_dir = cycle_dir / "release"
    rollback_dir = cycle_dir / "rollback-baseline"
    fault_summary_path = cycle_dir / "fault-stress-summary.json"

    return [
        StepSpec(
            name="baseline",
            category="core",
            command=[
                python_exe,
                "scripts/generate_release_baseline.py",
                "--output-dir",
                str(baseline_dir),
            ],
            required_outputs=[
                baseline_dir / "release-baseline.json",
                baseline_dir / "release-baseline.md",
            ],
            timeout_s=120,
        ),
        StepSpec(
            name="protocol-compatibility",
            category="secondary",
            command=[
                python_exe,
                "scripts/generate_protocol_compatibility.py",
                "--output-dir",
                str(compat_dir),
            ],
            required_outputs=[
                compat_dir / "protocol-compatibility.json",
                compat_dir / "protocol-compatibility.md",
            ],
            timeout_s=180,
        ),
        StepSpec(
            name="fault-stress",
            category="secondary",
            command=[python_exe, "scripts/run_fault_stress_checks.py"],
            required_outputs=[fault_summary_path],
            timeout_s=300,
            stdout_path=fault_summary_path,
        ),
        StepSpec(
            name="evaluation-hub",
            category="core",
            command=[
                python_exe,
                "scripts/generate_evaluation_hub.py",
                "--release-baseline",
                str(baseline_dir / "release-baseline.json"),
                "--fault-stress",
                str(fault_summary_path),
                "--compatibility-matrix",
                str(compat_dir / "protocol-compatibility.json"),
                "--output-dir",
                str(eval_dir),
                "--history-file",
                str(history_file),
                "--audit-db",
                str(audit_db),
            ],
            required_outputs=[
                eval_dir / "evaluation-hub.json",
                eval_dir / "evaluation-hub.md",
            ],
            timeout_s=240,
        ),
        StepSpec(
            name="release-plan",
            category="core",
            command=[
                python_exe,
                "scripts/generate_phase6_release_plan.py",
                "--release-baseline",
                str(baseline_dir / "release-baseline.json"),
                "--fault-stress",
                str(fault_summary_path),
                "--evaluation-hub",
                str(eval_dir / "evaluation-hub.json"),
                "--protocol-compatibility",
                str(compat_dir / "protocol-compatibility.json"),
                "--output-dir",
                str(release_dir),
            ],
            required_outputs=[
                release_dir / "phase6-release-plan.json",
                release_dir / "phase6-release-plan.md",
            ],
            timeout_s=120,
        ),
        StepSpec(
            name="rollback-verification",
            category="secondary",
            command=[
                python_exe,
                "scripts/generate_release_baseline.py",
                "--output-dir",
                str(rollback_dir),
            ],
            required_outputs=[rollback_dir / "release-baseline.json"],
            timeout_s=120,
        ),
    ]


def _cycle_decision(results: list[StepResult], release_plan_path: Path, mode: str) -> tuple[str, list[str], list[str], str]:
    core_failures = [result.name for result in results if result.category == "core" and not result.success]
    secondary_issues = [result.name for result in results if result.category == "secondary" and not result.success]

    release_plan_decision = "unknown"
    if release_plan_path.exists():
        payload = json.loads(release_plan_path.read_text(encoding="utf-8"))
        release_plan_decision = str(payload.get("decision", "unknown")).lower()
        if release_plan_decision == "hold":
            core_failures.append("release-plan-hold")

    if core_failures:
        return "hold", core_failures, secondary_issues, release_plan_decision
    if secondary_issues and mode == "strict":
        return "hold", core_failures, secondary_issues, release_plan_decision
    if secondary_issues:
        return "go_with_actions", core_failures, secondary_issues, release_plan_decision
    return "go", core_failures, secondary_issues, release_plan_decision


def _write_timeline(timeline_path: Path, cycle_id: str, step_results: list[StepResult]) -> None:
    timeline_path.parent.mkdir(parents=True, exist_ok=True)
    with timeline_path.open("a", encoding="utf-8") as fh:
        for result in step_results:
            payload = {
                "cycle_id": cycle_id,
                "step": result.name,
                "category": result.category,
                "command": result.command,
                "returncode": result.returncode,
                "success": result.success,
                "started_at": result.started_at,
                "ended_at": result.ended_at,
                "output_paths": result.output_paths,
            }
            fh.write(json.dumps(payload, ensure_ascii=False) + "\n")


def _render_markdown(report: LongCycleReport) -> str:
    lines = [
        "# Round11 Long-Cycle Validation Report",
        "",
        f"- Timestamp: `{report.timestamp}`",
        f"- Scenario: `{report.scenario}`",
        f"- Mode: `{report.mode}`",
        f"- Include Night Cycle: `{report.include_night_cycle}`",
        f"- Overall Decision: `{report.overall_decision}`",
        "",
        "## Cycle Decisions",
        "",
        "| Cycle | Label | Decision | Core Failures | Secondary Issues | Release Plan |",
        "|---|---|---|---|---|---|",
    ]
    for cycle in report.cycles:
        lines.append(
            f"| {cycle.cycle_id} | {cycle.label} | {cycle.decision} | {', '.join(cycle.core_failures) or '-'} | "
            f"{', '.join(cycle.secondary_issues) or '-'} | {cycle.release_plan_decision} |"
        )
    lines.extend(
        [
            "",
            "## Summary",
            "",
            f"- Total Steps: `{report.summary['total_steps']}`",
            f"- Passed Steps: `{report.summary['passed_steps']}`",
            f"- Failed Steps: `{report.summary['failed_steps']}`",
            f"- Hold Cycles: `{report.summary['hold_cycles']}`",
            f"- Timeline: `{report.timeline_path}`",
        ]
    )
    return "\n".join(lines) + "\n"


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run Round11 long-cycle complex scenario validation.")
    parser.add_argument("--output-dir", default="analysis/analysis/artifacts/round11-longcycle", help="Output directory")
    parser.add_argument("--scenario", default="composite-longcycle-drill", help="Scenario identifier")
    parser.add_argument(
        "--go-hold-mode",
        choices=["strict", "graded"],
        default="graded",
        help="Decision mode: strict (any issue holds) or graded (only core issues hold)",
    )
    parser.add_argument("--cycles", type=int, default=2, help="Total validation cycles")
    parser.add_argument(
        "--include-night-cycle",
        action="store_true",
        help="Label cycle >=2 as night-cycle and keep multi-cycle continuity",
    )
    parser.add_argument("--fail-on-hold", action="store_true", help="Exit non-zero if overall decision is hold")
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    if args.cycles < 1:
        raise ValueError("--cycles must be >= 1")

    repo_root = _repo_root()
    output_dir = repo_root / args.output_dir
    output_dir.mkdir(parents=True, exist_ok=True)
    timeline_path = output_dir / "timeline" / "events.jsonl"
    if timeline_path.exists():
        timeline_path.unlink()

    python_exe = sys.executable
    history_file = output_dir / "evaluation-history.json"
    audit_db = repo_root / "data/db/organs/governance/audit.db"

    cycle_reports: list[CycleReport] = []
    for idx in range(1, args.cycles + 1):
        label = "night" if args.include_night_cycle and idx >= 2 else "day"
        cycle_id = f"cycle-{idx:02d}"
        cycle_dir = output_dir / f"{cycle_id}-{label}"
        cycle_dir.mkdir(parents=True, exist_ok=True)

        specs = _step_specs(
            python_exe=python_exe,
            cycle_dir=cycle_dir,
            history_file=history_file,
            audit_db=audit_db,
        )
        step_results = [_run_step(repo_root, spec) for spec in specs]
        _write_timeline(timeline_path, cycle_id, step_results)

        release_plan_path = cycle_dir / "release" / "phase6-release-plan.json"
        decision, core_failures, secondary_issues, release_plan_decision = _cycle_decision(
            step_results, release_plan_path, args.go_hold_mode
        )
        cycle_report = CycleReport(
            cycle_id=cycle_id,
            label=label,
            decision=decision,
            core_failures=core_failures,
            secondary_issues=secondary_issues,
            release_plan_decision=release_plan_decision,
            step_results=step_results,
        )
        cycle_reports.append(cycle_report)
        (cycle_dir / "cycle-report.json").write_text(
            json.dumps(asdict(cycle_report), indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

    decisions = [cycle.decision for cycle in cycle_reports]
    if "hold" in decisions:
        overall_decision = "hold"
    elif "go_with_actions" in decisions:
        overall_decision = "go_with_actions"
    else:
        overall_decision = "go"

    all_steps = [step for cycle in cycle_reports for step in cycle.step_results]
    report = LongCycleReport(
        timestamp=datetime.now(UTC).isoformat(),
        scenario=args.scenario,
        mode=args.go_hold_mode,
        include_night_cycle=bool(args.include_night_cycle),
        overall_decision=overall_decision,
        cycles=cycle_reports,
        summary={
            "total_steps": len(all_steps),
            "passed_steps": sum(1 for step in all_steps if step.success),
            "failed_steps": sum(1 for step in all_steps if not step.success),
            "hold_cycles": sum(1 for cycle in cycle_reports if cycle.decision == "hold"),
        },
        timeline_path=str(timeline_path),
    )

    json_path = output_dir / "round11-longcycle-report.json"
    md_path = output_dir / "round11-longcycle-report.md"
    json_path.write_text(json.dumps(asdict(report), indent=2, ensure_ascii=False), encoding="utf-8")
    md_path.write_text(_render_markdown(report), encoding="utf-8")

    print(f"Generated JSON: {json_path}")
    print(f"Generated Markdown: {md_path}")
    print(f"Overall decision: {report.overall_decision}")

    if args.fail_on_hold and report.overall_decision == "hold":
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
