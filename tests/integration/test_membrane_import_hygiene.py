from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/integration
Summary: Import hygiene guardrail for membrane integration tests.
Tags:
  - tests
  - integration
  - membrane
  - import-hygiene
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Membrane Import Hygiene ≡ Test
# 内涵 ≝ {Test, Membrane, Import, Hygiene}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestMembraneImportHygiene)}
# 功能 ⊢ {Test_Membrane, Membrane_Import, Import_Init}
# =============================================================================



from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def test_membrane_integration_avoids_root_path_injection() -> None:
    source = (PROJECT_ROOT / "tests/integration/test_membrane_integration.py").read_text(
        encoding="utf-8"
    )

    assert "sys.path.insert" not in source
    assert "from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane" in source
