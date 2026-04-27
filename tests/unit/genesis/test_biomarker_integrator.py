# ---
# domain: D-Genesis
# layer: test
# status: active
# ---
from __future__ import annotations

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
