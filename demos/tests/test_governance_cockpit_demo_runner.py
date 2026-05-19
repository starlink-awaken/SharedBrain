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
# Test Governance Cockpit Demo Runner ≡ Test
# 内涵 ≝ {Test, Governance, Cockpit, Demo, Runner}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestGovernanceCockpitDemoRunner)}
# 功能 ⊢ {Test_Governance, Governance_Cockpit, Cockpit_Init}
# =============================================================================


import contextlib
import json
from io import StringIO
from pathlib import Path

from demos.tests.test_governance_cockpit_demo_flow import _write_manifest
from demos.tools import governance_cockpit_demo_runner as runner


def test_runner_generates_html_and_json_artifacts(tmp_path: Path) -> None:
    bundle_dir = tmp_path / "cockpit-demo"
    _write_manifest(bundle_dir)
    output_dir = tmp_path / "consumer-output"

    stdout = StringIO()
    with contextlib.redirect_stdout(stdout):
        exit_code = runner.main([str(bundle_dir), "--output-dir", str(output_dir)])

    output = stdout.getvalue()
    assert exit_code == 0
    assert "Governance Cockpit Demo Runner" in output
    assert f"Manifest: {bundle_dir / 'manifest.json'}" in output
    assert f"HTML Summary: {output_dir / 'consumer-summary.html'}" in output
    assert f"JSON Summary: {output_dir / 'consumer-summary.json'}" in output
    assert (output_dir / "consumer-summary.html").exists()
    assert (output_dir / "consumer-summary.json").exists()

    payload = json.loads((output_dir / "consumer-summary.json").read_text(encoding="utf-8"))
    assert payload["site"]["title"] == "Hive Sovereignty Cockpit Demo"
    assert len(payload["tasks"]) == 2
    assert payload["tasks"][0]["local_possession"] == {
        "role_id": "role-local-a",
        "governance_scope": "cockpit",
        "owner_id": "@Prime",
    }
    assert payload["tasks"][0]["local_command"] == {
        "title": "Exit Local Possession",
        "command": "bos unpossess",
    }
    html = (output_dir / "consumer-summary.html").read_text(encoding="utf-8")
    assert "Local Possession" in html
    assert "bos unpossess" in html


def test_runner_supports_task_filter(tmp_path: Path) -> None:
    bundle_dir = tmp_path / "cockpit-demo"
    _write_manifest(bundle_dir)

    stdout = StringIO()
    with contextlib.redirect_stdout(stdout):
        exit_code = runner.main(["--task-id", "task-a", str(bundle_dir)])

    output = stdout.getvalue()
    assert exit_code == 0
    assert "Task Filter: task-a" in output
    assert "- task-a [warning/medium] live_degraded_workers -> task-a.html | hero=Enter Safe Mode" in output
    assert "  local=role-local-a | scope=cockpit | owner=@Prime | next=bos unpossess" in output
    assert "- task-b" not in output

    artifacts_dir = bundle_dir / "consumer-artifacts"
    payload = json.loads((artifacts_dir / "consumer-summary.json").read_text(encoding="utf-8"))
    assert len(payload["tasks"]) == 1
    assert payload["tasks"][0]["task_id"] == "task-a"
    assert payload["tasks"][0]["local_command"]["command"] == "bos unpossess"
