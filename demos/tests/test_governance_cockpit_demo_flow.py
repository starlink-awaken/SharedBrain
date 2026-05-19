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
# Test Governance Cockpit Demo Flow ≡ Test
# 内涵 ≝ {Test, Governance, Cockpit, Demo, Flow}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestGovernanceCockpitDemoFlow)}
# 功能 ⊢ {Test_Governance, Governance_Cockpit, Cockpit_Init}
# =============================================================================


import contextlib
import json
from io import StringIO
from pathlib import Path

from demos.tools import governance_cockpit_demo_flow as flow


def _write_manifest(bundle_dir: Path) -> Path:
    bundle_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = bundle_dir / "manifest.json"
    manifest_path.write_text(
        json.dumps(
            {
                "site": {
                    "title": "Hive Sovereignty Cockpit Demo",
                    "kind": "governance-cockpit-demo",
                    "generated_at": "2026-03-26 10:00:00 UTC",
                    "primary_task_id": "task-a",
                },
                "summary": {
                    "total_tasks": 2,
                    "critical": 0,
                    "attention": 1,
                    "contained": 0,
                    "stable": 1,
                },
                "pages": {
                    "index": "index.html",
                    "primary": "task-a.html",
                    "tasks": {
                        "task-a": "task-a.html",
                        "task-b": "task-b.html",
                    },
                },
                "tasks": [
                    {
                        "task_id": "task-a",
                        "page_name": "task-a.html",
                        "risk": "medium",
                        "severity": "warning",
                        "concern": "live_degraded_workers",
                        "hero": "Enter Safe Mode",
                        "local_possession": {
                            "role_id": "role-local-a",
                            "governance_scope": "cockpit",
                            "owner_id": "@Prime",
                        },
                        "local_command": {
                            "title": "Exit Local Possession",
                            "command": "bos unpossess",
                        },
                    },
                    {
                        "task_id": "task-b",
                        "page_name": "task-b.html",
                        "risk": "low",
                        "severity": "success",
                        "concern": "stable",
                        "hero": "Review Audit",
                    },
                ],
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    return manifest_path


def test_main_accepts_bundle_dir_and_prints_overview(tmp_path: Path) -> None:
    bundle_dir = tmp_path / "cockpit-demo"
    _write_manifest(bundle_dir)

    stdout = StringIO()
    with contextlib.redirect_stdout(stdout):
        exit_code = flow.main([str(bundle_dir)])

    output = stdout.getvalue()
    assert exit_code == 0
    assert "Governance Cockpit Demo Flow" in output
    assert f"Manifest: {bundle_dir / 'manifest.json'}" in output
    assert "Site: Hive Sovereignty Cockpit Demo (governance-cockpit-demo)" in output
    assert "- task-a [warning/medium] live_degraded_workers -> task-a.html | hero=Enter Safe Mode" in output


def test_main_can_write_html_summary_from_bundle_dir(tmp_path: Path) -> None:
    bundle_dir = tmp_path / "cockpit-demo"
    _write_manifest(bundle_dir)
    output_path = tmp_path / "flow-summary.html"

    stdout = StringIO()
    with contextlib.redirect_stdout(stdout):
        exit_code = flow.main([str(bundle_dir), "--html-out", str(output_path)])

    assert exit_code == 0
    assert output_path.exists()
    html = output_path.read_text(encoding="utf-8")
    assert "<!doctype html>" in html.lower()
    assert "Governance Cockpit Manifest Summary" in html
    assert stdout.getvalue().strip().endswith(f"HTML Summary: {output_path}")


def test_main_supports_task_filter_for_overview_and_html_summary(tmp_path: Path) -> None:
    bundle_dir = tmp_path / "cockpit-demo"
    _write_manifest(bundle_dir)
    output_path = tmp_path / "task-a-summary.html"

    stdout = StringIO()
    with contextlib.redirect_stdout(stdout):
        exit_code = flow.main(
            [
                "--task-id",
                "task-a",
                str(bundle_dir),
                "--html-out",
                str(output_path),
            ]
        )

    output = stdout.getvalue()
    assert exit_code == 0
    assert "- task-a [warning/medium] live_degraded_workers -> task-a.html | hero=Enter Safe Mode" in output
    assert "- task-b" not in output
    html = output_path.read_text(encoding="utf-8")
    assert "task-a.html" in html
    assert "task-b.html" not in html


def test_main_supports_json_passthrough_and_task_filter(tmp_path: Path) -> None:
    bundle_dir = tmp_path / "cockpit-demo"
    _write_manifest(bundle_dir)

    stdout = StringIO()
    with contextlib.redirect_stdout(stdout):
        exit_code = flow.main(["--json", "--task-id", "task-b", str(bundle_dir)])

    assert exit_code == 0
    payload = json.loads(stdout.getvalue())
    assert payload["site"]["title"] == "Hive Sovereignty Cockpit Demo"
    assert len(payload["tasks"]) == 1
    assert payload["tasks"][0]["task_id"] == "task-b"
