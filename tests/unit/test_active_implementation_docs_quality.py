from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Guardrails for root active implementation docs under docs/25-implementation/active.
Authority: docs/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Active Implementation Docs Quality ≡ Test
# 内涵 ≝ {Test, Active, Implementation, Docs, Quality}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestActiveImplementationDocsQuality)}
# 功能 ⊢ {Test_Active, Active_Implementation, Implementation_Init}
# =============================================================================



from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

ACTIVE_IMPLEMENTATION_DOCS = [
    "docs/25-implementation/active/README.md",
    "docs/25-implementation/active/20260303-120000-create-uri-router-enhancement-prd.md",
    "docs/25-implementation/active/20260303-holo-swarm-evolution/README.md",
    "docs/25-implementation/active/20260304-functional-gaps-governance.md",
    "docs/25-implementation/active/20260304-uri-router-enhancement.md",
    "docs/25-implementation/active/20260304-duplicate-components-resolution.md",
    "docs/25-implementation/active/20260304-universal-synapse-architecture-integration.md",
    "docs/25-implementation/active/20260304-synapse-architecture-implementation.md",
    "docs/25-implementation/active/20260304-architecture-optimization-plan.md",
    "docs/25-implementation/active/20260304-headless-task-execution-plan.md",
]


def test_root_active_implementation_docs_have_real_metadata() -> None:
    for relative_path in ACTIVE_IMPLEMENTATION_DOCS:
        content = (PROJECT_ROOT / relative_path).read_text(encoding="utf-8")
        assert "[待补充" not in content, relative_path
        assert "Type: Unknown" not in content, relative_path
        assert "Owner: '@Unassigned'" not in content, relative_path
        assert "AUTO_ADDED_METADATA" not in content, relative_path
