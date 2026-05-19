from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Guardrails for technical reference notes under docs/50-reference/technical-notes.
Authority: docs/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Reference Technical Notes Quality ≡ Test
# 内涵 ≝ {Test, Reference, Technical, Notes, Quality}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestReferenceTechnicalNotesQuality)}
# 功能 ⊢ {Test_Reference, Reference_Technical, Technical_Init}
# =============================================================================



from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

TECHNICAL_NOTES = [
    "docs/50-reference/technical-notes/README.md",
    "docs/50-reference/technical-notes/40-ssot-governance-strategy.md",
    "docs/50-reference/technical-notes/41-symphony-loop-closure.md",
    "docs/50-reference/technical-notes/42-resilience-governance-expansion.md",
]


def test_reference_technical_notes_have_real_metadata() -> None:
    for relative_path in TECHNICAL_NOTES:
        content = (PROJECT_ROOT / relative_path).read_text(encoding="utf-8")
        assert "[待补充" not in content, relative_path
        assert "Type: Unknown" not in content, relative_path
        assert "Owner: '@Unassigned'" not in content, relative_path
        assert "AUTO_ADDED_METADATA" not in content, relative_path
