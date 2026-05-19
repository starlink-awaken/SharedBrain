from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/integration
Summary: Import hygiene guardrail for D-Genesis integration tests.
Tags:
  - tests
  - integration
  - d-genesis
  - import-hygiene
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Genesis Import Hygiene ≡ Test
# 内涵 ≝ {Test, Genesis, Import, Hygiene}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestGenesisImportHygiene)}
# 功能 ⊢ {Test_Genesis, Genesis_Import, Import_Init}
# =============================================================================



from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def test_p12_dgenesis_uses_canonical_package_imports() -> None:
    source = (PROJECT_ROOT / "tests/integration/test_p12_dgenesis_evolution.py").read_text(
        encoding="utf-8"
    )

    assert "sys.path.insert" not in source
    assert "from organs.D_Genesis.organs.exploration_engine import ExplorationEngine" in (source)
    assert "from organs.D_Genesis.organs.learning_orchestrator import LearningOrchestrator" in (
        source
    )
