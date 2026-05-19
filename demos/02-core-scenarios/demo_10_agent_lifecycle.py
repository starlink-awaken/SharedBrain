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
# Demo 10 Agent Lifecycle ≡ Agent
# 内涵 ≝ {Demo, 10, Agent, Lifecycle}
# 外延 ≝ {e | e ∈ Demos ∧ implements(e, Demo10AgentLifecycle)}
# 功能 ⊢ {Demo_10, 10_Agent, Agent_Init}
# =============================================================================

"""
Demo 10: Agent 生命周期演示

描述：演示 Agent 的完整生命周期（创建→注册→执行→监控→注销）
运行时间：5 分钟
前置条件：已完成快速开始 Demo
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


def print_header(text: str):
    print("\n" + "=" * 60)
    print(f"  {text}")
    print("=" * 60)


def print_step(step: int, text: str):
    print(f"\n[步骤 {step}] {text}")


def main():
    print_header("🤖 Agent 生命周期演示")

    from tests.fixtures import AgentCardFactory, EconomyFactory, ImmunityFactory

    # 步骤 1: Agent 创建
    print_step(1, "Agent 创建")

    agent = AgentCardFactory.create(
        agent_id="lifecycle-agent-001",
        persona="Lifecycle Demo Agent",
        capabilities=["task.execute", "lifecycle.demo"],
        max_concurrency=3,
    )

    print(f"  ✅ Agent ID: {agent.agent_id}")
    print(f"  ✅ 实例 ID: {agent.agent_instance_id}")
    print(f"  ✅ 人格：{agent.persona}")
    print(f"  ✅ 能力：{agent.capabilities}")
    print(f"  ✅ 最大并发：{agent.max_concurrency}")

    # 步骤 2: Agent 注册
    print_step(2, "Agent 注册")

    registration = {
        "agent_id": agent.agent_id,
        "instance_id": agent.agent_instance_id,
        "registered_at": time.time(),
        "status": "registered",
        "capabilities": agent.capabilities,
    }

    print(f"  ✅ 注册时间：{registration['registered_at']}")
    print(f"  ✅ 状态：{registration['status']}")

    # 步骤 3: Agent 执行
    print_step(3, "Agent 执行")

    execution_log = []

    # 模拟 3 个任务执行
    for i in range(3):
        task_start = time.time()

        # 模拟执行
        time.sleep(0.1)

        execution_log.append({
            "task_id": f"task-{i}",
            "start": task_start,
            "end": time.time(),
            "status": "completed",
        })

        print(f"  ✅ 任务 {i}: 完成 ({execution_log[-1]['end'] - execution_log[-1]['start']:.3f}s)")

    # 步骤 4: Agent 监控
    print_step(4, "Agent 监控")

    # 经济监控
    economy = EconomyFactory.create(initial_balance=10000.0)

    # 模拟收入
    for i, task in enumerate(execution_log):
        economy.transactions.append({
            "type": "credit",
            "amount": 10.0,
            "agent_id": agent.agent_id,
            "memo": f"Task {i} reward",
            "timestamp": task["end"],
        })

    total_earnings = sum(t["amount"] for t in economy.transactions)
    print(f"  ✅ 总收入：{total_earnings} EU")

    # 免疫监控
    immunity = ImmunityFactory.clean_agent()
    print(f"  ✅ 免疫评分：{immunity.violation_score} (健康)")
    print(f"  ✅ 威胁数量：{len(immunity.threats)}")

    # 性能监控
    total_tasks = len(execution_log)
    total_time = execution_log[-1]["end"] - execution_log[0]["start"]
    avg_time = total_time / total_tasks

    print(f"  ✅ 总任务数：{total_tasks}")
    print(f"  ✅ 总时间：{total_time:.3f}s")
    print(f"  ✅ 平均时间：{avg_time:.3f}s/任务")
    print(f"  ✅ 吞吐量：{total_tasks/total_time:.1f} 任务/秒")

    # 步骤 5: Agent 注销
    print_step(5, "Agent 注销")

    deregistration = {
        "agent_id": agent.agent_id,
        "deregistered_at": time.time(),
        "status": "deregistered",
        "final_stats": {
            "total_tasks": total_tasks,
            "total_earnings": total_earnings,
            "total_time": total_time,
        },
    }

    print(f"  ✅ 注销时间：{deregistration['deregistered_at']}")
    print(f"  ✅ 最终状态：{deregistration['status']}")

    # 总结
    print_header("✅ Agent 生命周期演示完成")

    print(f"""
Agent 生命周期摘要:
  - Agent ID: {agent.agent_id}
  - 实例 ID: {agent.agent_instance_id}
  - 执行任务：{total_tasks} 个
  - 总收入：{total_earnings} EU
  - 总时间：{total_time:.3f}s
  - 吞吐量：{total_tasks/total_time:.1f} 任务/秒
  - 免疫评分：{immunity.violation_score} (健康)

下一步:
  1. 运行 demo_11_task_execution.py - 任务执行流程
  2. 运行 demo_12_economy_metabolism.py - 经济代谢系统
  3. 运行 ./RUN_ALL.sh --level 2 - 运行所有核心场景
""")


if __name__ == "__main__":
    main()
