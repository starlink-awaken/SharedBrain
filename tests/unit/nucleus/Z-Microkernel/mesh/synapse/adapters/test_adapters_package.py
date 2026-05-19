from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Package import hygiene coverage for mesh.synapse.adapters.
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
# Test Adapters Package ≡ Test
# 内涵 ≝ {Test, Adapters, Package}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestAdaptersPackage)}
# 功能 ⊢ {Test_Adapters, Adapters_Package, Package_Init}
# =============================================================================



import importlib
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[7]


def test_adapters_package_exports_llm_adapter_from_canonical_source() -> None:
    CanonicalLLMAdapter = importlib.import_module("nucleus.Z_Spore.engine.llm_adapter").LLMAdapter
    LLMAdapter = importlib.import_module("nucleus.Z_Microkernel.mesh.synapse.adapters").LLMAdapter

    assert LLMAdapter is CanonicalLLMAdapter


def test_adapters_package_source_has_no_dead_local_llm_adapter_import() -> None:
    source = (PROJECT_ROOT / "nucleus/Z-Microkernel/mesh/synapse/adapters/__init__.py").read_text(
        encoding="utf-8"
    )

    assert "mesh.synapse.adapters.llm_adapter" not in source
    assert "from nucleus.Z_Spore.engine.llm_adapter import LLMAdapter" in source


def test_local_llm_adapter_module_is_thin_canonical_shim() -> None:
    source = (
        PROJECT_ROOT / "nucleus/Z-Microkernel/mesh/synapse/adapters/llm_adapter.py"
    ).read_text(encoding="utf-8")

    assert (
        "from nucleus.Z_Spore.engine.llm_adapter import LLMAdapter, StandardAdapter, get_default_adapter"
        in source
    )
    assert "class StandardAdapter" not in source
