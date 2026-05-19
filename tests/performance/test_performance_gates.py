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
# Test Performance Gates ≡ Test
# 内涵 ≝ {Test, Performance, Gates}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestPerformanceGates)}
# 功能 ⊢ {Test_Performance, Performance_Gates, Gates_Init}
# =============================================================================

from pathlib import Path

import pytest

from nucleus.Z_Microkernel.engine.metrics_oracle import MetricsOracle

# [PB-5] Set BOS_ROOT to the real project root
PROJECT_ROOT = Path(__file__).parents[2]


@pytest.fixture(autouse=True)
def _set_bos_root(monkeypatch):
    monkeypatch.setenv("BOS_ROOT", str(PROJECT_ROOT))


def test_no_extreme_latencies():
    """
    [PB-5] RCA-01/02: Ensure no endpoint has latency > 5000ms.
    This will fail if the mock 999999ms data is still present.
    """
    oracle = MetricsOracle()
    report = oracle.get_slo_report()

    slow_endpoints = [item for item in report if item["p99"] > 5000]

    if slow_endpoints:
        msg = "Extreme latencies detected:\n"
        for ep in slow_endpoints:
            msg += f"  - {ep['endpoint']}: {ep['p99']}ms\n"
        pytest.fail(msg)


def test_no_mock_data():
    """
    [PB-5] Verify that no obviously fake data (999999ms) exists.
    """
    oracle = MetricsOracle()
    report = oracle.get_slo_report()

    fake_data = [item for item in report if item["p99"] == 999999.0]
    assert not fake_data, f"Fake mock data found: {fake_data}"
