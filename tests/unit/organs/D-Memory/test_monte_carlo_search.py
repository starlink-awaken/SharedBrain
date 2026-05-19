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
# Test Monte Carlo Search ≡ Test
# 内涵 ≝ {Test, Monte, Carlo, Search}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, TestMonteCarloSearch)}
# 功能 ⊢ {Test_Monte, Monte_Carlo, Carlo_Init}
# =============================================================================

import pytest

from organs.D_Memory.organs.utils.search_utils import MonteCarloSampler


@pytest.fixture
def sampler():
    return MonteCarloSampler()

def test_importance_sampling_distribution(sampler):
    """Verify that results with higher relevance scores are sampled more frequently."""
    candidates = [
        {"id": "high", "score": 0.9, "content": "A"},
        {"id": "low", "score": 0.1, "content": "B"}
    ]

    # Run multiple samples to check distribution
    samples = []
    for _ in range(100):
        result = sampler.sample_weighted(candidates, count=1)
        samples.append(result[0]["id"])

    assert samples.count("high") > samples.count("low")

def test_roi_identification(sampler):
    """Verify that high-density relevance regions are identified as ROI."""
    results = [
        {"id": 1, "score": 0.8, "pos": [0.1, 0.1]},
        {"id": 2, "score": 0.85, "pos": [0.11, 0.11]},
        {"id": 3, "score": 0.2, "pos": [0.9, 0.9]}
    ]

    roi = sampler.identify_roi(results, radius=0.2)
    # ROI should contain IDs 1 and 2
    roi_ids = [r["id"] for r in roi]
    assert 1 in roi_ids
    assert 2 in roi_ids
    assert 3 not in roi_ids
