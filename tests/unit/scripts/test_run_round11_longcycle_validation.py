# ---
# domain: tests
# layer: unit
# status: active
# ---
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]
MODULE_PATH = PROJECT_ROOT / "scripts/run_round11_longcycle_validation.py"


def _load_module():
    module_name = "run_round11_longcycle_validation_under_test"
    spec = importlib.util.spec_from_file_location(module_name, MODULE_PATH)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module


def test_cycle_decision_returns_go_with_actions_for_secondary_issues() -> None:
    module = _load_module()
    results = [
        module.StepResult(
            name="baseline",
            category="core",
            command="baseline",
            returncode=0,
            success=True,
            started_at="t1",
            ended_at="t2",
            stdout_tail="",
            stderr_tail="",
            output_paths=[],
        ),
        module.StepResult(
            name="fault-stress",
            category="secondary",
            command="fault",
            returncode=1,
            success=False,
            started_at="t1",
            ended_at="t2",
            stdout_tail="",
            stderr_tail="",
            output_paths=[],
        ),
    ]
    decision, core_failures, secondary, plan_decision = module._cycle_decision(
        results,
        Path("/tmp/not-exist.json"),
        "graded",
    )
    assert decision == "go_with_actions"
    assert core_failures == []
    assert secondary == ["fault-stress"]
    assert plan_decision == "unknown"


def test_main_writes_report_with_mocked_steps(tmp_path, monkeypatch) -> None:
    module = _load_module()
    output_dir = tmp_path / "out"

    def fake_specs(*, python_exe: str, cycle_dir: Path, history_file: Path, audit_db: Path):  # noqa: ARG001
        return [
            module.StepSpec(
                name="baseline",
                category="core",
                command=["echo", "baseline"],
                required_outputs=[cycle_dir / "baseline" / "release-baseline.json"],
                timeout_s=1,
            ),
            module.StepSpec(
                name="release-plan",
                category="core",
                command=["echo", "release"],
                required_outputs=[cycle_dir / "release" / "phase6-release-plan.json"],
                timeout_s=1,
            ),
        ]

    def fake_run_step(repo_root: Path, spec):  # noqa: ANN001, ARG001
        for output in spec.required_outputs:
            output.parent.mkdir(parents=True, exist_ok=True)
            if output.name == "phase6-release-plan.json":
                output.write_text(json.dumps({"decision": "go"}), encoding="utf-8")
            else:
                output.write_text("{}", encoding="utf-8")
        return module.StepResult(
            name=spec.name,
            category=spec.category,
            command=" ".join(spec.command),
            returncode=0,
            success=True,
            started_at="t1",
            ended_at="t2",
            stdout_tail="ok",
            stderr_tail="",
            output_paths=[str(path) for path in spec.required_outputs],
        )

    monkeypatch.setattr(module, "_step_specs", fake_specs)
    monkeypatch.setattr(module, "_run_step", fake_run_step)
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "run_round11_longcycle_validation.py",
            "--output-dir",
            str(output_dir),
            "--cycles",
            "1",
            "--go-hold-mode",
            "graded",
        ],
    )

    rc = module.main()
    assert rc == 0
    report_path = output_dir / "round11-longcycle-report.json"
    assert report_path.exists()
    payload = json.loads(report_path.read_text(encoding="utf-8"))
    assert payload["overall_decision"] == "go"
    assert payload["summary"]["total_steps"] == 2
