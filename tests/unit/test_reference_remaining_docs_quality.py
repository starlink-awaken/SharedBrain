from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Guardrails for remaining high-value reference docs under docs/50-reference.
Authority: docs/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Reference Remaining Docs Quality ≡ Test
# 内涵 ≝ {Test, Reference, Remaining, Docs, Quality}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestReferenceRemainingDocsQuality)}
# 功能 ⊢ {Test_Reference, Reference_Remaining, Remaining_Init}
# =============================================================================



from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

REFERENCE_DOCS = [
    "docs/50-reference/AGENTS.md",
    "docs/50-reference/standards/README.md",
    "docs/50-reference/standards/01-naming-convention.md",
    "docs/50-reference/technical-reserve/README.md",
    "docs/50-reference/technical-reserve/reserve-alma-metamemory.md",
    "docs/50-reference/technical-reserve/reserve-thinking-states.md",
    "docs/50-reference/technical-reserve/reserve-leakage-controller.md",
    "docs/50-reference/whitepapers/29-omni-evolution-whitepaper.md",
]


def test_remaining_reference_docs_have_real_metadata() -> None:
    for relative_path in REFERENCE_DOCS:
        content = (PROJECT_ROOT / relative_path).read_text(encoding="utf-8")
        assert "[待补充" not in content, relative_path
        assert "Type: Unknown" not in content, relative_path
        assert "Owner: '@Unassigned'" not in content, relative_path
        assert "AUTO_ADDED_METADATA" not in content, relative_path
