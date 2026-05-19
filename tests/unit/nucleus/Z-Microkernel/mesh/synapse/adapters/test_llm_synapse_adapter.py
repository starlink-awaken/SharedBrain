from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Canonical import hygiene coverage for LLMSynapseAdapter.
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
# Test Llm Synapse Adapter ≡ Test
# 内涵 ≝ {Test, Llm, Synapse, Adapter}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestLlmSynapseAdapter)}
# 功能 ⊢ {Test_Llm, Llm_Synapse, Synapse_Init}
# =============================================================================



from pathlib import Path

from nucleus.Z_Microkernel.mesh.synapse.adapters.llm_synapse_adapter import LLMSynapseAdapter

PROJECT_ROOT = Path(__file__).resolve().parents[7]


def test_llm_synapse_adapter_import_smoke() -> None:
    """LLMSynapseAdapter should remain importable via canonical package path."""
    assert LLMSynapseAdapter.__name__ == "LLMSynapseAdapter"


def test_llm_synapse_adapter_source_avoids_path_hacks() -> None:
    """Adapter source must not rely on sys.path mutation or raw fallback imports."""
    source = (
        PROJECT_ROOT / "nucleus/Z-Microkernel/mesh/synapse/adapters/llm_synapse_adapter.py"
    ).read_text(encoding="utf-8")

    assert "sys.path.insert" not in source
    assert "from synapse import" not in source
    assert "from llm_adapter import" not in source
