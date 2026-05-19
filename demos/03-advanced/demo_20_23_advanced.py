from __future__ import annotations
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

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Demo 20 23 Advanced ≡ Module
# 内涵 ≝ {Demo, 20, 23, Advanced}
# 外延 ≝ {e | e ∈ Demos ∧ implements(e, Demo2023Advanced)}
# 功能 ⊢ {Demo_20, 20_23, 23_Init}
# =============================================================================

"""
Demo 20-23: 高级功能演示合集

描述：演示多 Agent 协同、交响乐协议、演化循环、混沌韧性
运行时间：15 分钟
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

from tests.chaos import ChaosScenario, CPUOverloadInjector, ResilienceValidator
from tests.e2e import IntentToCompletionJourney
from tests.fixtures import LargeScaleFactory, LifecycleScenarioFactory


def print_header(text: str):
    print("\n" + "=" * 60)
    print(f"  {text}")
    print("=" * 60)


def demo_20_multi_agent():
    """Demo 20: 多 Agent 协同"""
    print_header("👥 Demo 20: 多 Agent 协同")

    scenario = LifecycleScenarioFactory.multi_agent_scenario()

    print(f"  ✅ 场景：{scenario.name}")
    print(f"  ✅ Agent 数量：{len(scenario.agents)}")

    for i, agent in enumerate(scenario.agents):
        print(f"     Agent {i+1}: {agent.persona}")

    print("\n  ✅ 多 Agent 协同演示完成")


def demo_21_symphony_protocol():
    """Demo 21: 交响乐协议"""
    print_header("🎼 Demo 21: 交响乐协议")

    journey = IntentToCompletionJourney()
    result = journey.run()

    print(f"  ✅ 旅程：{result.journey_name}")
    print(f"  ✅ 步骤通过：{result.steps_passed}")
    print(f"  ✅ 步骤失败：{result.steps_failed}")
    print(f"  ✅ 执行时间：{result.duration:.3f}s")

    print("\n  ✅ 交响乐协议演示完成")


def demo_22_evolution_cycle():
    """Demo 22: 演化循环"""
    print_header("🔄 Demo 22: 演化循环")

    # 生成大规模数据
    state = LargeScaleFactory.full_system_state()

    print(f"  ✅ Agents: {len(state['agents'])}")
    print(f"  ✅ Tasks: {len(state['tasks'])}")
    print(f"  ✅ Memories: {len(state['memories'])}")
    print(f"  ✅ Economy Transactions: {len(state['economy'].transactions)}")

    print("\n  ✅ 演化循环演示完成")


def demo_23_chaos_resilience():
    """Demo 23: 混沌韧性"""
    print_header("🌪️ Demo 23: 混沌韧性")

    class MockSystem:
        healthy = True

        def health_check(self):
            return "healthy" if self.healthy else "failed"

    system = MockSystem()
    scenario = ChaosScenario("ResilienceTest")
    scenario.add_injector(CPUOverloadInjector())
    scenario.add_validator(ResilienceValidator(system, "TestValidator"))

    scenario.run()
    summary = scenario.get_summary()

    print(f"  ✅ 场景：{summary['scenario_name']}")
    print(f"  ✅ 测试数：{summary['total_tests']}")
    print(f"  ✅ 平均韧性评分：{summary['average_resilience_score']:.1f}")

    print("\n  ✅ 混沌韧性演示完成")


def main():
    print_header("🚀 SharedBrain B-OS 高级功能演示")

    demo_20_multi_agent()
    demo_21_symphony_protocol()
    demo_22_evolution_cycle()
    demo_23_chaos_resilience()

    print_header("✅ 所有高级功能演示完成")

    print("""
下一步:
  1. 运行 docs/archive/legacy_20260428/demos/04-integration/ - 集成测试 Demo
  2. 运行 docs/archive/legacy_20260428/demos/05-benchmark/ - 性能基准 Demo
  3. 运行 ./RUN_ALL.sh --all - 运行所有 Demo
""")


if __name__ == "__main__":
    main()
