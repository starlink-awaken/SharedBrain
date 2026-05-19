from __future__ import annotations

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
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Plans Docs Quality ≡ Test
# 内涵 ≝ {Test, Plans, Docs, Quality}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestPlansDocsQuality)}
# 功能 ⊢ {Test_Plans, Plans_Docs, Docs_Init}
# =============================================================================



from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
PLANS_DIR = PROJECT_ROOT / "docs" / "plans"


def test_plan_docs_have_real_metadata() -> None:
    plan_docs = sorted(PLANS_DIR.glob("*.md"))
    assert plan_docs, f"No plan docs found under {PLANS_DIR}"

    for plan_doc in plan_docs:
        relative_path = plan_doc.relative_to(PROJECT_ROOT)
        content = plan_doc.read_text(encoding="utf-8")
        assert "[待补充" not in content, relative_path
        assert "Type: Unknown" not in content, relative_path
        assert "Owner: '@Unassigned'" not in content, relative_path
