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
# Test Trace Analyzer ≡ Test
# 内涵 ≝ {Test, Trace, Analyzer}
# 外延 ≝ {e | e ∈ D-Immunity ∧ implements(e, TestTraceAnalyzer)}
# 功能 ⊢ {Test_Trace, Trace_Analyzer, Analyzer_Init}
# =============================================================================

import time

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


def test_trace_analyzer_burst_limit():
    # Max 10 calls per second, but max 3 in any 100ms window
    analyzer = TraceAnalyzer(
        window_seconds=1.0, max_calls_per_second=10, max_burst=3, burst_window=0.1
    )
    trace_id = "burst-trace"

    # 3 calls in quick succession should be fine
    for _ in range(3):
        assert analyzer.record_call(trace_id) is True

    # 4th call within 100ms should trigger quarantine
    assert analyzer.record_call(trace_id) is False
    assert analyzer.is_quarantined(trace_id) is True


def test_trace_analyzer_depth_limit():
    analyzer = TraceAnalyzer(max_depth=5)
    trace_id = "depth-trace"

    # Depth 5 is fine
    assert analyzer.record_call(trace_id, metadata={"depth": 5}) is True

    # Depth 6 triggers quarantine
    assert analyzer.record_call(trace_id, metadata={"depth": 6}) is False
    assert analyzer.is_quarantined(trace_id) is True
