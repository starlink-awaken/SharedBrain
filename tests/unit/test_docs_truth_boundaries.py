"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Guardrails for canonical-vs-historical documentation boundaries.
Authority: docs/AGENTS.md
---
"""

from __future__ import annotations

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def test_debt_and_audit_docs_are_explicitly_labeled() -> None:
    tech_debt_tracker = (
        PROJECT_ROOT / "docs/25-implementation/milestones/tech-debt-tracker.md"
    ).read_text(encoding="utf-8")
    technical_debt = (PROJECT_ROOT / "TECHNICAL_DEBT.md").read_text(encoding="utf-8")
    audit_report = (PROJECT_ROOT / "TECHNICAL_AUDIT_REPORT.md").read_text(encoding="utf-8")
    fixes_roadmap = (PROJECT_ROOT / "CRITICAL_FIXES_ROADMAP.md").read_text(encoding="utf-8")

    assert "active source of truth" in tech_debt_tracker
    assert "Historical reference only" in technical_debt
    assert "Historical audit snapshot only" in audit_report
    assert "Roadmap / proposal only" in fixes_roadmap


def test_architecture_reference_docs_defer_to_canonical_packet() -> None:
    architecture_index = (PROJECT_ROOT / "docs/20-architecture/README.md").read_text(encoding="utf-8")
    plain_english_reference = (
        PROJECT_ROOT / "docs/50-reference/53-architecture-simplified.md"
    ).read_text(encoding="utf-8")

    assert "存放当前有效的架构状态" in architecture_index
    assert "如果 plain-English 参考页、历史审计或旧提案与本目录冲突" in architecture_index
    assert "reference-only plain-English companion" in plain_english_reference
    assert "canonical architecture packet wins" in plain_english_reference
