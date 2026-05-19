from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Import hygiene guardrails for synapse usage unit test.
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
# Test Synapse Usage Import Hygiene ≡ Test
# 内涵 ≝ {Test, Synapse, Usage, Import, Hygiene}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestSynapseUsageImportHygiene)}
# 功能 ⊢ {Test_Synapse, Synapse_Usage, Usage_Init}
# =============================================================================



import re
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[5]


def test_synapse_usage_test_uses_canonical_imports() -> None:
    source = (
        PROJECT_ROOT / "tests/unit/nucleus/Z-Microkernel/organs/test_synapse_usage.py"
    ).read_text(encoding="utf-8")

    assert "sys.path.insert" not in source
    assert re.search(r"^\s*from synapse_hub import", source, re.MULTILINE) is None
    assert "from nucleus.Z_Microkernel.mesh.synapse.hub import SynapseHub" in source
