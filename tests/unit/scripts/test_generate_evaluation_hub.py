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
# Test Generate Evaluation Hub ≡ Test
# 内涵 ≝ {Test, Generate, Evaluation, Hub}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestGenerateEvaluationHub)}
# 功能 ⊢ {Test_Generate, Generate_Evaluation, Evaluation_Init}
# =============================================================================

# ---
# domain: tests
# layer: unit
# status: active
# ---

import json
import sys
from pathlib import Path

from tests.unit.bootstrap import load_module_from_path

PROJECT_ROOT = Path(__file__).resolve().parents[3]
MODULE_PATH = PROJECT_ROOT / "scripts/generate_evaluation_hub.py"


def _load_module():
    return load_module_from_path("generate_evaluation_hub_under_test", MODULE_PATH)


def test_compute_scorecard_aggregates_quality_slo_risk_dx() -> None:
    module = _load_module()
    baseline = {
        "checks": [
            {"status": "pass"},
            {"status": "warn"},
            {"status": "fail"},
        ],
        "risks": ["[MEDIUM] non critical drift"],
    }
    fault_stress = {"summary": {"total": 4, "passed": 3, "failed": 1}}
    governance_signals = {
        "dependency_drift_count": 2,
        "startup_warning_count": 1,
        "pending_approvals": 1,
    }

    scorecard = module.compute_scorecard(baseline, fault_stress, governance_signals)

    assert scorecard.quality == 50.0
    assert scorecard.slo == 75.0
    assert scorecard.risk == 85.0
    assert scorecard.dx == 87.0
    assert scorecard.total == 68.2


def test_main_generates_outputs_and_history(tmp_path, monkeypatch) -> None:
    module = _load_module()
    baseline_path = tmp_path / "release-baseline.json"
    baseline_path.write_text(
        json.dumps(
            {
                "checks": [{"status": "pass"}, {"status": "pass"}],
                "risks": [],
            }
        ),
        encoding="utf-8",
    )
    fault_path = tmp_path / "fault-stress-summary.json"
    fault_path.write_text(
        json.dumps({"summary": {"total": 3, "passed": 3, "failed": 0}}),
        encoding="utf-8",
    )
    governance_path = tmp_path / "governance-signals.json"
    governance_path.write_text(
        json.dumps(
            {
                "approval_token": "token-ok",
                "dependency_drift_count": 0,
                "startup_warning_count": 0,
            }
        ),
        encoding="utf-8",
    )
    output_dir = tmp_path / "out"
    history_path = tmp_path / "history.json"
    audit_db = tmp_path / "audit.db"
    compatibility_path = tmp_path / "protocol-compatibility.json"
    compatibility_path.write_text(
        json.dumps(
            {
                "protocol_matrix": {
                    "runtimes": {
                        "langgraph": {"status": "validated"},
                        "openai_agents_sdk": {"status": "validated"},
                        "crewai": {"status": "experimental"},
                    }
                }
            }
        ),
        encoding="utf-8",
    )

    monkeypatch.setattr(
        sys,
        "argv",
        [
            "generate_evaluation_hub.py",
            "--release-baseline",
            str(baseline_path),
            "--fault-stress",
            str(fault_path),
            "--governance-signals",
            str(governance_path),
            "--output-dir",
            str(output_dir),
            "--history-file",
            str(history_path),
            "--audit-db",
            str(audit_db),
            "--compatibility-matrix",
            str(compatibility_path),
            "--evaluation-id",
            "eval-ut-1",
        ],
    )

    rc = module.main()
    assert rc == 0
    assert (output_dir / "evaluation-hub.json").exists()
    assert (output_dir / "evaluation-hub.md").exists()
    report = json.loads((output_dir / "evaluation-hub.json").read_text(encoding="utf-8"))
    assert report["compatibility_matrix"] == str(compatibility_path)
    assert len(report["scenario_gates"]) == 4
    assert report["trend_snapshot"]["samples"] == 1
    assert any(item["name"] == "compatibility-coverage" for item in report["release_gate_evidence"])
    history = json.loads(history_path.read_text(encoding="utf-8"))
    assert len(history) == 1
    assert history[0]["decision"] == "auto_approved"
