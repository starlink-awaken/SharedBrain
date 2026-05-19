from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/integration
Summary: Import hygiene guardrail for governance pipeline integration tests.
Tags:
  - tests
  - integration
  - governance
  - import-hygiene
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Governance Integration Import Hygiene ≡ Test
# 内涵 ≝ {Test, Governance, Integration, Import, Hygiene}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestGovernanceIntegrationImportHygiene)}
# 功能 ⊢ {Test_Governance, Governance_Integration, Integration_Init}
# =============================================================================



from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def test_governance_integration_tests_avoid_root_path_injection() -> None:
    conductor_source = (PROJECT_ROOT / "tests/integration/test_conductor_pipeline.py").read_text(
        encoding="utf-8"
    )
    acceptance_source = (PROJECT_ROOT / "tests/integration/test_acceptance_matrix.py").read_text(
        encoding="utf-8"
    )

    for source in (conductor_source, acceptance_source):
        assert "sys.path.insert" not in source

    assert "from tests.integration.conftest_wave3 import inject_base_membrane_stub" in (
        acceptance_source
    )
    assert "from organs.D_Governance.organs.cycle_runner import CycleRunner" in (conductor_source)
