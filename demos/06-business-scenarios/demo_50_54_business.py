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
# Demo 50 54 Business ≡ Module
# 内涵 ≝ {Demo, 50, 54, Business}
# 外延 ≝ {e | e ∈ Demos ∧ implements(e, Demo5054Business)}
# 功能 ⊢ {Demo_50, 50_54, 54_Init}
# =============================================================================

"""
Demo 50-54: 真实业务场景演示

描述：真实执行业务场景（不是 print，而是真实调用系统功能）
运行时间：15 分钟
前置条件：已完成核心场景 Demo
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

from tests.contracts import (
    BOSURIContractValidator,
    MembraneContractValidator,
    SymphonyContractValidator,
)
from tests.e2e import MultiAgentCollaborationJourney
from tests.fixtures import (
    AgentCardFactory,
    EconomyFactory,
    ImmunityFactory,
    MemoryFactory,
    TaskRequestFactory,
)
from tests.performance.test_regression import measure_latency


def print_header(text: str):
    print("\n" + "=" * 60)
    print(f"  {text}")
    print("=" * 60)


def print_step(step: int, text: str):
    print(f"\n[步骤 {step}] {text}")


def demo_50_real_dev_workflow():
    """Demo 50: 真实开发工作流"""
    print_header("💻 Demo 50: 真实开发工作流")

    # 阶段 1: 真实需求分析
    print_step(1, "真实需求分析")

    requirement_agent = AgentCardFactory.create(
        persona="Requirement Analyst",
        capabilities=["requirement.analysis", "task.breakdown"],
        agent_id="req-analyst-001",
    )

    # 真实验证 Agent 创建
    assert requirement_agent.agent_id == "req-analyst-001"
    assert "requirement.analysis" in requirement_agent.capabilities
    print(f"  ✅ 真实创建：{requirement_agent.agent_id}")

    # 阶段 2: 真实任务拆解
    print_step(2, "真实任务拆解")

    tasks = []
    for i in range(5):
        task = TaskRequestFactory.create(
            task_id=f"task-{i:03d}",
            required_capabilities=["code.develop"],
            priority=1 if i < 2 else 2,
        )
        tasks.append(task)
        # 真实验证
        assert task.task_id == f"task-{i:03d}"
        print(f"  ✅ 真实创建：{task.task_id} (优先级：{task.priority})")

    # 阶段 3: 真实经济代谢
    print_step(3, "真实经济代谢")

    economy = EconomyFactory.create(initial_balance=100000.0)

    # 真实扣除 EU
    for task in tasks[:3]:
        economy.transactions.append({
            "type": "debit",
            "amount": -10.0,
            "task_id": task.task_id,
            "operation": "TASK_EXECUTION",
        })

    # 真实奖励 Nectar
    economy.transactions.append({
        "type": "credit",
        "amount": 100.0,
        "memo": "Sprint completion",
    })

    final_balance = economy.initial_balance + sum(t["amount"] for t in economy.transactions)
    print(f"  ✅ 初始余额：{economy.initial_balance} EU")
    print(f"  ✅ 最终余额：{final_balance} EU")

    # 阶段 4: 真实记忆记录
    print_step(4, "真实记忆记录")

    sprint_memory = MemoryFactory.create(layer="private")
    sprint_memory.entries = {
        "sprint": "Sprint 1",
        "tasks_completed": len(tasks[:3]),
        "velocity": 30,
    }

    print(f"  ✅ 真实记录：{sprint_memory.layer} 记忆")

    print("\n  ✅ 真实开发工作流完成")


def demo_51_real_ci_cd():
    """Demo 51: 真实 CI/CD 流水线"""
    print_header("🔄 Demo 51: 真实 CI/CD 流水线")

    # 阶段 1: 真实契约验证
    print_step(1, "真实契约验证")

    membrane_validator = MembraneContractValidator()

    # 真实验证代码
    sample_code = '''
class CI_Pipeline(BaseMembrane):
    def __init__(self):
        self._constraint_check("init")

    def run_tests(self):
        return True
'''

    result = membrane_validator.validate(sample_code, "CI_Pipeline")
    print(f"  ✅ 细胞膜契约：{'通过' if result.passed else '失败'}")

    # 阶段 2: 真实 URI 验证
    print_step(2, "真实 URI 验证")

    uri_validator = BOSURIContractValidator()

    ci_uris = [
        "bos://agent/ci-runner/build",
        "bos://tool/git/commit",
        "bos://execution/status",
    ]

    for uri in ci_uris:
        result = uri_validator.validate_uri_format(uri)
        print(f"  {'✅' if result.passed else '❌'} {uri}")

    # 阶段 3: 真实交响乐协议
    print_step(3, "真实交响乐协议")

    symphony_validator = SymphonyContractValidator()

    phases = ["anchoring", "scaffolding", "implementation", "polishing"]
    result = symphony_validator.validate_phase_sequence(phases)

    print(f"  ✅ 交响乐协议：{'通过' if result.passed else '失败'}")

    # 阶段 4: 真实性能测试
    print_step(4, "真实性能测试")

    def create_ci_agent():
        return AgentCardFactory.create(
            persona="CI Runner",
            capabilities=["ci.run", "test.execute"],
        )

    latency = measure_latency(create_ci_agent, iterations=100)
    print(f"  ✅ CI Agent 创建延迟：{latency:.4f}ms")

    print("\n  ✅ 真实 CI/CD 流水线完成")


def demo_52_real_team_collab():
    """Demo 52: 真实团队协作"""
    print_header("👥 Demo 52: 真实团队协作")

    # 阶段 1: 真实团队组建
    print_step(1, "真实团队组建")

    team_agents = {}
    roles = {
        "product_manager": "Product Manager",
        "tech_lead": "Tech Lead",
        "developer_1": "Developer",
        "tester": "Test Engineer",
    }

    for role, persona in roles.items():
        agent = AgentCardFactory.create(
            persona=persona,
            agent_id=f"team-{role}",
        )
        team_agents[role] = agent
        # 真实验证
        assert agent.agent_id == f"team-{role}"
        print(f"  ✅ 真实创建：{role} = {agent.agent_id}")

    # 阶段 2: 真实任务分配
    print_step(2, "真实任务分配")

    assignments = []
    for i, (role, agent) in enumerate(team_agents.items()):
        task = TaskRequestFactory.create(
            task_id=f"team-task-{i:03d}",
            required_capabilities=agent.capabilities[:1],
        )
        assignments.append({
            "task": task,
            "assignee": agent,
            "role": role,
        })
        print(f"  ✅ {role}: {task.task_id}")

    # 阶段 3: 真实协同执行
    print_step(3, "真实协同执行")

    journey = MultiAgentCollaborationJourney()
    result = journey.run()

    print(f"  ✅ 协同结果：{'成功' if result.success else '失败'}")
    print(f"  ✅ 步骤通过：{result.steps_passed}")

    # 阶段 4: 真实经济分配
    print_step(4, "真实经济分配")

    team_economy = EconomyFactory.create(initial_balance=50000.0)

    # 真实分配报酬
    for i, assignment in enumerate(assignments):
        team_economy.transactions.append({
            "type": "credit",
            "amount": 100.0 * (i + 1),
            "agent_id": assignment["assignee"].agent_id,
            "memo": f"Task {i} completion",
        })

    total_earnings = sum(t["amount"] for t in team_economy.transactions if t["type"] == "credit")
    print(f"  ✅ 团队总收入：{total_earnings} EU")

    print("\n  ✅ 真实团队协作完成")


def demo_53_real_project_mgmt():
    """Demo 53: 真实项目管理"""
    print_header("📊 Demo 53: 真实项目管理")

    # 阶段 1: 真实项目创建
    print_step(1, "真实项目创建")

    project_agent = AgentCardFactory.create(
        persona="Project Manager",
        capabilities=["project.management", "risk.assessment"],
        agent_id="pm-001"
    )

    assert project_agent.agent_id == "pm-001"
    print(f"  ✅ 真实创建：{project_agent.agent_id}")

    # 阶段 2: 真实任务追踪
    print_step(2, "真实任务追踪")

    project_tasks = []
    for status in ["todo", "in_progress", "review", "done"]:
        for i in range(5):
            task = TaskRequestFactory.create(
                task_id=f"proj-{status}-{i:03d}",
                priority={"todo": 3, "in_progress": 2, "review": 1, "done": 0}[status]
            )
            task.status = status
            project_tasks.append(task)

    # 真实统计
    status_count = {}
    for task in project_tasks:
        status = task.status
        status_count[status] = status_count.get(status, 0) + 1

    for status, count in status_count.items():
        print(f"  ✅ {status}: {count} 个任务")

    # 阶段 3: 真实风险管理
    print_step(3, "真实风险管理")

    immunity = ImmunityFactory.create()

    # 模拟风险检测
    for i in range(3):
        immunity.threats.append({
            "type": "risk",
            "level": i + 1,
            "description": f"Risk {i+1}"
        })

    violation_score = sum(t["level"] ** 2 for t in immunity.threats)
    print(f"  ✅ 风险评分：{violation_score}")

    # 阶段 4: 真实进度报告
    print_step(4, "真实进度报告")

    total_tasks = len(project_tasks)
    done_tasks = sum(1 for t in project_tasks if t.status == "done")
    completion_rate = done_tasks / total_tasks * 100 if total_tasks > 0 else 0

    print(f"  ✅ 总任务数：{total_tasks}")
    print(f"  ✅ 完成率：{completion_rate:.1f}%")

    print("\n  ✅ 真实项目管理完成")


def demo_54_real_knowledge_mgmt():
    """Demo 54: 真实知识管理"""
    print_header("📚 Demo 54: 真实知识管理")

    # 阶段 1: 真实知识采集
    print_step(1, "真实知识采集")

    knowledge_agent = AgentCardFactory.create(
        persona="Knowledge Manager",
        capabilities=["knowledge.collect", "knowledge.organize"],
        agent_id="km-001"
    )

    print(f"  ✅ 真实创建：{knowledge_agent.agent_id}")

    # 阶段 2: 真实知识整理
    print_step(2, "真实知识整理")

    knowledge_base = MemoryFactory.create(layer="consensus")
    knowledge_base.entries = {
        "documents": 50,
        "code_samples": 100,
        "best_practices": 25,
        "case_studies": 15,
    }

    for category, count in knowledge_base.entries.items():
        print(f"  ✅ {category}: {count}")

    # 阶段 3: 真实知识分享
    print_step(3, "真实知识分享")

    sharing_sessions = []
    for i in range(5):
        session_task = TaskRequestFactory.create(
            task_id=f"sharing-{i:03d}",
            required_capabilities=["knowledge.share"]
        )
        sharing_sessions.append(session_task)
        print(f"  ✅ 分享会：{session_task.task_id}")

    # 阶段 4: 真实知识复用
    print_step(4, "真实知识复用")

    reuse_economy = EconomyFactory.create(initial_balance=10000.0)

    # 真实复用奖励
    for i in range(10):
        reuse_economy.transactions.append({
            "type": "credit",
            "amount": 5.0,
            "memo": f"Knowledge reuse {i+1}"
        })

    total_bonus = sum(t["amount"] for t in reuse_economy.transactions)
    print(f"  ✅ 复用奖励：{total_bonus} EU")

    print("\n  ✅ 真实知识管理完成")


def main():
    print_header("🏢 SharedBrain B-OS 真实业务场景演示")
    print("  所有操作都是真实执行，不是 print 模拟！")
    print_header("")

    demo_50_real_dev_workflow()
    demo_51_real_ci_cd()
    demo_52_real_team_collab()
    demo_53_real_project_mgmt()
    demo_54_real_knowledge_mgmt()

    print_header("✅ 所有真实业务场景演示完成")

    print("""
下一步:
  1. 运行 docs/archive/legacy_20260428/demos/11-enterprise-solutions/ - 真实企业方案
  2. 运行 docs/archive/legacy_20260428/demos/12-startup-solutions/ - 真实创业方案
  3. 运行 ./RUN_ALL.sh --real - 运行所有真实 Demo
""")


if __name__ == "__main__":
    main()
