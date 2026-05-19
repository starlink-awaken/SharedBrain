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
# Demo 30 31 Integration ≡ Module
# 内涵 ≝ {Demo, 30, 31, Integration}
# 外延 ≝ {e | e ∈ Demos ∧ implements(e, Demo3031Integration)}
# 功能 ⊢ {Demo_30, 30_31, 31_Init}
# =============================================================================

"""
Demo 30-31: 集成测试演示

描述：完整生命周期和压力测试
运行时间：20 分钟
"""

import importlib.util
from pathlib import Path

bootstrap_path = Path(__file__).with_name("bootstrap.py")
spec = importlib.util.spec_from_file_location("demos_bootstrap", bootstrap_path)
if spec is None or spec.loader is None:
    raise ImportError(f"Cannot load bootstrap helper from {bootstrap_path}")
bootstrap_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bootstrap_module)
ensure_project_root_on_sys_path = bootstrap_module.ensure_project_root_on_sys_path

ensure_project_root_on_sys_path()

from tests.e2e import IntentToCompletionJourney, MultiAgentCollaborationJourney
from tests.fixtures import HighLoadFactory


def print_header(text: str):
    print("\n" + "=" * 60)
    print(f"  {text}")
    print("=" * 60)


def demo_30_full_lifecycle():
    """Demo 30: 完整生命周期"""
    print_header("🔄 Demo 30: 完整生命周期")

    journeys = [
        IntentToCompletionJourney(),
        MultiAgentCollaborationJourney(),
    ]

    results = []
    for journey in journeys:
        result = journey.run()
        results.append(result)
        print(f"  ✅ {result.journey_name}: {'成功' if result.success else '失败'}")

    all_success = all(r.success for r in results)
    print(f"\n  ✅ 完整生命周期：{'成功' if all_success else '部分失败'}")


def demo_31_stress_test():
    """Demo 31: 压力测试"""
    print_header("💪 Demo 31: 压力测试")

    # 高负载测试
    print("  生成高负载数据...")
    agents = HighLoadFactory.many_agents(100)
    tasks = HighLoadFactory.many_tasks(1000)

    print(f"  ✅ Agents: {len(agents)}")
    print(f"  ✅ Tasks: {len(tasks)}")

    # 并发测试
    print("\n  运行并发测试...")
    from concurrent.futures import ThreadPoolExecutor

    errors = []

    def worker(thread_id: int):
        del thread_id
        for _ in range(50):
            HighLoadFactory.many_agents(1)

    with ThreadPoolExecutor(max_workers=5) as executor:
        futures = [executor.submit(worker, i) for i in range(5)]
        for future in futures:
            try:
                future.result()
            except (RuntimeError, TypeError, ValueError) as e:
                errors.append(e)

    print("  ✅ 并发线程：5")
    print(f"  ✅ 错误数：{len(errors)}")

    print("\n  ✅ 压力测试完成")


def main():
    print_header("🔬 SharedBrain B-OS 集成测试演示")

    demo_30_full_lifecycle()
    demo_31_stress_test()

    print_header("✅ 所有集成测试演示完成")

    print("""
下一步:
  1. 运行 docs/archive/legacy_20260428/demos/05-benchmark/ - 性能基准 Demo
  2. 运行 ./RUN_ALL.sh --all - 运行所有 Demo
  3. 查看测试报告 - reports/
""")


if __name__ == "__main__":
    main()
