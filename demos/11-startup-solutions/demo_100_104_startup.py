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
# Demo 100 104 Startup ≡ Module
# 内涵 ≝ {Demo, 100, 104, Startup}
# 外延 ≝ {e | e ∈ Demos ∧ implements(e, Demo100104Startup)}
# 功能 ⊢ {Demo_100, 100_104, 104_Init}
# =============================================================================

"""
Demo 100-104: 创业公司解决方案演示

描述：演示创业公司应用场景（MVP 开发/增长黑客/融资管理/团队扩张/退出策略）
运行时间：25 分钟
前置条件：已完成企业级解决方案 Demo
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

from tests.fixtures import AgentCardFactory


def print_header(text: str):
    print("\n" + "=" * 60)
    print(f"  {text}")
    print("=" * 60)


def print_step(step: int, text: str):
    print(f"\n[步骤 {step}] {text}")


def demo_100_mvp_development():
    """Demo 100: MVP 快速开发"""
    print_header("🚀 Demo 100: MVP 快速开发")

    # 产品定义
    print_step(1, "产品定义")

    product_agent = AgentCardFactory.create(
        persona="Product Manager",
        capabilities=["product.definition", "market.research"]
    )

    print(f"  ✅ 产品经理：{product_agent.agent_id}")
    print("  ✅ 目标用户：早期采用者")
    print("  ✅ 核心价值：快速验证假设")
    print("  ✅ MVP 范围：最小功能集")

    # 敏捷开发
    print_step(2, "敏捷开发")

    dev_agent = AgentCardFactory.create(
        persona="Full Stack Developer",
        capabilities=["fullstack.dev", "rapid.prototype"]
    )

    print(f"  ✅ 全栈开发：{dev_agent.agent_id}")
    print("  ✅ 开发周期：2 周 Sprint")
    print("  ✅ 技术栈：React + Node.js + MongoDB")
    print("  ✅ 部署：Vercel + Heroku")

    # 用户测试
    print_step(3, "用户测试")

    print("  ✅ 测试用户：100+")
    print("  ✅ 反馈收集：自动")
    print("  ✅ 迭代周期：每周")
    print("  ✅ NPS 评分：45+")

    # 数据驱动
    print_step(4, "数据驱动")

    print("  ✅ 关键指标：DAU/MAU/Retention")
    print("  ✅ A/B 测试：启用")
    print("  ✅ 转化漏斗：监控")
    print("  ✅ 用户行为：追踪")

    print("\n  ✅ MVP 快速开发完成")


def demo_101_growth_hacking():
    """Demo 101: 增长黑客策略"""
    print_header("📈 Demo 101: 增长黑客策略")

    # 增长模型
    print_step(1, "增长模型")

    growth_agent = AgentCardFactory.create(
        persona="Growth Hacker",
        capabilities=["growth.strategy", "viral.marketing"]
    )

    print(f"  ✅ 增长黑客：{growth_agent.agent_id}")
    print("  ✅ 增长模型：AARRR")
    print("  ✅ 北极星指标：周活跃用户")

    # 获客策略
    print_step(2, "获客策略")

    channels = [
        {"channel": "内容营销", "cost": "$5/用户", "volume": "1000/月"},
        {"channel": "社交媒体", "cost": "$3/用户", "volume": "2000/月"},
        {"channel": "推荐计划", "cost": "$10/用户", "volume": "500/月"},
        {"channel": "SEO", "cost": "$2/用户", "volume": "1500/月"},
    ]

    for channel in channels:
        print(f"  ✅ {channel['channel']}: {channel['volume']} (CAC: ${channel['cost']})")

    # 病毒传播
    print_step(3, "病毒传播")

    print("  ✅ 病毒系数：1.2")
    print("  ✅ 分享率：25%")
    print("  ✅ 转化率：15%")
    print("  ✅ K 因子：>1")

    # 留存优化
    print_step(4, "留存优化")

    print("  ✅ Day 1 留存：60%")
    print("  ✅ Day 7 留存：40%")
    print("  ✅ Day 30 留存：25%")
    print("  ✅ 流失预警：自动")

    print("\n  ✅ 增长黑客策略完成")


def demo_102_fundraising():
    """Demo 102: 融资管理"""
    print_header("💰 Demo 102: 融资管理")

    # 融资准备
    print_step(1, "融资准备")

    cfo_agent = AgentCardFactory.create(
        persona="CFO",
        capabilities=["finance.management", "investor.relations"]
    )

    print(f"  ✅ CFO: {cfo_agent.agent_id}")
    print("  ✅ 商业计划书：完成")
    print("  ✅ 财务模型：完成")
    print("  ✅ 数据室：准备")

    # 投资人对接
    print_step(2, "投资人对接")

    rounds = {
        "Pre-Seed": {"amount": "$500K", "valuation": "$2M", "status": "完成"},
        "Seed": {"amount": "$2M", "valuation": "$8M", "status": "进行中"},
        "Series A": {"amount": "$10M", "valuation": "$40M", "status": "规划"},
    }

    for round_name, info in rounds.items():
        print(f"  ✅ {round_name}: ${info['amount']} @ ${info['valuation']} ({info['status']})")

    # 尽职调查
    print_step(3, "尽职调查")

    print("  ✅ 财务尽调：通过")
    print("  ✅ 法律尽调：通过")
    print("  ✅ 技术尽调：通过")
    print("  ✅ 业务尽调：通过")

    # 资金管理
    print_step(4, "资金管理")

    print("  ✅ 跑道：18 个月")
    print("  ✅ 月 burn rate: $100K")
    print("  ✅ 现金流：健康")
    print("  ✅ 预算控制：严格")

    print("\n  ✅ 融资管理完成")


def demo_103_team_scaling():
    """Demo 103: 团队扩张"""
    print_header("👥 Demo 103: 团队扩张")

    # 招聘计划
    print_step(1, "招聘计划")

    hr_agent = AgentCardFactory.create(
        persona="HR Director",
        capabilities=["hr.recruiting", "team.building"]
    )

    print(f"  ✅ HR 总监：{hr_agent.agent_id}")

    hiring_plan = {
        "工程": 20,
        "产品": 5,
        "设计": 5,
        "市场": 10,
        "销售": 15,
        "运营": 5,
    }

    for dept, count in hiring_plan.items():
        print(f"  ✅ {dept}: {count}人")

    # 文化建设
    print_step(2, "文化建设")

    print("  ✅ 核心价值观：明确")
    print("  ✅ 团队活动：每周")
    print("  ✅ 1:1 会议：每两周")
    print("  ✅ 全员会议：每月")

    # 绩效管理
    print_step(3, "绩效管理")

    print("  ✅ OKR 设定：季度")
    print("  ✅ 绩效评估：半年")
    print("  ✅ 晋升机制：明确")
    print("  ✅ 股权激励：覆盖 50%")

    # 远程协作
    print_step(4, "远程协作")

    print("  ✅ 混合办公：支持")
    print("  ✅ 协作工具：Slack + Notion")
    print("  ✅ 文档文化：建立")
    print("  ✅ 异步沟通：优先")

    print("\n  ✅ 团队扩张完成")


def demo_104_exit_strategy():
    """Demo 104: 退出策略"""
    print_header("🎯 Demo 104: 退出策略")

    # 退出选项
    print_step(1, "退出选项")

    advisor_agent = AgentCardFactory.create(
        persona="M&A Advisor",
        capabilities=["ma.advisory", "exit.planning"]
    )

    print(f"  ✅ M&A 顾问：{advisor_agent.agent_id}")

    exit_options = [
        {"option": "IPO", "timeline": "5 年", "probability": "30%"},
        {"option": "战略收购", "timeline": "3 年", "probability": "50%"},
        {"option": "财务收购", "timeline": "4 年", "probability": "15%"},
        {"option": "管理层回购", "timeline": "6 年", "probability": "5%"},
    ]

    for option in exit_options:
        print(f"  ✅ {option['option']}: {option['timeline']} (概率：{option['probability']})")

    # IPO 准备
    print_step(2, "IPO 准备")

    print("  ✅ 财务审计：完成")
    print("  ✅ 法律合规：完成")
    print("  ✅ 公司治理：完善")
    print("  ✅ 投行选择：进行中")

    # 收购对接
    print_step(3, "收购对接")

    print("  ✅ 潜在买家：10+")
    print("  ✅ 估值预期：$500M+")
    print("  ✅ 谈判策略：制定")
    print("  ✅ 尽调准备：完成")

    # 股东回报
    print_step(4, "股东回报")

    print("  ✅ 员工期权：行权")
    print("  ✅ 投资人回报：10x+")
    print("  ✅ 创始人回报：优化")
    print("  ✅ 税务规划：完成")

    print("\n  ✅ 退出策略完成")


def main():
    print_header("🚀 SharedBrain B-OS 创业公司解决方案演示")

    demo_100_mvp_development()
    demo_101_growth_hacking()
    demo_102_fundraising()
    demo_103_team_scaling()
    demo_104_exit_strategy()

    print_header("✅ 所有创业公司解决方案演示完成")

    print("""
下一步:
  1. 运行 docs/archive/legacy_20260428/demos/13-research-solutions/ - 研究机构解决方案
  2. 运行 docs/archive/legacy_20260428/demos/14-government-solutions/ - 政府解决方案
  3. 运行 ./RUN_ALL.sh --level 12 - 运行所有创业公司方案
""")


if __name__ == "__main__":
    main()
