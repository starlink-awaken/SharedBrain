from __future__ import annotations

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
# Test Uri Router Performance ≡ Test
# 内涵 ≝ {Test, Uri, Router, Performance}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestUriRouterPerformance)}
# 功能 ⊢ {Test_Uri, Uri_Router, Router_Init}
# =============================================================================

"""
URI Router 性能基准测试

基于 architecture-evolution-master-plan-v2.0
Week 3-4 交付物: 性能基准测试
"""

from importlib import import_module
from pathlib import Path

if __package__ in (None, ""):
    from bootstrap import ensure_project_root_on_sys_path
else:
    from tests.performance.bootstrap import ensure_project_root_on_sys_path

BOS_ROOT = ensure_project_root_on_sys_path(Path(__file__).resolve().parents[2])

performance_benchmark_module = import_module("nucleus.Z_Spore.engine.performance_benchmark")
PerformanceBenchmark = performance_benchmark_module.PerformanceBenchmark
benchmark = performance_benchmark_module.benchmark
URIRouter = import_module("nucleus.Z_Microkernel.organs.uri_router").URIRouter


def dummy_handler(*args, **kwargs):
    """简单的测试处理器"""
    return {"status": "ok"}


def test_uri_router_performance():
    """运行 URI Router 性能基准测试"""
    benchmark_suite = PerformanceBenchmark()

    router = URIRouter()

    # 手动注册测试处理器
    router.register("execution", "coordinator", dummy_handler)
    router.register("agent", "orchestrator", dummy_handler)
    router.register("tool", "dispatcher", dummy_handler)
    router.register("microkernel", "test", dummy_handler)

    # 测试 1: resolve() 基线性能
    @benchmark("uri_router_resolve_baseline", iterations=10000)
    def test_resolve_baseline():
        router.resolve("bos://execution/coordinator")

    # 测试 2: 不同 domain 的解析
    @benchmark("uri_router_resolve_agent_domain", iterations=10000)
    def test_resolve_agent():
        router.resolve("bos://agent/orchestrator")

    @benchmark("uri_router_resolve_tool_domain", iterations=10000)
    def test_resolve_tool():
        router.resolve("bos://tool/dispatcher")

    # 测试 3: register() 性能
    @benchmark("uri_router_register", iterations=1000)
    def test_register():
        router.register("microkernel", "dynamic_test", dummy_handler)

    # 测试 4: list_routes() 性能
    @benchmark("uri_router_list_routes", iterations=10000)
    def test_list_routes():
        router.list_routes()

    # 测试 5: 简单的 URI 解析（不调用实际处理器）
    @benchmark("uri_router_resolve_only", iterations=20000)
    def test_resolve_only():
        # 只解析，不调用
        uri = "bos://execution/coordinator"
        path = uri[6:]  # 移除 'bos://'
        parts = path.split("/")
        parts[0]
        parts[1]

    # 运行所有测试
    benchmark_suite.add_result(test_resolve_baseline())
    benchmark_suite.add_result(test_resolve_agent())
    benchmark_suite.add_result(test_resolve_tool())
    benchmark_suite.add_result(test_register())
    benchmark_suite.add_result(test_list_routes())
    benchmark_suite.add_result(test_resolve_only())

    # 打印结果
    print("\n" + "=" * 80)
    print("🚀 URIRouter 性能基准测试")
    print("=" * 80)
    benchmark_suite.print_summary()

    # 返回结果字典用于进一步处理
    return benchmark_suite.to_dict()


if __name__ == "__main__":
    results = test_uri_router_performance()

    # 保存结果到文件（可选）
    import json

    output_file = (
        BOS_ROOT
        / "docs"
        / "25-implementation"
        / "active"
        / "20260303-architecture-evolution-execution-plan"
        / "performance-benchmark-latest.json"
    )
    output_file.parent.mkdir(parents=True, exist_ok=True)
    output_file.write_text(json.dumps(results, indent=2, ensure_ascii=False))
    print(f"💾 性能数据已保存到: {output_file}")
