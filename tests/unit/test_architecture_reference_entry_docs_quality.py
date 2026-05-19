from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Guardrails for high-value architecture and reference entry documents.
Authority: docs/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Architecture Reference Entry Docs Quality ≡ Test
# 内涵 ≝ {Test, Architecture, Reference, Entry, Docs, Quality}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestArchitectureReferenceEntryDocsQuality)}
# 功能 ⊢ {Test_Architecture, Architecture_Reference, Reference_Init}
# =============================================================================



from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

ENTRY_DOCS = [
    "docs/20-architecture/README.md",
    "docs/20-architecture/20-system-architecture.md",
    "docs/20-architecture/22-intent-metabolism-system.md",
    "docs/20-architecture/38-technical-blueprint.md",
    "docs/50-reference/50-api-reference.md",
    "docs/50-reference/51-developer-guide.md",
    "docs/50-reference/52-devtools-catalog.md",
    "docs/50-reference/53-architecture-simplified.md",
]


def test_architecture_and_reference_entry_docs_have_real_metadata() -> None:
    for relative_path in ENTRY_DOCS:
        content = (PROJECT_ROOT / relative_path).read_text(encoding="utf-8")
        assert "[待补充" not in content, relative_path
        assert "Type: Unknown" not in content, relative_path
        assert "Owner: '@Unassigned'" not in content, relative_path
