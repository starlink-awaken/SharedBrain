from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Copilot"
Layer: tests/unit
Summary: Focused boundary guard for the operations workflow handing execution to the runbook.
Authority: docs/AGENTS.md
---
"""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _read(relative_path: str) -> str:
    return (PROJECT_ROOT / relative_path).read_text(encoding="utf-8").lower()


def test_workflow_hands_execution_to_runbook_and_keeps_closure_semantics() -> None:
    workflow = _read("docs/03-operations/ops-governance-workflow.md")

    assert "docs/03-operations/runbook.md" in workflow
    assert "approval" in workflow
    assert "done criteria" in workflow
    assert "executable command chain (copy/paste baseline)" not in workflow
    assert "kubectl rollout restart deploy/sharedbrain-bos -n sharedbrain" not in workflow
