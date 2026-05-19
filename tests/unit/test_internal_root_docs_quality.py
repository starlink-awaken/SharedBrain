from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Guardrails for visible internal docs entrypoints.
Authority: docs/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Internal Root Docs Quality ≡ Test
# 内涵 ≝ {Test, Internal, Root, Docs, Quality}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestInternalRootDocsQuality)}
# 功能 ⊢ {Test_Internal, Internal_Root, Root_Init}
# =============================================================================



from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

INTERNAL_ROOT_DOCS = [
    "docs/90-internal/AGENTS.md",
    "docs/90-internal/91-organization-guide.md",
]


def test_internal_root_docs_have_real_metadata() -> None:
    for relative_path in INTERNAL_ROOT_DOCS:
        content = (PROJECT_ROOT / relative_path).read_text(encoding="utf-8")
        assert "[待补充" not in content, relative_path
        assert "Type: Unknown" not in content, relative_path
        assert "Owner: '@Unassigned'" not in content, relative_path
