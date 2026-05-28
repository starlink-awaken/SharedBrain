from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Guardrails for overview and docs index metadata quality.
Authority: docs/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Overview Docs Quality ≡ Test
# 内涵 ≝ {Test, Overview, Docs, Quality}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestOverviewDocsQuality)}
# 功能 ⊢ {Test_Overview, Overview_Docs, Docs_Init}
# =============================================================================



from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

OVERVIEW_DOCS = [
    "docs/AGENTS.md",
    "docs/README.md",
    "docs/00-overview/01-product-overview.md",
    "docs/00-overview/02-quick-start.md",
    "docs/00-overview/03-contributing.md",
    "docs/00-overview/04-code-of-conduct.md",
    "docs/00-overview/05-agents.md",
    "docs/00-overview/05-getting-started.md",
    "docs/00-overview/06-roadmap.md",
    "docs/00-overview/08-repository-boundaries.md",
    "docs/00-overview/feature-maturity.md",
    "docs/00-overview/product-architecture-overview.md",
    "docs/00-overview/runtime-core-vs-growth-surfaces.md",
]


def test_overview_docs_do_not_ship_template_placeholders() -> None:
    for relative_path in OVERVIEW_DOCS:
        content = (PROJECT_ROOT / relative_path).read_text(encoding="utf-8")
        assert "[待补充" not in content, relative_path
        assert "Type: Unknown" not in content, relative_path
        assert "Owner: '@Unassigned'" not in content, relative_path
