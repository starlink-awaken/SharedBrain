from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Import hygiene guardrail for membrane shell tests.
Tags:
  - tests
  - nucleus
  - membrane
  - import-hygiene
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Membrane Shell Import Hygiene ≡ Test
# 内涵 ≝ {Test, Membrane, Shell, Import, Hygiene}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestMembraneShellImportHygiene)}
# 功能 ⊢ {Test_Membrane, Membrane_Shell, Shell_Init}
# =============================================================================



from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]


def _source(relative_path: str) -> str:
    return (PROJECT_ROOT / relative_path).read_text(encoding="utf-8")


def test_membrane_shell_tests_use_canonical_imports() -> None:
    energy_source = _source("tests/unit/nucleus/Z-Spore/membrane/test_membrane_energy_loop.py")
    persistence_source = _source("tests/unit/nucleus/Z-Spore/membrane/test_membrane_persistence.py")
    validator_source = _source("tests/unit/nucleus/Z-Spore/test_membrane_validator_core.py")

    for source in (energy_source, persistence_source, validator_source):
        assert "sys.path.insert" not in source

    assert "from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane" in energy_source
    assert "from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane" in persistence_source
    assert (
        "from nucleus.Z_Spore.membrane.membrane_validator import MembraneValidator"
        in validator_source
    )
