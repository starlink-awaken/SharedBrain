from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/integration
Summary: Import hygiene guardrails for architecture loop integration test.
Tags:
  - tests
  - integration
  - architecture
  - import-hygiene
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Architecture Loop Import Hygiene ≡ Test
# 内涵 ≝ {Test, Architecture, Loop, Import, Hygiene}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestArchitectureLoopImportHygiene)}
# 功能 ⊢ {Test_Architecture, Architecture_Loop, Loop_Init}
# =============================================================================



import re
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def test_architecture_loop_uses_canonical_imports() -> None:
    source = (PROJECT_ROOT / "tests/integration/test_architecture_loop.py").read_text(
        encoding="utf-8"
    )

    assert "sys.path.insert" not in source
    assert re.search(r"^\s*from energy_ledger import", source, re.MULTILINE) is None
    assert re.search(r"^\s*from synapse_hub import", source, re.MULTILINE) is None
    assert "from organs.D_Economy.organs.energy_ledger import EnergyLedger" in source
    assert "from nucleus.Z_Microkernel.mesh.synapse.hub import SynapseHub" in source
