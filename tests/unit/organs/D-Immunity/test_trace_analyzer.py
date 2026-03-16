import time
import pytest
from organs.D_Immunity.organs.trace_analyzer import TraceAnalyzer

def test_trace_analyzer_healthy_flow():
    analyzer = TraceAnalyzer(window_seconds=1.0, max_calls_per_second=5)
    trace_id = "healthy-trace"
    
    # Record fewer than max calls
    for _ in range(5):
        assert analyzer.record_call(trace_id) is True
    
    assert analyzer.is_quarantined(trace_id) is False

def test_trace_analyzer_metabolic_storm():
    analyzer = TraceAnalyzer(window_seconds=1.0, max_calls_per_second=5)
    trace_id = "storm-trace"
    
    # Record 5 calls (limit)
    for _ in range(5):
        assert analyzer.record_call(trace_id) is True
    
    # 6th call should trigger quarantine
    assert analyzer.record_call(trace_id) is False
    assert analyzer.is_quarantined(trace_id) is True
    
    # Subsequent calls should still fail
    assert analyzer.record_call(trace_id) is False

def test_trace_analyzer_window_sliding():
    analyzer = TraceAnalyzer(window_seconds=0.1, max_calls_per_second=5)
    trace_id = "sliding-trace"
    
    # Record 5 calls
    for _ in range(5):
        analyzer.record_call(trace_id)
    
    # Wait for window to slide
    time.sleep(0.15)
    
    # Should be able to record again
    assert analyzer.record_call(trace_id) is True
    assert analyzer.is_quarantined(trace_id) is False

def test_trace_analyzer_release():
    analyzer = TraceAnalyzer(window_seconds=1.0, max_calls_per_second=5)
    trace_id = "quarantined-trace"
    
    # Trigger quarantine
    for _ in range(6):
        analyzer.record_call(trace_id)
    
    assert analyzer.is_quarantined(trace_id) is True
    
    # Release
    analyzer.release(trace_id)
    assert analyzer.is_quarantined(trace_id) is False
    
    # Should be able to record again
    assert analyzer.record_call(trace_id) is True
