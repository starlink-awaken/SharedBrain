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
# Test Predictive Healer ≡ Test
# 内涵 ≝ {Test, Predictive, Healer}
# 外延 ≝ {e | e ∈ D-Genesis ∧ implements(e, TestPredictiveHealer)}
# 功能 ⊢ {Test_Predictive, Predictive_Healer, Healer_Init}
# =============================================================================

from pathlib import Path
from unittest.mock import AsyncMock, patch

import pytest

from organs.D_Genesis.organs.predictive_healer import MetabolicData, PredictiveHealer

_REPO_ROOT = Path(__file__).resolve().parents[4]


def test_predictive_healer_source_avoids_direct_fact_graph_import():
    source = (_REPO_ROOT / "organs" / "D-Genesis" / "organs" / "predictive_healer.py").read_text(
        encoding="utf-8"
    )

    assert "from organs.D_Memory.organs.fact_graph import" not in source


@pytest.mark.asyncio
async def test_predictive_healer_anomaly_detection():
    healer = PredictiveHealer(history_size=20)

    # 1. Push normal data (10 samples)
    for i in range(10):
        healer.push_telemetry(
            MetabolicData(
                timestamp=float(i), cpu_load=0.2, mem_usage=0.3, latency_ms=10.0, error_count=0
            )
        )

    # 2. Push anomaly (high error count)
    for i in range(10, 15):
        healer.push_telemetry(
            MetabolicData(
                timestamp=float(i),
                cpu_load=0.2,
                mem_usage=0.3,
                latency_ms=10.0,
                error_count=5,  # High error rate
            )
        )

    # 3. Analyze
    with (
        patch.object(healer, "_predict_with_ollama", new_callable=AsyncMock) as mock_predict,
        patch.object(healer, "_trigger_emergency_healing", new_callable=AsyncMock) as mock_trigger,
    ):
        mock_predict.return_value = {"storm_probability": 0.9, "reason": "Test Anomaly"}

        await healer.analyze_and_act()

        assert mock_predict.called
        assert mock_trigger.called


@pytest.mark.asyncio
async def test_predictive_healer_normal_behavior():
    healer = PredictiveHealer(history_size=20)

    # Push only normal data
    for i in range(15):
        healer.push_telemetry(
            MetabolicData(
                timestamp=float(i), cpu_load=0.1, mem_usage=0.1, latency_ms=5.0, error_count=0
            )
        )

    with patch.object(healer, "_predict_with_ollama", new_callable=AsyncMock) as mock_predict:
        await healer.analyze_and_act()
        assert not mock_predict.called


@pytest.mark.asyncio
async def test_predictive_healer_handles_fact_graph_loader_failure(monkeypatch):
    healer = PredictiveHealer(history_size=20)

    import importlib as stdlib_importlib

    original_import_module = stdlib_importlib.import_module

    def guarded_import(name: str, package: str | None = None):
        if name == "organs.D_Memory.organs.fact_graph":
            raise OSError("fact graph loader boom")
        return original_import_module(name, package)

    monkeypatch.setattr(
        "organs.D_Genesis.organs.predictive_healer.importlib.import_module",
        guarded_import,
    )

    result = await healer._trigger_emergency_healing(
        {"reason": "loader boom", "storm_probability": 0.95}
    )

    assert result is False
