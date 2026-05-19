from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Import hygiene guardrail for Z-Spore engine shell tests.
Tags:
  - tests
  - nucleus
  - z-spore
  - import-hygiene
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Spore Engine Import Hygiene ≡ Test
# 内涵 ≝ {Test, Spore, Engine, Import, Hygiene}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestSporeEngineImportHygiene)}
# 功能 ⊢ {Test_Spore, Spore_Engine, Engine_Init}
# =============================================================================



from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]


def _source(relative_path: str) -> str:
    return (PROJECT_ROOT / relative_path).read_text(encoding="utf-8")


def test_spore_engine_shell_tests_use_canonical_imports() -> None:
    context_source = _source("tests/unit/nucleus/Z-Spore/engine/test_context_compressor.py")
    vector_source = _source("tests/unit/nucleus/Z-Spore/engine/test_vector_search.py")
    env_source = _source("tests/unit/nucleus/Z-Microkernel/engine/test_env_resolver.py")

    for source in (context_source, vector_source, env_source):
        assert "sys.path.insert" not in source

    assert (
        "from nucleus.Z_Spore.engine.context_compressor import ContextCompressor" in context_source
    )
    assert "from nucleus.Z_Spore.engine.vector_indexer import VectorIndexer" in vector_source
    assert (
        '@patch("nucleus.Z_Spore.engine.vector_indexer.VectorIndexer.get_embedding")'
        in vector_source
    )
    assert "from nucleus.Z_Spore.engine.env_resolver import Config, EnvResolver" in env_source
