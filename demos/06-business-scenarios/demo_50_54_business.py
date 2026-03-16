#!/usr/bin/env python3
"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: demos/AGENTS.md
Layer: L3
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Demo 50 54 Business ≡ Module
# 内涵 ≝ {Demo, 50, 54, Business}
# 外延 ≝ {e | e ∈ Demos ∧ implements(e, Demo5054Business)}
# 功能 ⊢ {Demo_50, 50_54, 54_Init}
# =============================================================================

"""
Demo 50-54: 业务场景演示合集

描述：演示真实业务场景（开发工作流/CI-CD/团队协作/项目管理/知识管理）
运行时间：30 分钟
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

from tests.fixtures import AgentCardFactory, TaskRequestFactory


def print_header(text: str):
    print("\n" + "=" * 60)
    print(f"  {text}")
    print("=" * 60)


def print_step(step: int, text: str):
    print(f"\n[步骤 {step}] {text}")


def demo_50_dev_workflow():
    """Demo 50: 开发工作流"""
    print_header("💻 Demo 50: 开发工作流")

    # 阶段 1: 需求分析
    print_step(1, "需求分析")

    requirement_agent = AgentCardFactory.create(
        persona="Requirement Analyst",
        capabilities=["requirement.analysis", "task.breakdown"],
    )
    print(f"  ✅ 需求分析师：{requirement_agent.agent_id}")

    # 阶段 2: 任务拆解
    print_step(2, "任务拆解")

    tasks = []
    for i in range(5):
        task = TaskRequestFactory.create(
            required_capabilities=["code.develop"],
            priority=1 if i < 2 else 2,
        )
        tasks.append(task)
        print(f"  ✅ 任务 {i+1}: {task.task_id}")

    # 阶段 3: 代码开发
    print_step(3, "代码开发")

    dev_agent = AgentCardFactory.create(
        persona="Developer",
        capabilities=["code.develop", "code.review"],
    )
    print(f"  ✅ 开发者：{dev_agent.agent_id}")

    for i, _task in enumerate(tasks[:3]):
        print(f"  ✅ 开发任务 {i+1}: 完成")

    # 阶段 4: 测试验证
    print_step(4, "测试验证")

    test_agent = AgentCardFactory.create(
        persona="Test Engineer",
        capabilities=["test.execute", "bug.report"],
    )
    print(f"  ✅ 测试工程师：{test_agent.agent_id}")

    for i in range(3):
        print(f"  ✅ 测试用例 {i+1}: 通过")

    # 阶段 5: 部署上线
    print_step(5, "部署上线")

    ops_agent = AgentCardFactory.create(
        persona="DevOps Engineer",
        capabilities=["deploy.execute", "monitor.setup"],
    )
    print(f"  ✅ 运维工程师：{ops_agent.agent_id}")
    print("  ✅ 部署状态：成功")

    print("\n  ✅ 开发工作流完成")


def demo_51_ci_cd_pipeline():
    """Demo 51: CI/CD 流水线"""
    print_header("🔄 Demo 51: CI/CD 流水线")

    # 阶段 1: 代码提交
    print_step(1, "代码提交")

    commits = [
        {"hash": "abc123", "author": "dev-001", "message": "feat: add new feature"},
        {"hash": "def456", "author": "dev-002", "message": "fix: bug fix"},
        {"hash": "ghi789", "author": "dev-001", "message": "refactor: code cleanup"},
    ]

    for commit in commits:
        print(f"  ✅ Commit {commit['hash']}: {commit['message']}")

    # 阶段 2: 自动测试
    print_step(2, "自动测试")

    test_results = {
        "unit_tests": {"total": 100, "passed": 100, "failed": 0},
        "integration_tests": {"total": 50, "passed": 50, "failed": 0},
        "e2e_tests": {"total": 20, "passed": 20, "failed": 0},
    }

    for test_type, result in test_results.items():
        status = "✅" if result["failed"] == 0 else "❌"
        print(f"  {status} {test_type}: {result['passed']}/{result['total']}")

    # 阶段 3: 代码审查
    print_step(3, "代码审查")

    review_result = {
        "reviewer": "senior-dev-001",
        "status": "approved",
        "comments": 2,
        "issues": 0,
    }

    print(f"  ✅ 审查人：{review_result['reviewer']}")
    print(f"  ✅ 状态：{review_result['status']}")
    print(f"  ✅ 评论：{review_result['comments']}")

    # 阶段 4: 自动部署
    print_step(4, "自动部署")

    deploy_result = {
        "environment": "production",
        "status": "success",
        "duration": "2m 30s",
        "rollback_available": True,
    }

    print(f"  ✅ 环境：{deploy_result['environment']}")
    print(f"  ✅ 状态：{deploy_result['status']}")
    print(f"  ✅ 耗时：{deploy_result['duration']}")

    print("\n  ✅ CI/CD 流水线完成")


def demo_52_team_collab():
    """Demo 52: 团队协作"""
    print_header("👥 Demo 52: 团队协作")

    # 创建团队角色
    print_step(1, "团队组建")

    team_roles = {
        "product_manager": AgentCardFactory.create(persona="Product Manager"),
        "tech_lead": AgentCardFactory.create(persona="Tech Lead"),
        "developer_1": AgentCardFactory.create(persona="Developer"),
        "developer_2": AgentCardFactory.create(persona="Developer"),
        "tester": AgentCardFactory.create(persona="Test Engineer"),
        "devops": AgentCardFactory.create(persona="DevOps Engineer"),
    }

    for role, agent in team_roles.items():
        print(f"  ✅ {role}: {agent.agent_id}")

    # 任务分配
    print_step(2, "任务分配")

    assignments = [
        {"task": "需求文档", "assignee": "product_manager"},
        {"task": "架构设计", "assignee": "tech_lead"},
        {"task": "功能开发 A", "assignee": "developer_1"},
        {"task": "功能开发 B", "assignee": "developer_2"},
        {"task": "测试用例", "assignee": "tester"},
        {"task": "部署脚本", "assignee": "devops"},
    ]

    for assignment in assignments:
        print(f"  ✅ {assignment['task']} → {assignment['assignee']}")

    # 协同工作
    print_step(3, "协同工作")

    print("  ✅ 每日站会：完成")
    print("  ✅ 代码审查：完成")
    print("  ✅ 知识分享：完成")
    print("  ✅ 问题解决：完成")

    print("\n  ✅ 团队协作完成")


def demo_53_project_mgmt():
    """Demo 53: 项目管理"""
    print_header("📊 Demo 53: 项目管理")

    # 项目创建
    print_step(1, "项目创建")

    project = {
        "id": "proj-2026-001",
        "name": "SharedBrain Demo System",
        "start_date": "2026-03-01",
        "end_date": "2026-03-31",
        "status": "in_progress",
    }

    print(f"  ✅ 项目 ID: {project['id']}")
    print(f"  ✅ 项目名称：{project['name']}")
    print(f"  ✅ 状态：{project['status']}")

    # 任务追踪
    print_step(2, "任务追踪")

    tasks_status = {
        "todo": 5,
        "in_progress": 10,
        "review": 3,
        "done": 32,
    }

    total = sum(tasks_status.values())

    for status, count in tasks_status.items():
        percent = count / total * 100
        bar = "█" * int(percent / 5) + "░" * (20 - int(percent / 5))
        print(f"  {status:12}: {bar} {count} ({percent:.0f}%)")

    # 进度报告
    print_step(3, "进度报告")

    completion_rate = tasks_status["done"] / total * 100

    print(f"  ✅ 总任务数：{total}")
    print(f"  ✅ 完成率：{completion_rate:.1f}%")
    print(f"  ✅ 预计完成：{project['end_date']}")

    print("\n  ✅ 项目管理完成")


def demo_54_knowledge_mgmt():
    """Demo 54: 知识管理"""
    print_header("📚 Demo 54: 知识管理")

    # 知识采集
    print_step(1, "知识采集")

    knowledge_sources = [
        {"type": "文档", "count": 50},
        {"type": "代码", "count": 100},
        {"type": "案例", "count": 25},
        {"type": "最佳实践", "count": 15},
    ]

    for source in knowledge_sources:
        print(f"  ✅ {source['type']}: {source['count']} 篇")

    # 知识整理
    print_step(2, "知识整理")

    categories = {
        "技术文档": 40,
        "业务流程": 30,
        "最佳实践": 25,
        "故障排查": 20,
        "培训资料": 15,
    }

    for category, count in categories.items():
        print(f"  ✅ {category}: {count} 篇")

    # 知识分享
    print_step(3, "知识分享")

    print("  ✅ 内部培训：5 次")
    print("  ✅ 技术分享：10 次")
    print("  ✅ 文档更新：50 篇")

    # 知识复用
    print_step(4, "知识复用")

    print("  ✅ 代码复用：80 次")
    print("  ✅ 文档引用：120 次")
    print("  ✅ 案例参考：60 次")

    print("\n  ✅ 知识管理完成")


def main():
    print_header("🏢 SharedBrain B-OS 业务场景演示")

    demo_50_dev_workflow()
    demo_51_ci_cd_pipeline()
    demo_52_team_collab()
    demo_53_project_mgmt()
    demo_54_knowledge_mgmt()

    print_header("✅ 所有业务场景演示完成")

    print("""
下一步:
  1. 运行 demos/07-industry-solutions/ - 行业解决方案
  2. 运行 demos/08-troubleshooting/ - 故障排查案例
  3. 运行 ./RUN_ALL.sh --level 6 - 运行所有业务场景
""")


if __name__ == "__main__":
    main()
