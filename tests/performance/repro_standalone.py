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
# Repro Standalone ≡ Module
# 内涵 ≝ {Repro, Standalone}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, ReproStandalone)}
# 功能 ⊢ {Repro_Standalone, Init_Repro, Validate_Standalone}
# =============================================================================

import os
import time
from pathlib import Path

if __package__ in (None, ""):
    from bootstrap import ensure_project_root_on_sys_path
else:
    from tests.performance.bootstrap import ensure_project_root_on_sys_path

PROJECT_ROOT = ensure_project_root_on_sys_path(Path(__file__).resolve().parents[2])

def run_repro():
    # [PB-5] Set BOS_ROOT to the real project root
    os.environ["BOS_ROOT"] = str(PROJECT_ROOT)
    print("--- B-OS Performance RCA Repro ---")
    print(f"Project Root: {PROJECT_ROOT}")

    from nucleus.Z_Microkernel.engine.metrics_oracle import MetricsOracle

    oracle = MetricsOracle()

    # 1. Check SLO Report
    print("\n[1] Checking SLO Report from real DB...")
    report = oracle.get_slo_report()

    huge_entry = next((item for item in report if item["endpoint"] == "/api/huge"), None)
    if huge_entry:
        print(f"  ❌ DETECTED: {huge_entry['endpoint']} has latency {huge_entry['p99']}ms")
    else:
        print("  ✅ No /api/huge entry found (already cleaned or wrong DB).")

    slow_eps = [item for item in report if item["p99"] > 2000 and item["endpoint"] != "/api/huge"]
    if slow_eps:
        print(f"  ⚠️  Found {len(slow_eps)} other slow endpoints (>2s):")
        for ep in slow_eps:
            print(f"    - {ep['endpoint']}: {ep['p99']}ms (Samples: {ep['count']})")

    # 2. FactGraph Deep Recursion Test
    print("\n[2] FactGraph Deep Recursion Test (Target: RCA-03)...")
    from organs.D_Memory.organs.fact_graph import FactGraph

    fg = FactGraph(db_path=str(PROJECT_ROOT / "data/db/organs/execution/test_perf_standalone.db"))

    n = 2000
    print(f"  Inserting {n} sequential nodes using batching...")
    start = time.time()
    facts = [(f"node_{i}", "relates_to", f"node_{i + 1}", None) for i in range(n)]
    fg.add_facts(facts)
    print(f"  Batch insert took {(time.time() - start) * 1000:.2f}ms")

    print("  Running recursive query (depth 100)...")
    start = time.time()
    results = fg.recursive_query("node_0", max_depth=100)
    duration = (time.time() - start) * 1000
    print(f"  Recursive query took {duration:.2f}ms, returned {len(results)} results")

    if duration > 100:
        print("  ❌ PERFORMANCE BOTTLENECK: Recursive query exceeded 100ms budget.")
    else:
        print("  ✅ PERFORMANCE OK: Recursive query within budget.")


if __name__ == "__main__":
    run_repro()
