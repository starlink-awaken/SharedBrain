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
# Demo 110 114 Research ≡ Module
# 内涵 ≝ {Demo, 110, 114, Research}
# 外延 ≝ {e | e ∈ Demos ∧ implements(e, Demo110114Research)}
# 功能 ⊢ {Demo_110, 110_114, 114_Init}
# =============================================================================

"""
Demo 110-114: 研究机构解决方案演示

描述：演示研究机构应用场景（实验室管理/论文发表/科研协作/资金申请/知识转化）
运行时间：25 分钟
前置条件：已完成创业公司解决方案 Demo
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


def demo_110_lab_management():
    """Demo 110: 实验室管理"""
    print_header("🔬 Demo 110: 实验室管理")

    # 实验室资源
    print_step(1, "实验室资源")

    lab_agent = AgentCardFactory.create(
        persona="Lab Manager",
        capabilities=["lab.management", "resource.allocation"]
    )

    print(f"  ✅ 实验室管理员：{lab_agent.agent_id}")

    resources = {
        "仪器设备": 50,
        "实验试剂": 1000,
        "计算资源": "500 CPU 核心",
        "存储空间": "100TB",
    }

    for resource, quantity in resources.items():
        print(f"  ✅ {resource}: {quantity}")

    # 实验排期
    print_step(2, "实验排期")

    print("  ✅ 在研项目：20+")
    print("  ✅ 实验排期：自动")
    print("  ✅ 设备预约：在线")
    print("  ✅ 使用率：85%")

    # 安全管理
    print_step(3, "安全管理")

    print("  ✅ 安全培训：100%")
    print("  ✅ 危险品管理：严格")
    print("  ✅ 应急预案：完善")
    print("  ✅ 安全检查：每周")

    # 数据管理
    print_step(4, "数据管理")

    print("  ✅ 实验记录：电子化")
    print("  ✅ 数据备份：自动")
    print("  ✅ 版本控制：Git")
    print("  ✅ 数据共享：受控")

    print("\n  ✅ 实验室管理完成")


def demo_111_paper_publishing():
    """Demo 111: 论文发表"""
    print_header("📝 Demo 111: 论文发表")

    # 研究规划
    print_step(1, "研究规划")

    research_agent = AgentCardFactory.create(
        persona="Research Director",
        capabilities=["research.planning", "paper.writing"]
    )

    print(f"  ✅ 研究主管：{research_agent.agent_id}")

    publications = {
        "Nature/Science": 2,
        "顶级会议": 10,
        "SCI 期刊": 25,
        "预印本": 15,
    }

    for venue, count in publications.items():
        print(f"  ✅ {venue}: {count}篇/年")

    # 写作流程
    print_step(2, "写作流程")

    print("  ✅ 初稿撰写：4 周")
    print("  ✅ 内部审查：2 周")
    print("  ✅ 修改完善：4 周")
    print("  ✅ 投稿提交：1 周")

    # 同行评审
    print_step(3, "同行评审")

    print("  ✅ 审稿周期：8-12 周")
    print("  ✅ 回复意见：2 周")
    print("  ✅ 接收率：30%")
    print("  ✅ 申诉机制：支持")

    # 影响力追踪
    print_step(4, "影响力追踪")

    print("  ✅ 引用次数：自动追踪")
    print("  ✅ 下载统计：实时")
    print("  ✅ 媒体报道：监控")
    print("  ✅ 学术影响：评估")

    print("\n  ✅ 论文发表完成")


def demo_112_research_collaboration():
    """Demo 112: 科研协作"""
    print_header("🤝 Demo 112: 科研协作")

    # 协作网络
    print_step(1, "协作网络")

    collab_agent = AgentCardFactory.create(
        persona="Collaboration Coordinator",
        capabilities=["collaboration.management", "partnership.building"]
    )

    print(f"  ✅ 协作协调员：{collab_agent.agent_id}")

    partners = {
        "国内高校": 20,
        "国际高校": 15,
        "研究机构": 10,
        "企业伙伴": 25,
    }

    for partner, count in partners.items():
        print(f"  ✅ {partner}: {count}家")

    # 联合项目
    print_step(2, "联合项目")

    print("  ✅ 国家级项目：10")
    print("  ✅ 国际合作：5")
    print("  ✅ 产学研合作：20")
    print("  ✅ 总经费：$50M+")

    # 人员交流
    print_step(3, "人员交流")

    print("  ✅ 访问学者：30 人/年")
    print("  ✅ 联合培养：50 人")
    print("  ✅ 学术会议：100 场")
    print("  ✅ 研讨会：50 场")

    # 知识共享
    print_step(4, "知识共享")

    print("  ✅ 开放获取：支持")
    print("  ✅ 数据共享：FAIR 原则")
    print("  ✅ 代码开源：GitHub")
    print("  ✅ 专利共享：许可")

    print("\n  ✅ 科研协作完成")


def demo_113_grant_application():
    """Demo 113: 科研资金申请"""
    print_header("💵 Demo 113: 科研资金申请")

    # 资金规划
    print_step(1, "资金规划")

    grant_agent = AgentCardFactory.create(
        persona="Grant Manager",
        capabilities=["grant.writing", "budget.management"]
    )

    print(f"  ✅ 资金主管：{grant_agent.agent_id}")

    funding_sources = {
        "国家自然科学基金": "$5M",
        "科技部重点研发": "$10M",
        "国际合作项目": "$3M",
        "企业合作": "$7M",
        "慈善基金": "$2M",
    }

    for source, amount in funding_sources.items():
        print(f"  ✅ {source}: {amount}")

    # 申请流程
    print_step(2, "申请流程")

    print("  ✅ 项目征集：监控")
    print("  ✅ 申请书撰写：4 周")
    print("  ✅ 预算编制：2 周")
    print("  ✅ 提交审核：1 周")

    # 评审管理
    print_step(3, "评审管理")

    print("  ✅ 初审通过率：60%")
    print("  ✅ 答辩准备：2 周")
    print("  ✅ 最终获批：30%")
    print("  ✅ 平均资助：$500K")

    # 经费管理
    print_step(4, "经费管理")

    print("  ✅ 专款专用：严格")
    print("  ✅ 预算执行：95%+")
    print("  ✅ 审计合规：100%")
    print("  ✅ 年度报告：按时")

    print("\n  ✅ 科研资金申请完成")


def demo_114_knowledge_transfer():
    """Demo 114: 知识转化"""
    print_header("💡 Demo 114: 知识转化")

    # 技术评估
    print_step(1, "技术评估")

    tto_agent = AgentCardFactory.create(
        persona="TTO Manager",
        capabilities=["tech.transfer", "ip.management"]
    )

    print(f"  ✅ 技术转移官：{tto_agent.agent_id}")

    inventions = {
        "发明专利": 100,
        "实用新型": 50,
        "软件著作权": 80,
        "技术秘密": 30,
    }

    for ip_type, count in inventions.items():
        print(f"  ✅ {ip_type}: {count}项")

    # 商业化路径
    print_step(2, "商业化路径")

    print("  ✅ 技术许可：20 项/年")
    print("  ✅ 衍生公司：5 家/年")
    print("  ✅ 技术转让：10 项/年")
    print("  ✅ 许可收入：$5M/年")

    # 产业合作
    print_step(3, "产业合作")

    print("  ✅ 企业对接：50 家")
    print("  ✅ 联合研发：30 项")
    print("  ✅ 技术咨询：100 次")
    print("  ✅ 培训服务：50 场")

    # 社会影响
    print_step(4, "社会影响")

    print("  ✅ 技术转化：$50M+")
    print("  ✅ 就业创造：500+")
    print("  ✅ 产业升级：推动")
    print("  ✅ 社会效益：显著")

    print("\n  ✅ 知识转化完成")


def main():
    print_header("🎓 SharedBrain B-OS 研究机构解决方案演示")

    demo_110_lab_management()
    demo_111_paper_publishing()
    demo_112_research_collaboration()
    demo_113_grant_application()
    demo_114_knowledge_transfer()

    print_header("✅ 所有研究机构解决方案演示完成")

    print("""
下一步:
  1. 运行 docs/archive/legacy_20260428/demos/14-government-solutions/ - 政府解决方案
  2. 运行 docs/archive/legacy_20260428/demos/15-education-solutions/ - 教育解决方案
  3. 运行 ./RUN_ALL.sh --level 13 - 运行所有研究机构方案
""")


if __name__ == "__main__":
    main()
