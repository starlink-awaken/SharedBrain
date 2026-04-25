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
MODULE_PATH = PROJECT_ROOT / "scripts/generate_phase6_release_plan.py"


def _load_module():
    module_name = "generate_phase6_release_plan_under_test"
    spec = importlib.util.spec_from_file_location(module_name, MODULE_PATH)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module


def _write_json(path: Path, payload: dict) -> None:
    path.write_text(json.dumps(payload), encoding="utf-8")


def test_main_generates_go_decision_when_gate_passes(tmp_path, monkeypatch) -> None:
    module = _load_module()
    baseline_path = tmp_path / "release-baseline.json"
    hub_path = tmp_path / "evaluation-hub.json"
    fault_path = tmp_path / "fault-stress-summary.json"
    compatibility_path = tmp_path / "protocol-compatibility.json"
    output_dir = tmp_path / "out"

    _write_json(baseline_path, {"overall_status": "passed"})
    _write_json(hub_path, {"gate_passed": True, "scorecard": {"total": 91.5}})
    _write_json(fault_path, {"summary": {"total": 3, "failed": 0}})
    _write_json(
        compatibility_path,
        {
            "runtime_negotiation": [
                {"runtime": "langgraph", "supported": True},
                {"runtime": "crewai", "supported": True},
            ]
        },
    )

    monkeypatch.setattr(
        sys,
        "argv",
        [
            "generate_phase6_release_plan.py",
            "--release-baseline",
            str(baseline_path),
            "--evaluation-hub",
            str(hub_path),
            "--fault-stress",
            str(fault_path),
            "--protocol-compatibility",
            str(compatibility_path),
            "--output-dir",
            str(output_dir),
        ],
    )

    rc = module.main()
    assert rc == 0
    payload = json.loads((output_dir / "phase6-release-plan.json").read_text(encoding="utf-8"))
    assert payload["decision"] == "go"
    assert payload["blockers"] == []


def test_main_fail_on_hold_returns_nonzero(tmp_path, monkeypatch) -> None:
    module = _load_module()
    baseline_path = tmp_path / "release-baseline.json"
    hub_path = tmp_path / "evaluation-hub.json"
    output_dir = tmp_path / "out"

    _write_json(baseline_path, {"overall_status": "failed"})
    _write_json(hub_path, {"gate_passed": False, "scorecard": {"total": 45.0}})

    monkeypatch.setattr(
        sys,
        "argv",
        [
            "generate_phase6_release_plan.py",
            "--release-baseline",
            str(baseline_path),
            "--evaluation-hub",
            str(hub_path),
            "--output-dir",
            str(output_dir),
            "--fail-on-hold",
        ],
    )

    rc = module.main()
    assert rc == 1
