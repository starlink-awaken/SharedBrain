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
# Test Governance Cockpit Manifest Consumer ≡ Test
# 内涵 ≝ {Test, Governance, Cockpit, Manifest, Consumer}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestGovernanceCockpitManifestConsumer)}
# 功能 ⊢ {Test_Governance, Governance_Cockpit, Cockpit_Init}
# =============================================================================


import contextlib
import json
from io import StringIO
from pathlib import Path

from demos.examples.demos import governance_cockpit_manifest_consumer as consumer


def test_render_manifest_overview_surfaces_site_summary_and_pages(tmp_path: Path) -> None:
    manifest_path = tmp_path / "manifest.json"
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

    lines = consumer.render_manifest_overview(manifest_path)

    assert lines == [
        "Governance Cockpit Demo Consumer",
        "Site: Hive Sovereignty Cockpit Demo (governance-cockpit-demo)",
        "Generated: 2026-03-26 10:00:00 UTC",
        "Primary Task: task-a",
        "Summary: total=2 | critical=0 | attention=1 | contained=0 | stable=1",
        "Pages: index=index.html | primary=task-a.html",
        "Tasks:",
        "- task-a [warning/medium] live_degraded_workers -> task-a.html | hero=Enter Safe Mode",
        "  local=role-local-a | scope=cockpit | owner=@Prime | next=bos unpossess",
        "- task-b [success/low] stable -> task-b.html | hero=Review Audit",
    ]


def test_main_supports_json_output(tmp_path: Path) -> None:
    manifest_path = tmp_path / "manifest.json"
    payload = {
        "site": {
            "title": "Hive Sovereignty Cockpit Demo",
            "kind": "governance-cockpit-demo",
            "generated_at": "2026-03-26 10:00:00 UTC",
            "primary_task_id": "task-a",
        },
        "summary": {
            "total_tasks": 1,
            "critical": 0,
            "attention": 1,
            "contained": 0,
            "stable": 0,
        },
        "pages": {
            "index": "index.html",
            "primary": "task-a.html",
            "tasks": {
                "task-a": "task-a.html",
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
            }
        ],
    }
    manifest_path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")

    stdout = StringIO()
    with contextlib.redirect_stdout(stdout):
        exit_code = consumer.main(["--json", str(manifest_path)])

    assert exit_code == 0
    assert json.loads(stdout.getvalue()) == payload


def test_render_manifest_overview_supports_task_filter(tmp_path: Path) -> None:
    manifest_path = tmp_path / "manifest.json"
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

    lines = consumer.render_manifest_overview(manifest_path, task_id="task-b")

    assert lines == [
        "Governance Cockpit Demo Consumer",
        "Site: Hive Sovereignty Cockpit Demo (governance-cockpit-demo)",
        "Generated: 2026-03-26 10:00:00 UTC",
        "Primary Task: task-a",
        "Summary: total=2 | critical=0 | attention=1 | contained=0 | stable=1",
        "Pages: index=index.html | primary=task-a.html",
        "Tasks:",
        "- task-b [success/low] stable -> task-b.html | hero=Review Audit",
    ]


def test_main_supports_json_task_filter(tmp_path: Path) -> None:
    manifest_path = tmp_path / "manifest.json"
    payload = {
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
    }
    manifest_path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")

    stdout = StringIO()
    with contextlib.redirect_stdout(stdout):
        exit_code = consumer.main(["--json", "--task-id", "task-b", str(manifest_path)])

    assert exit_code == 0
    filtered = json.loads(stdout.getvalue())
    assert filtered["tasks"] == [
        {
            "task_id": "task-b",
            "page_name": "task-b.html",
            "risk": "low",
            "severity": "success",
            "concern": "stable",
            "hero": "Review Audit",
        }
    ]


def test_main_supports_html_summary_output(tmp_path: Path) -> None:
    manifest_path = tmp_path / "manifest.json"
    payload = {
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
    }
    manifest_path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")

    stdout = StringIO()
    with contextlib.redirect_stdout(stdout):
        exit_code = consumer.main(["--html-summary", str(manifest_path)])

    assert exit_code == 0
    html = stdout.getvalue()
    assert "<!doctype html>" in html.lower()
    assert "<title>Governance Cockpit Manifest Summary</title>" in html
    assert "Hive Sovereignty Cockpit Demo" in html
    assert "task-a.html" in html
    assert "task-b.html" in html
    assert "Enter Safe Mode" in html
    assert "Review Audit" in html
    assert "Local Possession" in html
    assert "role-local-a | scope=cockpit | owner=@Prime" in html
    assert "bos unpossess" in html


def test_main_supports_html_summary_output_file(tmp_path: Path) -> None:
    manifest_path = tmp_path / "manifest.json"
    output_path = tmp_path / "summary.html"
    payload = {
        "site": {
            "title": "Hive Sovereignty Cockpit Demo",
            "kind": "governance-cockpit-demo",
            "generated_at": "2026-03-26 10:00:00 UTC",
            "primary_task_id": "task-a",
        },
        "summary": {
            "total_tasks": 1,
            "critical": 0,
            "attention": 1,
            "contained": 0,
            "stable": 0,
        },
        "pages": {
            "index": "index.html",
            "primary": "task-a.html",
            "tasks": {
                "task-a": "task-a.html",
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
            }
        ],
    }
    manifest_path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")

    stdout = StringIO()
    with contextlib.redirect_stdout(stdout):
        exit_code = consumer.main(
            ["--html-summary", "--output", str(output_path), str(manifest_path)]
        )

    assert exit_code == 0
    assert output_path.exists()
    html = output_path.read_text(encoding="utf-8")
    assert "<!doctype html>" in html.lower()
    assert "Governance Cockpit Manifest Summary" in html
    assert stdout.getvalue().strip() == f"HTML summary written to {output_path}"
