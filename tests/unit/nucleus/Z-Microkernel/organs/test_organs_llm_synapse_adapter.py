from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Import hygiene coverage for the organs LLMSynapseAdapter shim.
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
# Test Organs Llm Synapse Adapter ≡ Test
# 内涵 ≝ {Test, Organs, Llm, Synapse, Adapter}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestOrgansLlmSynapseAdapter)}
# 功能 ⊢ {Test_Organs, Organs_Llm, Llm_Init}
# =============================================================================



import re
from pathlib import Path

from nucleus.Z_Microkernel.organs.llm_synapse_adapter import LLMSynapseAdapter

PROJECT_ROOT = Path(__file__).resolve().parents[5]


def test_organs_llm_synapse_adapter_import_smoke() -> None:
    """The compatibility shim remains importable via package path."""
    assert LLMSynapseAdapter.__name__ == "LLMSynapseAdapter"


def test_organs_llm_synapse_adapter_source_avoids_path_hacks() -> None:
    """The shim must use canonical synapse interface imports."""
    source = (PROJECT_ROOT / "nucleus/Z-Microkernel/organs/llm_synapse_adapter.py").read_text(
        encoding="utf-8"
    )

    assert "sys.path.insert" not in source
    assert re.search(r"^\s*from synapse import", source, re.MULTILINE) is None
    assert (
        "from nucleus.Z_Spore.interfaces.synapse import AgentCard, ISynapseWorker, MessageEnvelope, Receipt"
        in source
    )
