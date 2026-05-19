from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Import hygiene guardrail for root nucleus shell tests.
Tags:
  - tests
  - nucleus
  - import-hygiene
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Root Shell Import Hygiene ≡ Test
# 内涵 ≝ {Test, Root, Shell, Import, Hygiene}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestRootShellImportHygiene)}
# 功能 ⊢ {Test_Root, Root_Shell, Shell_Init}
# =============================================================================



from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]


def _source(name: str) -> str:
    return (PROJECT_ROOT / f"tests/unit/nucleus/{name}").read_text(encoding="utf-8")


def test_root_nucleus_shell_tests_use_canonical_imports() -> None:
    metacognition_source = _source("test_metacognition_scheduler.py")
    synapse_source = _source("test_m20_synapse_coverage.py")

    for source in (metacognition_source, synapse_source):
        assert "sys.path.insert" not in source

    assert (
        "from nucleus.Z_Microkernel.organs.metacognition_scheduler import (" in metacognition_source
    )
    assert (
        "from nucleus.Z_Microkernel.mesh.synapse.adapters.llm_synapse_adapter import LLMSynapseAdapter"
        in synapse_source
        or "from nucleus.Z_Microkernel.mesh.synapse.adapters.llm_synapse_adapter import ("
        in synapse_source
    )
