from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Import hygiene guardrails for governance-related nucleus organ tests.
Tags:
  - tests
  - nucleus
  - governance
  - import-hygiene
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Governance Hooks Import Hygiene ≡ Test
# 内涵 ≝ {Test, Governance, Hooks, Import, Hygiene}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestGovernanceHooksImportHygiene)}
# 功能 ⊢ {Test_Governance, Governance_Hooks, Hooks_Init}
# =============================================================================



import re
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[5]


def _read_source(name: str) -> str:
    return (PROJECT_ROOT / f"tests/unit/nucleus/Z-Microkernel/organs/{name}").read_text(
        encoding="utf-8"
    )


def test_arbitrator_related_tests_use_canonical_imports() -> None:
    arbitrator_source = _read_source("test_arbitrator.py")
    delegation_source = _read_source("test_delegation_hook.py")
    metabolic_source = _read_source("test_metabolic_lock.py")

    for source in (arbitrator_source, delegation_source, metabolic_source):
        assert "sys.path.insert" not in source

    assert re.search(r"^\s*from arbitrator import", arbitrator_source, re.MULTILINE) is None
    assert re.search(r"^\s*from arbitrator import", delegation_source, re.MULTILINE) is None
    assert re.search(r"^\s*from metabolic_lock import", metabolic_source, re.MULTILINE) is None
    assert re.search(r"^\s*from intent_particle import", metabolic_source, re.MULTILINE) is None

    assert (
        "from nucleus.Z_Microkernel.organs.arbitrator import ConflictArbitrator"
        in arbitrator_source
    )
    assert (
        "from nucleus.Z_Microkernel.organs.arbitrator import ConflictArbitrator"
        in delegation_source
    )
    assert (
        "from organs.D_Execution.organs.intent_particle import IntentParticle" in metabolic_source
    )
    assert "from organs.D_Immunity.organs.metabolic_lock import MetabolicLock" in metabolic_source
