#!/usr/bin/env python3
"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: docs/archive/legacy_20260428/demos/AGENTS.md
Layer: L3
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Demo 40 41 Benchmark ≡ Module
# 内涵 ≝ {Demo, 40, 41, Benchmark}
# 外延 ≝ {e | e ∈ Demos ∧ implements(e, Demo4041Benchmark)}
# 功能 ⊢ {Demo_40, 40_41, 41_Init}
# =============================================================================

"""
Demo 40-41: 性能基准演示

描述：延迟和吞吐量基准测试
运行时间：10 分钟
"""

import importlib.util
import time
from pathlib import Path

bootstrap_path = Path(__file__).with_name("bootstrap.py")
spec = importlib.util.spec_from_file_location("demos_bootstrap", bootstrap_path)
if spec is None or spec.loader is None:
    raise ImportError(f"Cannot load bootstrap helper from {bootstrap_path}")
bootstrap_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bootstrap_module)
ensure_project_root_on_sys_path = bootstrap_module.ensure_project_root_on_sys_path

ensure_project_root_on_sys_path()

from tests.fixtures import AgentCardFactory, EconomyFactory, HighLoadFactory, MemoryFactory
from tests.performance.test_regression import (
    PerformanceBaseline,
    measure_latency,
    measure_throughput,
)


def print_header(text: str):
    print("\n" + "=" * 60)
    print(f"  {text}")
    print("=" * 60)


def demo_40_latency():
    """Demo 40: 延迟基准"""
    print_header("⏱️ Demo 40: 延迟基准")

    baseline = PerformanceBaseline("tests/benchmark/baseline.json")

    # Agent 创建延迟
    def create_agent():
        return AgentCardFactory.create()

    agent_latency = measure_latency(create_agent, iterations=1000)
    baseline.set("agent_create_latency", agent_latency)
    print(f"  ✅ Agent 创建延迟：{agent_latency:.4f}ms")

    # Economy 创建延迟
    def create_economy():
        return EconomyFactory.create()

    economy_latency = measure_latency(create_economy, iterations=1000)
    baseline.set("economy_create_latency", economy_latency)
    print(f"  ✅ Economy 创建延迟：{economy_latency:.4f}ms")

    # Memory 创建延迟
    def create_memory():
        return MemoryFactory.create()

    memory_latency = measure_latency(create_memory, iterations=1000)
    baseline.set("memory_create_latency", memory_latency)
    print(f"  ✅ Memory 创建延迟：{memory_latency:.4f}ms")

    # 保存基线
    baseline.save()
    print(f"\n  ✅ 基线已保存：{baseline.baseline_file}")


def demo_41_throughput():
    """Demo 41: 吞吐量基准"""
    print_header("📊 Demo 41: 吞吐量基准")

    # Agent 创建吞吐量
    def create_agent():
        return AgentCardFactory.create()

    agent_tps = measure_throughput(create_agent, duration=1.0)
    print(f"  ✅ Agent 创建吞吐量：{agent_tps} ops/s")

    # Task 创建吞吐量
    from tests.fixtures import TaskRequestFactory

    def create_task():
        return TaskRequestFactory.create()

    task_tps = measure_throughput(create_task, duration=1.0)
    print(f"  ✅ Task 创建吞吐量：{task_tps} ops/s")

    # 高负载吞吐量
    print("\n  高负载测试...")
    start = time.perf_counter()
    HighLoadFactory.many_agents(500)
    HighLoadFactory.many_tasks(5000)
    elapsed = time.perf_counter() - start

    print(f"  ✅ 创建 500 Agents + 5000 Tasks: {elapsed:.2f}s")
    print(f"  ✅ 综合吞吐量：{(500+5000)/elapsed:.0f} ops/s")


def main():
    print_header("📈 SharedBrain B-OS 性能基准演示")

    demo_40_latency()
    demo_41_throughput()

    print_header("✅ 所有性能基准演示完成")

    print("""
下一步:
  1. 查看基线数据：cat tests/benchmark/baseline.json
  2. 运行回归检测：pytest tests/benchmark/test_regression.py
  3. 运行 ./RUN_ALL.sh --all - 运行所有 Demo
""")


if __name__ == "__main__":
    main()
