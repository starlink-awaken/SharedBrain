from __future__ import annotations
"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: docs/archive/legacy_20260428/demos/AGENTS.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Run All Demos Governance Cockpit ≡ Test
# 内涵 ≝ {Test, Run, All, Demos, Governance, Cockpit}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestRunAllDemosGovernanceCockpit)}
# 功能 ⊢ {Test_Run, Run_All, All_Init}
# =============================================================================


import contextlib
import json
import sys
from io import StringIO
from pathlib import Path

from demos.tools import run_all_demos


def test_write_governance_cockpit_demo_manifest_creates_expected_contract(tmp_path: Path) -> None:
    manifest_path = run_all_demos._write_governance_cockpit_demo_manifest(tmp_path)

    payload = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert payload["site"]["kind"] == "governance-cockpit-demo"
    assert payload["summary"]["attention"] == 1
    assert payload["pages"]["primary"] == "task-demo-suite.html"
    assert payload["tasks"][0]["task_id"] == "task-demo-suite"
    assert payload["tasks"][0]["local_possession"] == {
        "role_id": "role-demo-suite",
        "governance_scope": "cockpit",
        "owner_id": "@Prime",
    }
    assert payload["tasks"][0]["local_command"] == {
        "title": "Exit Local Possession",
        "command": "bos unpossess",
    }


def test_run_governance_cockpit_demo_generates_consumer_artifacts(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setattr(run_all_demos, "_tmpdir", str(tmp_path))

    stdout = StringIO()
    with contextlib.redirect_stdout(stdout):
        run_all_demos._run_governance_cockpit_demo()

    output = stdout.getvalue()
    artifacts_dir = tmp_path / "governance-cockpit-demo" / "consumer-artifacts"
    assert "Governance Cockpit Demo Runner" in output
    assert "  local=role-demo-suite | scope=cockpit | owner=@Prime | next=bos unpossess" in output
    assert (artifacts_dir / "consumer-summary.html").exists()
    assert (artifacts_dir / "consumer-summary.json").exists()
    html = (artifacts_dir / "consumer-summary.html").read_text(encoding="utf-8")
    payload = json.loads((artifacts_dir / "consumer-summary.json").read_text(encoding="utf-8"))
    assert "Local Possession" in html
    assert "bos unpossess" in html
    assert payload["tasks"][0]["local_command"] == {
        "title": "Exit Local Possession",
        "command": "bos unpossess",
    }


def test_main_supports_only_governance_cockpit_filter(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setattr(run_all_demos, "_tmpdir", str(tmp_path))
    monkeypatch.setattr(run_all_demos, "DEMOS", [])
    monkeypatch.setattr(sys, "argv", ["run_all_demos.py", "--only", "governance-cockpit"])

    stdout = StringIO()
    with contextlib.redirect_stdout(stdout):
        run_all_demos.main()

    output = stdout.getvalue()
    assert "Filter: governance-cockpit" in output
    assert "▶ governance-cockpit" in output
    assert "Total: 1 passed, 0 failed, 0 skipped" in output


def test_main_can_list_available_demo_steps(monkeypatch) -> None:
    monkeypatch.setattr(sys, "argv", ["run_all_demos.py", "--list"])

    stdout = StringIO()
    with contextlib.redirect_stdout(stdout):
        run_all_demos.main()

    output = stdout.getvalue()
    assert "Available demo steps:" in output
    assert "- 01-quickstart" in output
    assert "- 14-education" in output
    assert "- governance-cockpit" in output
