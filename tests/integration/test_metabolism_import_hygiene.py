from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/integration
Summary: Import hygiene guardrail for metabolism integration tests.
Tags:
  - tests
  - integration
  - economy
  - execution
  - import-hygiene
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Metabolism Import Hygiene ≡ Test
# 内涵 ≝ {Test, Metabolism, Import, Hygiene}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestMetabolismImportHygiene)}
# 功能 ⊢ {Test_Metabolism, Metabolism_Import, Import_Init}
# =============================================================================



from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def test_metabolism_integration_tests_use_canonical_imports() -> None:
    real_digestion_source = (PROJECT_ROOT / "tests/integration/test_real_digestion.py").read_text(
        encoding="utf-8"
    )
    energy_lifecycle_source = (
        PROJECT_ROOT / "tests/integration/test_energy_lifecycle.py"
    ).read_text(encoding="utf-8")
    distributor_source = (PROJECT_ROOT / "organs/D-Economy/organs/energy_distributor.py").read_text(
        encoding="utf-8"
    )

    for source in (real_digestion_source, energy_lifecycle_source):
        assert "sys.path.insert" not in source
        assert "sys.path.append" not in source

    assert "from organs.D_Execution.organs.intent_digestor import Digestor" in (
        real_digestion_source
    )
    assert "from organs.D_Economy.organs.energy_distributor import EnergyDistributor" in (
        energy_lifecycle_source
    )
    assert "from organs.D_Execution.organs.intent_digestor import IntentDigestor" in (
        energy_lifecycle_source
    )

    assert "from base_membrane import BaseMembrane" not in distributor_source
    assert (
        "from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane"
        in distributor_source
    )
    assert "from energy_ledger import EnergyLedger" not in distributor_source
    assert "from organs.D_Economy.organs.energy_ledger import EnergyLedger" in distributor_source
