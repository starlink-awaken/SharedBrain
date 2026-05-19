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
# Demo 11 14 Core Scenarios ≡ Module
# 内涵 ≝ {Demo, 11, 14, Core, Scenarios}
# 外延 ≝ {e | e ∈ Demos ∧ implements(e, Demo1114CoreScenarios)}
# 功能 ⊢ {Demo_11, 11_14, 14_Init}
# =============================================================================

"""
Demo 11-14: 核心场景演示合集

描述：演示任务执行、经济代谢、记忆系统、免疫响应
运行时间：10 分钟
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

from tests.fixtures import (
    AgentCardFactory,
    EconomyFactory,
    ImmunityFactory,
    MemoryFactory,
    TaskRequestFactory,
)


def print_header(text: str):
    print("\n" + "=" * 60)
    print(f"  {text}")
    print("=" * 60)


def print_step(step: int, text: str):
    print(f"\n[步骤 {step}] {text}")


def demo_11_task_execution():
    """Demo 11: 任务执行流程"""
    print_header("📋 Demo 11: 任务执行流程")

    task = TaskRequestFactory.create(priority=1)
    agent = AgentCardFactory.create()

    print(f"  ✅ Task: {task.task_id}")
    print(f"  ✅ Agent: {agent.agent_id}")
    print(f"  ✅ 优先级：{task.priority}")

    # 模拟执行
    phases = ["anchoring", "scaffolding", "implementation", "polishing"]
    for phase in phases:
        print(f"  ✅ Phase - {phase}: 完成")

    print("\n  ✅ 任务执行完成")


def demo_12_economy_metabolism():
    """Demo 12: 经济代谢系统"""
    print_header("💰 Demo 12: 经济代谢系统")

    economy = EconomyFactory.with_transactions(10)

    print(f"  ✅ 初始余额：{economy.initial_balance} EU")
    print(f"  ✅ 交易数量：{len(economy.transactions)}")
    print(f"  ✅ 已花费：{economy.eu_spent} EU")
    print(f"  ✅ 已赚取：{economy.nectar_earned} EU")

    # 模拟代谢
    economy.transactions.append({"type": "debit", "amount": -5.0})
    economy.transactions.append({"type": "credit", "amount": 50.0})

    balance = economy.initial_balance + sum(t.get("amount", 0) for t in economy.transactions)
    print(f"  ✅ 最终余额：{balance} EU")
    print("\n  ✅ 经济代谢完成")


def demo_13_memory_system():
    """Demo 13: 六层记忆系统"""
    print_header("🧠 Demo 13: 六层记忆系统")

    layers = ["transient", "private", "shared", "consensus", "collective"]

    for layer in layers:
        memory = MemoryFactory.create(layer=layer)
        print(f"  ✅ {layer.capitalize()} Memory: {memory.agent_id}")

    print("\n  ✅ 六层记忆系统演示完成")


def demo_14_immunity_response():
    """Demo 14: 免疫响应"""
    print_header("🛡️ Demo 14: 免疫响应")

    # 健康 Agent
    clean = ImmunityFactory.clean_agent()
    print(f"  ✅ 健康 Agent - 评分：{clean.violation_score}")

    # 可疑 Agent
    suspicious = ImmunityFactory.suspicious_agent(5)
    print(f"  ✅ 可疑 Agent - 评分：{suspicious.violation_score}")
    print(f"  ✅ 威胁数量：{len(suspicious.threats)}")

    # 免疫响应
    if suspicious.violation_score >= 25:
        print("  ⚠️ 威胁阈值触发 - 需要干预")
    else:
        print("  ✅ 威胁在可控范围内")

    print("\n  ✅ 免疫响应演示完成")


def main():
    print_header("🎯 SharedBrain B-OS 核心场景演示")

    demo_11_task_execution()
    demo_12_economy_metabolism()
    demo_13_memory_system()
    demo_14_immunity_response()

    print_header("✅ 所有核心场景演示完成")

    print("""
下一步:
  1. 运行 docs/archive/legacy_20260428/demos/03-advanced/ - 高级功能 Demo
  2. 运行 docs/archive/legacy_20260428/demos/RUN_ALL.sh --all - 运行所有 Demo
  3. 查看 docs/archive/legacy_20260428/demos/README.md - 完整文档
""")


if __name__ == "__main__":
    main()
