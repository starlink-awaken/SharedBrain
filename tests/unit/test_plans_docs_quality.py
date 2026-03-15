"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Guardrails for visible planning docs under docs/plans.
Authority: docs/AGENTS.md
---
"""

from __future__ import annotations

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

PLAN_DOCS = [
    "docs/plans/2026-03-10-codex-agent-setup.md",
    "docs/plans/2026-03-10-architecture-convergence.md",
    "docs/plans/2026-03-10-technical-debt-remediation.md",
]


def test_plan_docs_have_real_metadata() -> None:
    for relative_path in PLAN_DOCS:
        content = (PROJECT_ROOT / relative_path).read_text(encoding="utf-8")
        assert "[待补充" not in content, relative_path
        assert "Type: Unknown" not in content, relative_path
        assert "Owner: '@Unassigned'" not in content, relative_path
