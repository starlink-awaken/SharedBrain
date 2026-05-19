from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Guardrails for remaining high-value architecture docs and protocol references.
Authority: docs/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Architecture Remaining Docs Quality ≡ Test
# 内涵 ≝ {Test, Architecture, Remaining, Docs, Quality}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestArchitectureRemainingDocsQuality)}
# 功能 ⊢ {Test_Architecture, Architecture_Remaining, Remaining_Init}
# =============================================================================



from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

ARCHITECTURE_DOCS = [
    "docs/20-architecture/32-rule-layer-restructuring.md",
    "docs/20-architecture/33-role-worker-decoupling.md",
    "docs/20-architecture/39-phase10-architecture-spec.md",
    "docs/20-architecture/protocols/gate-review-protocol.md",
    "docs/20-architecture/protocols/retro-protocol.md",
    "docs/20-architecture/rfcs/README.md",
    "docs/20-architecture/rfcs/RFC-003-Universal-Storage-DAL.md",
]


def test_remaining_architecture_docs_have_real_metadata() -> None:
    for relative_path in ARCHITECTURE_DOCS:
        content = (PROJECT_ROOT / relative_path).read_text(encoding="utf-8")
        assert "[待补充" not in content, relative_path
        assert "Type: Unknown" not in content, relative_path
        assert "Owner: '@Unassigned'" not in content, relative_path
        assert "AUTO_ADDED_METADATA" not in content, relative_path
