from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Copilot"
Layer: tests/unit
Summary: Focused boundary guards for the canonical operations router and compatibility index.
Authority: docs/AGENTS.md
---
"""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _read(relative_path: str) -> str:
    return (PROJECT_ROOT / relative_path).read_text(encoding="utf-8")


def test_operations_readme_routes_observe_diagnose_execute_and_close_as_distinct_surfaces() -> None:
    operations = _read("docs/03-operations/README.md")

    assert "monitoring.md" in operations
    assert "troubleshooting.md" in operations
    assert "runbook.md" in operations
    assert "ops-governance-workflow.md" in operations
    assert "observe / projection" in operations.lower()
    assert "diagnose" in operations.lower()
    assert "execute" in operations.lower()
    assert "close" in operations.lower()
    assert "监控配置" not in operations
    assert "日常运维操作" not in operations
