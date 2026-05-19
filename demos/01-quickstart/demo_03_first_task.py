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
# Demo 03 First Task ≡ Module
# 内涵 ≝ {Demo, 03, First, Task}
# 外延 ≝ {e | e ∈ Demos ∧ implements(e, Demo03FirstTask)}
# 功能 ⊢ {Demo_03, 03_First, First_Init}
# =============================================================================

"""
Demo 03: 第一个任务执行演示

描述：演示 SharedBrain B-OS 的完整任务执行流程
运行时间：3 分钟
前置条件：已完成系统启动和 CLI 配置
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
    print_header("📋 SharedBrain B-OS 第一个任务执行演示")

    # 步骤 1: 创建任务
    print_step(1, "创建任务")

    from tests.fixtures import AgentCardFactory, TaskRequestFactory

    # 创建 Agent
    agent = AgentCardFactory.create(
        agent_id="demo-executor",
        persona="Task Executor",
        capabilities=["task.execute", "result.report"],
    )
    print(f"  ✅ Agent: {agent.agent_id}")
    print(f"     能力：{agent.capabilities}")

    # 创建任务
    task = TaskRequestFactory.create(
        required_capabilities=["task.execute"],
        priority=1,  # 高优先级
    )
    print(f"  ✅ Task: {task.task_id}")
    print(f"     优先级：{task.priority}")

    # 步骤 2: 任务分配
    print_step(2, "任务分配")

    # 模拟任务分配
    assignment = {
        "task_id": task.task_id,
        "agent_id": agent.agent_id,
        "assigned_at": time.time(),
        "status": "assigned",
    }
    print("  ✅ 任务已分配")
    print(f"     Task: {assignment['task_id']}")
    print(f"     Agent: {assignment['agent_id']}")

    # 步骤 3: 任务执行
    print_step(3, "任务执行")

    # 模拟执行过程
    execution_log = []

    # 阶段 1: Anchoring
    execution_log.append({"phase": "anchoring", "status": "completed", "timestamp": time.time()})
    print("  ✅ Phase 1 - Anchoring: 完成")

    # 阶段 2: Scaffolding
    execution_log.append({"phase": "scaffolding", "status": "completed", "timestamp": time.time()})
    print("  ✅ Phase 2 - Scaffolding: 完成")

    # 阶段 3: Implementation
    execution_log.append(
        {"phase": "implementation", "status": "completed", "timestamp": time.time()}
    )
    print("  ✅ Phase 3 - Implementation: 完成")

    # 阶段 4: Polishing
    execution_log.append({"phase": "polishing", "status": "completed", "timestamp": time.time()})
    print("  ✅ Phase 4 - Polishing: 完成")

    # 步骤 4: 经济代谢
    print_step(4, "经济代谢")

    from tests.fixtures import EconomyFactory

    # 创建经济账户
    economy = EconomyFactory.create(initial_balance=100000.0)

    # 扣除执行费用
    economy.transactions.append(
        {
            "type": "debit",
            "amount": -1.0,
            "agent_id": agent.agent_id,
            "operation": "TASK_EXECUTION",
            "timestamp": time.time(),
        }
    )

    # 奖励完成 Nectar
    economy.transactions.append(
        {
            "type": "credit",
            "amount": 100.0,
            "agent_id": agent.agent_id,
            "memo": "Task completion reward",
            "timestamp": time.time(),
        }
    )

    final_balance = economy.initial_balance + sum(t["amount"] for t in economy.transactions)
    print(f"  ✅ 初始余额：{economy.initial_balance} EU")
    print("  ✅ 执行费用：-1.0 EU")
    print("  ✅ 完成奖励：+100.0 EU")
    print(f"  ✅ 最终余额：{final_balance} EU")

    # 步骤 5: 记忆记录
    print_step(5, "记忆记录")

    from tests.fixtures import MemoryFactory

    # 记录到情景记忆 (使用 create 方法)
    episodic = MemoryFactory.create(layer="private")
    episodic.entries = {
        "task_id": task.task_id,
        "agent_id": agent.agent_id,
        "result": "success",
        "phases": len(execution_log),
    }
    print(f"  ✅ 情景记忆：{episodic.layer} 层")

    # 记录到私有记忆
    private = MemoryFactory.create(layer="private")
    private.entries = {
        "agent_id": agent.agent_id,
        "earnings": 99.0,  # 100 - 1
        "completed_tasks": 1,
    }
    print(f"  ✅ 私有记忆：{private.layer} 层")

    # 步骤 6: 免疫扫描
    print_step(6, "免疫扫描")

    from tests.fixtures import ImmunityFactory

    # 扫描执行过程
    immunity = ImmunityFactory.clean_agent()
    print(f"  ✅ 免疫评分：{immunity.violation_score} (越低越好)")
    print(f"  ✅ 威胁数量：{len(immunity.threats)}")

    # 总结
    print_header("✅ 任务执行演示完成")

    print(
        f"""
任务执行摘要:
  - Task ID: {task.task_id}
  - Agent ID: {agent.agent_id}
  - 执行阶段：4/4 完成
  - 经济代谢：+99 EU
  - 记忆记录：2 层
  - 免疫评分：0 (健康)

下一步:
  1. 查看 docs/archive/legacy_20260428/demos/02-core-scenarios/ - 核心场景
  2. 运行 docs/archive/legacy_20260428/demos/RUN_ALL.sh - 运行所有 Demo
  3. 查看 docs/archive/legacy_20260428/demos/README.md - 完整文档
"""
    )


if __name__ == "__main__":
    main()
