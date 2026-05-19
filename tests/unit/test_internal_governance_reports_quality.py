from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Guardrails for high-visibility internal governance reports.
Authority: docs/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Internal Governance Reports Quality ≡ Test
# 内涵 ≝ {Test, Internal, Governance, Reports, Quality}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestInternalGovernanceReportsQuality)}
# 功能 ⊢ {Test_Internal, Internal_Governance, Governance_Init}
# =============================================================================



from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

GOVERNANCE_REPORT_DOCS = [
    "docs/90-internal/governance/reports/2026-03-04-governance-complete.md",
    "docs/90-internal/governance/reports/2026-03-04-phase4-remediation.md",
    "docs/90-internal/governance/reports/2026-03-04-file-organization.md",
    "docs/90-internal/governance/reports/2026-03-04-governance-progress.md",
    "docs/90-internal/governance/reports/2026-03-11-product-user-gap-review.md",
    "docs/90-internal/governance/reports/2026-03-11-dexecution-import-hygiene-policy.md",
    "docs/90-internal/governance/reports/2026-03-11-stability-governance-charter.md",
]


def test_governance_reports_have_real_metadata() -> None:
    for relative_path in GOVERNANCE_REPORT_DOCS:
        content = (PROJECT_ROOT / relative_path).read_text(encoding="utf-8")
        assert "[待补充" not in content, relative_path
        assert "Type: Unknown" not in content, relative_path
        assert "Owner: '@Unassigned'" not in content, relative_path
