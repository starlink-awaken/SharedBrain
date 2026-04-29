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
    audit_report = (PROJECT_ROOT / "analysis/audits/TECHNICAL_AUDIT_REPORT.md").read_text(
        encoding="utf-8"
    )
    fixes_roadmap = (PROJECT_ROOT / "analysis/audits/CRITICAL_FIXES_ROADMAP.md").read_text(
        encoding="utf-8"
    )

    assert "active source of truth" in tech_debt_tracker
    assert "Historical reference only" in technical_debt
    assert "Historical audit snapshot only" in audit_report
    assert "Roadmap / proposal only" in fixes_roadmap


def test_historical_reports_are_not_duplicated_at_repository_root() -> None:
    """Completed audits, roadmaps, reviews, and delivery reports live under analysis/."""
    stale_root_reports = [
        "CRITICAL_FIXES_ROADMAP.md",
        "DOCUMENTATION_ANALYSIS_REPORT.md",
        "DOCUMENTATION_CHECKLIST.md",
        "DOCUMENTATION_COMPLETE.md",
        "DOCUMENTATION_OPTIMIZATION_REPORT.md",
        "GEEK_AUDIT_SUMMARY.md",
        "M6_PROGRESS.md",
        "M6_RELEASE_NOTES.md",
        "PROJECT_ORGANIZATION_REPORT.md",
        "SCENE_REVIEW_01_02.md",
        "SCENE_REVIEW_03_04.md",
        "TECHNICAL_AUDIT_REPORT.md",
    ]

    present = [name for name in stale_root_reports if (PROJECT_ROOT / name).exists()]

    assert not present, "Historical report copies must move out of root: " + ", ".join(present)


def test_feature_overview_links_to_archived_m6_release_notes() -> None:
    root_overview = (PROJECT_ROOT / "docs/archive/root_cleanup_20260428/FEATURES_OVERVIEW.md").read_text(encoding="utf-8")

    assert "(analysis/milestones/M6_RELEASE_NOTES.md)" in root_overview


def test_architecture_reference_docs_defer_to_canonical_packet() -> None:
    architecture_index = (PROJECT_ROOT / "docs/20-architecture/README.md").read_text(encoding="utf-8")
    plain_english_reference = (
        PROJECT_ROOT / "docs/50-reference/53-architecture-simplified.md"
    ).read_text(encoding="utf-8")

    assert "存放当前有效的架构状态" in architecture_index
    assert "如果 plain-English 参考页、历史审计或旧提案与本目录冲突" in architecture_index
    assert "reference-only plain-English companion" in plain_english_reference
    assert "canonical architecture packet wins" in plain_english_reference
