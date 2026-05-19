from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Guardrails for high-visibility internal report docs outside archive/.
Authority: docs/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Internal Reports Docs Quality ≡ Test
# 内涵 ≝ {Test, Internal, Reports, Docs, Quality}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestInternalReportsDocsQuality)}
# 功能 ⊢ {Test_Internal, Internal_Reports, Reports_Init}
# =============================================================================



from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

INTERNAL_REPORT_DOCS = [
    "docs/90-internal/reports/metadata-automation-implementation-2026-03-07.md",
    "docs/90-internal/reports/2026-03-13-documentation-system-analysis.md",
    "docs/90-internal/reports/2026-03-07-cleanup/README.md",
    "docs/90-internal/reports/2026-03-07-cleanup/01-deprecated-files-cleanup.md",
    "docs/90-internal/reports/2026-03-07-cleanup/02-code-cleanup-notice-zh.md",
    "docs/90-internal/reports/2026-03-07-cleanup/03-compatibility-cleanup.md",
    "docs/90-internal/reports/2026-03-07-cleanup/04-cleanup-completion-notice-zh.md",
    "docs/90-internal/reports/2026-03-07-file-management/README.md",
    "docs/90-internal/reports/2026-03-07-file-management/00-proposal-zh.md",
    "docs/90-internal/reports/2026-03-07-file-management/01-implementation-report.md",
    "docs/90-internal/reports/2026-03-07-file-management/02-final-migration-report.md",
    "docs/90-internal/reports/2026-03-07-file-management/03-summary-zh.md",
    "docs/90-internal/reports/2026-03-07-file-management/04-completion-notice-zh.md",
]


def test_internal_reports_have_real_metadata() -> None:
    for relative_path in INTERNAL_REPORT_DOCS:
        content = (PROJECT_ROOT / relative_path).read_text(encoding="utf-8")
        assert "[待补充" not in content, relative_path
        assert "Type: Unknown" not in content, relative_path
        assert "Owner: '@Unassigned'" not in content, relative_path
