from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Copilot"
Layer: tests/unit
Summary: Focused boundary guard for troubleshooting diagnosis semantics and runbook handoff.
Authority: docs/AGENTS.md
---
"""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _read_doc(relative_path: str) -> str:
    return (PROJECT_ROOT / relative_path).read_text(encoding="utf-8").lower()


def test_troubleshooting_keeps_diagnosis_semantics_and_hands_remediation_to_runbook() -> None:
    troubleshooting = _read_doc("docs/03-operations/troubleshooting.md")

    assert "诊断流程" in troubleshooting
    assert "信息收集" in troubleshooting or "错误日志" in troubleshooting
    assert "docs/03-operations/runbook.md" in troubleshooting
    assert "docker compose restart harness-core" not in troubleshooting


def test_runbook_keeps_procedure_ownership_and_hands_diagnosis_to_troubleshooting() -> None:
    runbook = _read_doc("docs/03-operations/runbook.md")
    intro = runbook.split("# b-os operations runbook", 1)[1].split("## 🗺️ 位置与职责", 1)[0]
    handoff = runbook.split("## governance closure handoff", 1)[1].split("## structured log access", 1)[0]

    assert "canonical executable path" in runbook
    assert "continuity chain" in runbook
    assert "docs/03-operations/troubleshooting.md" in intro or "docs/03-operations/troubleshooting.md" in handoff
