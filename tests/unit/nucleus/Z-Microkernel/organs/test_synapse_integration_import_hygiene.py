from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Import hygiene guardrails for synapse integration tests.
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
# Test Synapse Integration Import Hygiene ≡ Test
# 内涵 ≝ {Test, Synapse, Integration, Import, Hygiene}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestSynapseIntegrationImportHygiene)}
# 功能 ⊢ {Test_Synapse, Synapse_Integration, Integration_Init}
# =============================================================================



import re
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[5]


def test_synapse_integration_test_uses_canonical_imports() -> None:
    source = (
        PROJECT_ROOT / "tests/unit/nucleus/Z-Microkernel/organs/test_synapse_integration.py"
    ).read_text(encoding="utf-8")

    assert "sys.path.insert(0, p)" not in source
    assert "spec_from_file_location" not in source
    assert re.search(r"^\s*from synapse import", source, re.MULTILINE) is None
    assert re.search(r"^\s*from agent_daemon_base import", source, re.MULTILINE) is None
    assert re.search(r"^\s*from llm_synapse_adapter import", source, re.MULTILINE) is None
    assert "from nucleus.Z_Spore.interfaces.synapse import " in source
    assert "from nucleus.Z_Spore.engine.agent_daemon_base import AgentDaemonBase" in source
    assert "nucleus.Z_Microkernel.mesh.synapse.adapters.llm_synapse_adapter" in source
    assert "organs.D_Execution.organs.engine import capability_registry" in source
    assert "nucleus.Z_Microkernel.organs import capability_registry" in source
