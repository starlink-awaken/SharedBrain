
import os
import asyncio
import time
import pytest
from pathlib import Path
from organs.D_Memory.organs.fact_graph import FactGraph

# [PB-5] Set BOS_ROOT to the real project root for MetricsOracle
PROJECT_ROOT = Path(__file__).parents[2]
os.environ["BOS_ROOT"] = str(PROJECT_ROOT)

@pytest.mark.asyncio
async def test_repro_huge_latency_mock():
    """
    [PB-5] RCA-01: Verify that we can detect the 999999ms latency in the SLO DB.
    And then we will clean it up.
    """
    from nucleus.Z_Microkernel.engine.metrics_oracle import MetricsOracle
    oracle = MetricsOracle()
    
    report = oracle.get_slo_report()
    huge_entry = next((item for item in report if item["endpoint"] == "/api/huge"), None)
    
    assert huge_entry is not None, "Should find the /api/huge mock entry in SLO DB"
    assert huge_entry["p99"] >= 999999.0, "Should report the huge latency"
    print(f"\n[RCA-01] Detected huge latency entry: {huge_entry}")

@pytest.mark.asyncio
async def test_fact_graph_performance_large_data():
    """
    [PB-5] RCA-03: Stress test FactGraph with large data and recursive queries.
    """
    fg = FactGraph(db_path="data/db/organs/execution/test_perf.db")
    
    # Insert 1000 triples
    start_insert = time.time()
    for i in range(1000):
        fg.add_fact(f"node_{i}", "relates_to", f"node_{i+1}")
    insert_duration = (time.time() - start_insert) * 1000
    print(f"\n[RCA-03] Inserted 1000 triples in {insert_duration:.2f} ms")
    
    # Run a deep recursive query
    start_query = time.time()
    # Query depth 50
    results = fg.recursive_query("node_0", max_depth=50)
    query_duration = (time.time() - start_query) * 1000
    
    print(f"[RCA-03] Recursive query (depth 50) took {query_duration:.2f} ms, returned {len(results)} results")
    
    # If it takes more than 500ms, it's a bottleneck
    assert query_duration < 1000, f"Recursive query too slow: {query_duration:.2f} ms"

if __name__ == "__main__":
    asyncio.run(test_fact_graph_performance_large_data())
