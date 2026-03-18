import pytest
import asyncio
from unittest.mock import MagicMock, patch, AsyncMock
from organs.D_Genesis.organs.predictive_healer import PredictiveHealer, MetabolicData

@pytest.mark.asyncio
async def test_predictive_healer_anomaly_detection():
    healer = PredictiveHealer(history_size=20)
    
    # 1. Push normal data (10 samples)
    for i in range(10):
        healer.push_telemetry(MetabolicData(
            timestamp=float(i),
            cpu_load=0.2,
            mem_usage=0.3,
            latency_ms=10.0,
            error_count=0
        ))
    
    # 2. Push anomaly (high error count)
    for i in range(10, 15):
        healer.push_telemetry(MetabolicData(
            timestamp=float(i),
            cpu_load=0.2,
            mem_usage=0.3,
            latency_ms=10.0,
            error_count=5 # High error rate
        ))
        
    # 3. Analyze
    with patch.object(healer, "_predict_with_ollama", new_callable=AsyncMock) as mock_predict, \
         patch.object(healer, "_trigger_emergency_healing", new_callable=AsyncMock) as mock_trigger:
        
        mock_predict.return_value = {"storm_probability": 0.9, "reason": "Test Anomaly"}
        
        await healer.analyze_and_act()
        
        assert mock_predict.called
        assert mock_trigger.called

@pytest.mark.asyncio
async def test_predictive_healer_normal_behavior():
    healer = PredictiveHealer(history_size=20)
    
    # Push only normal data
    for i in range(15):
        healer.push_telemetry(MetabolicData(
            timestamp=float(i),
            cpu_load=0.1,
            mem_usage=0.1,
            latency_ms=5.0,
            error_count=0
        ))
        
    with patch.object(healer, "_predict_with_ollama", new_callable=AsyncMock) as mock_predict:
        await healer.analyze_and_act()
        assert not mock_predict.called
