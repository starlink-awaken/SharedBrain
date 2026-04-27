import pytest
import sys
from pathlib import Path

# Add project root to sys.path
sys.path.append(str(Path(__file__).parent.parent.parent.parent.parent))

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
