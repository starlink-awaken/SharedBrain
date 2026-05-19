from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Guardrails for core evolution implementation docs.
Authority: docs/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Core Evolution Docs Quality ≡ Test
# 内涵 ≝ {Test, Core, Evolution, Docs, Quality}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestCoreEvolutionDocsQuality)}
# 功能 ⊢ {Test_Core, Core_Evolution, Evolution_Init}
# =============================================================================



from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

CORE_EVOLUTION_DOCS = [
    "docs/25-implementation/active/20260303-core-evolution/20260303-technical-design.md",
    "docs/25-implementation/active/20260303-core-evolution/20260303-namespace-design.md",
    "docs/25-implementation/active/20260303-core-evolution/20260303-holographic-registry-design.md",
    "docs/25-implementation/active/20260303-core-evolution/20260303-migration-plan.md",
]


def test_core_evolution_docs_have_real_metadata() -> None:
    for relative_path in CORE_EVOLUTION_DOCS:
        content = (PROJECT_ROOT / relative_path).read_text(encoding="utf-8")
        assert "[待补充" not in content, relative_path
        assert "Type: Unknown" not in content, relative_path
        assert "Owner: '@Unassigned'" not in content, relative_path
        assert "AUTO_ADDED_METADATA" not in content, relative_path
