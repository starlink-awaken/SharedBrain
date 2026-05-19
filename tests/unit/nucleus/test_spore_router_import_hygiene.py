from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Import hygiene guardrail for M4 and Z-Spore router shell tests.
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
# Test Spore Router Import Hygiene ≡ Test
# 内涵 ≝ {Test, Spore, Router, Import, Hygiene}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestSporeRouterImportHygiene)}
# 功能 ⊢ {Test_Spore, Spore_Router, Router_Init}
# =============================================================================



from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]


def _source(relative_path: str) -> str:
    return (PROJECT_ROOT / relative_path).read_text(encoding="utf-8")


def test_m4_and_spore_router_tests_use_canonical_imports() -> None:
    m4_source = _source("tests/unit/nucleus/M4/test_m4_autonomy.py")
    router_source = _source("tests/unit/nucleus/Z-Spore/engine/test_uri_router_and_ils.py")

    for source in (m4_source, router_source):
        assert "sys.path.insert" not in source

    assert (
        "from nucleus.Z_Core.L2_Law.rfc_pipeline import RFCPipeline, RFCPipelineError, RFCState"
        in m4_source
    )
    assert "from organs.D_Genesis.organs.memrl.memrl_engine import MEMRLEngine" in m4_source
    assert "from nucleus.Z_Spore.gene_stitcher import GeneStitcher" in m4_source

    assert 'importlib.import_module("nucleus.Z_Spore.engine.uri_router")' in router_source
    assert "from nucleus.Z_Spore.engine.rwlock import RWLock" in router_source
    assert "from nucleus.Z_Spore.engine.metrics import Counter" in router_source
    assert "from nucleus.Z_Spore.engine.metrics import Histogram" in router_source
