from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Biomarker Integrator ≡ Test
# 内涵 ≝ {Test, Biomarker, Integrator}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestBiomarkerIntegrator)}
# 功能 ⊢ {Test_Biomarker, Biomarker_Integrator, Integrator_Init}
# =============================================================================

# ---
# domain: D-Genesis
# layer: test
# status: active
# ---

from tests.unit.bootstrap import ensure_project_root_on_sys_path

ensure_project_root_on_sys_path()


from organs.D_Execution.organs.plugins.dynamic.biomarker_integrator import execute_tool  # noqa: E402,I001


def test_biomarker_integrator_optimal():
    params = {
        "telomere_length": 15.0,  # Target
        "nad_level": 100.0,  # Max
        "bio_age_delta": -5.0,  # 5 years younger
    }
    result = execute_tool(params)
    assert result["status"] == "success"
    assert result["healthspan_index"] >= 0.9


def test_biomarker_integrator_critical():
    params = {
        "telomere_length": 5.0,  # Short
        "nad_level": 20.0,  # Low
        "bio_age_delta": 10.0,  # 10 years older
    }
    result = execute_tool(params)
    assert result["status"] == "success"
    assert result["healthspan_index"] < 0.4
