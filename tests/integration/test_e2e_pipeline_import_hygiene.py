from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/integration
Summary: Import hygiene guardrail for the Wave 3 e2e pipeline integration suite.
Tags:
  - tests
  - integration
  - e2e
  - import-hygiene
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test E2e Pipeline Import Hygiene ≡ Test
# 内涵 ≝ {Test, E2e, Pipeline, Import, Hygiene}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestE2ePipelineImportHygiene)}
# 功能 ⊢ {Test_E2e, E2e_Pipeline, Pipeline_Init}
# =============================================================================



from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def test_e2e_pipeline_avoids_root_path_injection() -> None:
    source = (PROJECT_ROOT / "tests/integration/test_e2e_pipeline.py").read_text(encoding="utf-8")

    assert "sys.path.insert" not in source
    assert "from tests.integration.conftest_wave3 import inject_base_membrane_stub" in (source)
    assert "from nucleus.Z_Spore.interfaces.worker_context import read_worker_context" in source
