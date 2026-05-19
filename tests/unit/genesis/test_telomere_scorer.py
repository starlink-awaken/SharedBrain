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
# Test Telomere Scorer ≡ Test
# 内涵 ≝ {Test, Telomere, Scorer}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestTelomereScorer)}
# 功能 ⊢ {Test_Telomere, Telomere_Scorer, Scorer_Init}
# =============================================================================

from tests.unit.bootstrap import ensure_project_root_on_sys_path

ensure_project_root_on_sys_path()


from organs.D_Execution.organs.plugins.dynamic.telomere_scorer import execute_tool


def test_telomere_scorer_success():
    params = {
        "telomere_length": 12.5,
        "epigenetic_age": 35.0,
        "chronological_age": 45.0
    }
    result = execute_tool(**params)
    assert result["status"] == "success"
    assert result["score"] > 0.7  # (12.5/15 * 0.4) + (0.5 * (1 + 10/20) * 0.6) = 0.33 + 0.45 = 0.78
    assert result["biomarker_status"] == "warning" or result["biomarker_status"] == "optimal"
    assert result["age_delta"] == 10.0

def test_telomere_scorer_missing_params():
    params = {"telomere_length": 10.0}
    result = execute_tool(**params)
    assert result["status"] == "error"
    assert "Missing" in result["message"]

def test_telomere_scorer_low_score():
    params = {
        "telomere_length": 3.0,
        "epigenetic_age": 70.0,
        "chronological_age": 60.0
    }
    result = execute_tool(**params)
    assert result["status"] == "success"
    # (3/15 * 0.4) + (0.5 * (1 + (-10)/20) * 0.6) = 0.08 + 0.15 = 0.23
    assert result["score"] < 0.4
    assert result["biomarker_status"] == "critical"
