from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Import hygiene guardrails for synapse registry unit tests.
Tags:
  - tests
  - nucleus
  - synapse
  - import-hygiene
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Synapse Registry Import Hygiene ≡ Test
# 内涵 ≝ {Test, Synapse, Registry, Import, Hygiene}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestSynapseRegistryImportHygiene)}
# 功能 ⊢ {Test_Synapse, Synapse_Registry, Registry_Init}
# =============================================================================



import re
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[5]


def test_synapse_registry_test_uses_canonical_imports() -> None:
    source = (
        PROJECT_ROOT / "tests/unit/nucleus/Z-Microkernel/organs/test_synapse_registry.py"
    ).read_text(encoding="utf-8")

    assert "sys.path.insert" not in source
    assert re.search(r"^\s*from synapse import", source, re.MULTILINE) is None
    assert re.search(r"^\s*from synapse_registry import", source, re.MULTILINE) is None
    assert (
        "from nucleus.Z_Spore.interfaces.synapse import AgentCard, ISynapseWorker, MessageEnvelope, Receipt"
        in source
    )
    assert "from nucleus.Z_Microkernel.mesh.synapse.registry import " in source
