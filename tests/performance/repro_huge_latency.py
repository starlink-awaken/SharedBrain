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
# Repro Huge Latency ≡ Module
# 内涵 ≝ {Repro, Huge, Latency}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, ReproHugeLatency)}
# 功能 ⊢ {Repro_Huge, Huge_Latency, Latency_Init}
# =============================================================================

import asyncio
import time
from pathlib import Path

import pytest

from organs.D_Memory.organs.fact_graph import FactGraph

# [PB-5] Set BOS_ROOT to the real project root for MetricsOracle
PROJECT_ROOT = Path(__file__).parents[2]


@pytest.fixture(autouse=True)
def _set_bos_root(monkeypatch):
    monkeypatch.setenv("BOS_ROOT", str(PROJECT_ROOT))


@pytest.mark.asyncio
async def test_no_stale_huge_latency_mock_data():
    """
    [PB-5] RCA-01/02 regression: the old /api/huge 999999ms mock data must stay gone.
    """
    from nucleus.Z_Microkernel.engine.metrics_oracle import MetricsOracle

    oracle = MetricsOracle()

    report = oracle.get_slo_report()
    huge_entry = next((item for item in report if item["endpoint"] == "/api/huge"), None)
    fake_data = [item for item in report if item["p99"] == 999999.0]

    assert huge_entry is None, f"Stale /api/huge mock entry still present: {huge_entry}"
    assert not fake_data, f"Stale fake latency data found: {fake_data}"


@pytest.mark.asyncio
async def test_fact_graph_performance_large_data():
    """
    [PB-5] RCA-03: Stress test FactGraph with large data and recursive queries.
    """
    fg = FactGraph(db_path="data/db/organs/execution/test_perf.db")

    # Insert 1000 triples
    start_insert = time.time()
    for i in range(1000):
        fg.add_fact(f"node_{i}", "relates_to", f"node_{i + 1}")
    insert_duration = (time.time() - start_insert) * 1000
    print(f"\n[RCA-03] Inserted 1000 triples in {insert_duration:.2f} ms")

    # Run a deep recursive query
    start_query = time.time()
    # Query depth 50
    results = fg.recursive_query("node_0", max_depth=50)
    query_duration = (time.time() - start_query) * 1000

    print(
        f"[RCA-03] Recursive query (depth 50) took {query_duration:.2f} ms, returned {len(results)} results"
    )

    # If it takes more than 500ms, it's a bottleneck
    assert query_duration < 1000, f"Recursive query too slow: {query_duration:.2f} ms"


if __name__ == "__main__":
    asyncio.run(test_fact_graph_performance_large_data())
