"""
---
Type: Benchmark
Status: ACTIVE
Version: 1.0.0
Summary: Benchmark for VectorMemoryGateway performance with large datasets.
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Vector Performance ≡ Test
# 内涵 ≝ {Test, Vector, Performance}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, TestVectorPerformance)}
# 功能 ⊢ {Test_Vector, Vector_Performance, Performance_Init}
# =============================================================================


import os
import time

import pytest

from organs.D_Memory.organs.vector_memory_gateway import VectorMemoryGateway


class TestVectorBenchmark:
    @pytest.fixture
    def gateway(self, tmp_path):
        os.environ["BOS_ROOT"] = str(tmp_path)
        gw = VectorMemoryGateway()
        return gw

    def test_search_performance_large_scale(self, gateway):
        """测试大规模数据下的搜索性能。"""
        # 准备 1100 条模拟数据（触发 1000 条的索引阈值）
        worker_id = "bench_worker"
        role = "bench_role"
        uri, token = gateway.issue_access_pass(worker_id, role)

        print("\n[Benchmark] Injecting 1100 records...")
        start_inject = time.time()
        for i in range(1100):
            gateway.write_memory(
                uri, token, f"This is memory fragment number {i} for performance testing."
            )
        inject_duration = time.time() - start_inject
        print(f"[Benchmark] Injection completed in {inject_duration:.2f}s")

        # 执行 10 次搜索并取平均值
        latencies = []
        for _i in range(10):
            start_search = time.perf_counter()
            gateway.search_memory(uri, token, "performance testing fragment", limit=5)
            latencies.append((time.perf_counter() - start_search) * 1000)

        avg_latency = sum(latencies) / len(latencies)
        print(f"[Benchmark] Average search latency (Indexed): {avg_latency:.2f}ms")

        # 预期有索引时延迟应降低或保持极低
        assert avg_latency < 50
