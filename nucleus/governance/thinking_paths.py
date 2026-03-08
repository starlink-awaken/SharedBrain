"""Thinking path library — structured approaches to analysis and decision-making.

Different problems benefit from different thinking approaches:
- FirstPrinciples: break down to fundamentals, rebuild from scratch
- Council: multi-perspective deliberation (6 Thinking Hats variant)
- RedTeam: adversarial assumption challenge
- Socratic: question-driven depth discovery
- Delphi: iterative expert consensus
- Synthesis: integrate multiple viewpoints into unified insight
- DesignThinking: empathy-driven problem solving
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class ThinkingMode(str, Enum):
    FIRST_PRINCIPLES = "first_principles"
    COUNCIL = "council"
    RED_TEAM = "red_team"
    SOCRATIC = "socratic"
    DELPHI = "delphi"
    SYNTHESIS = "synthesis"
    DESIGN_THINKING = "design_thinking"
    SYSTEMS_THINKING = "systems_thinking"


@dataclass
class ThinkingStep:
    step_id: str
    prompt: str  # The question/directive for this step
    perspective: str = ""  # e.g., "optimist", "pessimist", "data-analyst"
    output_format: str = "free_text"  # "free_text", "list", "matrix", "decision"


@dataclass
class ThinkingPath:
    mode: ThinkingMode
    name: str
    description: str
    steps: list[ThinkingStep] = field(default_factory=list)
    best_for: list[str] = field(default_factory=list)
    avoid_when: list[str] = field(default_factory=list)
    typical_duration_min: int = 30

    def get_step(self, step_id: str) -> ThinkingStep | None:
        return next((s for s in self.steps if s.step_id == step_id), None)

    def summary(self) -> str:
        return f"{self.name}: {len(self.steps)} steps — {self.description[:60]}"


class ThinkingPathLibrary:
    """Library of structured thinking paths."""

    @staticmethod
    def first_principles() -> ThinkingPath:
        return ThinkingPath(
            mode=ThinkingMode.FIRST_PRINCIPLES,
            name="First Principles Analysis",
            description="打破假设，回归本质，从基础重建答案",
            steps=[
                ThinkingStep("fp-1", "当前问题是什么？用一句话表述。"),
                ThinkingStep("fp-2", "我们对此有哪些假设？列出所有假设（尤其是'理所当然'的）。"),
                ThinkingStep("fp-3", "将问题分解到最基础的事实。哪些假设可以被验证？"),
                ThinkingStep("fp-4", "从这些基础事实出发，有哪些可能的解决路径？"),
                ThinkingStep("fp-5", "评估每条路径的可行性，选择最优解。"),
            ],
            best_for=["颠覆性创新", "打破固有思维", "成本优化", "架构重设计"],
            avoid_when=["时间紧迫", "问题已有成熟方案", "低风险日常决策"],
            typical_duration_min=45,
        )

    @staticmethod
    def council() -> ThinkingPath:
        return ThinkingPath(
            mode=ThinkingMode.COUNCIL,
            name="Council of Perspectives",
            description="多角色视角辩论，全面覆盖问题的不同侧面",
            steps=[
                ThinkingStep("c-1", "技术视角：这个方案的技术可行性、复杂度和风险如何？", "architect"),
                ThinkingStep("c-2", "产品视角：这能解决用户真实痛点吗？MVP是什么？", "product_manager"),
                ThinkingStep("c-3", "用户视角：作为最终用户，我的体验如何？", "user"),
                ThinkingStep("c-4", "风险视角：最坏情况是什么？如何缓解？", "risk_manager"),
                ThinkingStep("c-5", "创新视角：有没有更好的方案我们没想到？", "innovator"),
                ThinkingStep("c-6", "综合：整合以上视角，形成最优决策。", "synthesizer"),
            ],
            best_for=["重要架构决策", "功能优先级排序", "技术选型", "跨团队决策"],
            avoid_when=["紧急P0问题", "已有明确答案", "纯技术实现"],
            typical_duration_min=60,
        )

    @staticmethod
    def red_team() -> ThinkingPath:
        return ThinkingPath(
            mode=ThinkingMode.RED_TEAM,
            name="Red Team Challenge",
            description="以攻击者/挑战者视角挑战所有假设和方案",
            steps=[
                ThinkingStep("rt-1", "列出我们的核心假设和方案。"),
                ThinkingStep("rt-2", "作为'恶意攻击者'，如何破坏这个系统？列出攻击向量。", "attacker"),
                ThinkingStep("rt-3", "作为'悲观用户'，这个方案最可能在哪里让用户失望？", "pessimist"),
                ThinkingStep("rt-4", "作为'竞品分析师'，竞争对手会如何应对？我们的护城河是什么？", "competitor"),
                ThinkingStep("rt-5", "列出所有被挑战的假设，评估哪些需要修改方案。"),
                ThinkingStep("rt-6", "更新方案，加强薄弱环节。"),
            ],
            best_for=["安全设计评审", "风险评估", "重要发布前", "架构设计终稿"],
            avoid_when=["头脑风暴早期", "团队信心不足时"],
            typical_duration_min=40,
        )

    @staticmethod
    def socratic() -> ThinkingPath:
        return ThinkingPath(
            mode=ThinkingMode.SOCRATIC,
            name="Socratic Method",
            description="通过连续追问深挖问题本质，不接受表面答案",
            steps=[
                ThinkingStep("s-1", "核心问题是什么？"),
                ThinkingStep("s-2", "为什么这是个问题？（追问至少3次'为什么'）"),
                ThinkingStep("s-3", "我们是否真的理解了问题？给出反例。"),
                ThinkingStep("s-4", "如果我们的假设是错的，会怎样？"),
                ThinkingStep("s-5", "什么证据会改变我们的结论？"),
                ThinkingStep("s-6", "结论是什么？置信度如何？"),
            ],
            best_for=["根因分析", "需求澄清", "深度理解", "事故复盘"],
            avoid_when=["已知答案的实现", "时间极度紧迫"],
            typical_duration_min=30,
        )

    @staticmethod
    def delphi() -> ThinkingPath:
        return ThinkingPath(
            mode=ThinkingMode.DELPHI,
            name="Delphi Consensus",
            description="多轮迭代汇聚专家共识，逐步收敛到最优答案",
            steps=[
                ThinkingStep("d-1", "第一轮：各角色独立给出方案/估算，不相互影响。", output_format="list"),
                ThinkingStep("d-2", "汇总第一轮结果，识别分歧点。"),
                ThinkingStep("d-3", "分歧最大的角色阐述理由。"),
                ThinkingStep("d-4", "第二轮：基于他人理由重新评估，修改或坚持。", output_format="list"),
                ThinkingStep("d-5", "汇总第二轮，检查是否收敛（差异<20%）。"),
                ThinkingStep("d-6", "形成最终共识决策，记录少数意见。", output_format="decision"),
            ],
            best_for=["估算校准", "技术选型投票", "优先级排序", "远期规划"],
            avoid_when=["紧急决策", "专家只有1人"],
            typical_duration_min=50,
        )

    @staticmethod
    def synthesis() -> ThinkingPath:
        return ThinkingPath(
            mode=ThinkingMode.SYNTHESIS,
            name="Synthesis Integration",
            description="整合多个视角和方案，形成统一洞察",
            steps=[
                ThinkingStep("sy-1", "收集所有已有的分析、方案和视角。"),
                ThinkingStep("sy-2", "识别共同主题和模式。"),
                ThinkingStep("sy-3", "找出矛盾和张力点。"),
                ThinkingStep("sy-4", "提出能统一各视角的综合框架。"),
                ThinkingStep("sy-5", "验证：这个框架是否比单一视角更好？"),
                ThinkingStep("sy-6", "输出统一洞察和行动建议。", output_format="decision"),
            ],
            best_for=["跨Phase总结", "战略规划", "知识沉淀", "复杂决策收口"],
            avoid_when=["信息不足时", "视角相互矛盾无法调和"],
            typical_duration_min=35,
        )

    @staticmethod
    def systems_thinking() -> ThinkingPath:
        return ThinkingPath(
            mode=ThinkingMode.SYSTEMS_THINKING,
            name="Systems Thinking",
            description="识别系统的反馈环、涌现行为和杠杆点",
            steps=[
                ThinkingStep("st-1", "绘制系统边界：系统包含什么？不包含什么？"),
                ThinkingStep("st-2", "识别主要组件和它们之间的关系。"),
                ThinkingStep("st-3", "找出正反馈环（放大）和负反馈环（稳定）。"),
                ThinkingStep("st-4", "识别时滞：哪些效果是延迟显现的？"),
                ThinkingStep("st-5", "找到杠杆点：在哪里小改变能产生大影响？"),
                ThinkingStep("st-6", "预测系统行为，提出干预方案。"),
            ],
            best_for=["复杂系统设计", "涌现问题分析", "长期战略", "组织设计"],
            avoid_when=["简单线性问题", "局部优化"],
            typical_duration_min=60,
        )

    @classmethod
    def all_paths(cls) -> list[ThinkingPath]:
        return [
            cls.first_principles(),
            cls.council(),
            cls.red_team(),
            cls.socratic(),
            cls.delphi(),
            cls.synthesis(),
            cls.systems_thinking(),
        ]

    @classmethod
    def recommend(cls, problem_type: str) -> ThinkingPath:
        mapping = {
            "architecture": cls.council,
            "root_cause": cls.socratic,
            "security": cls.red_team,
            "innovation": cls.first_principles,
            "consensus": cls.delphi,
            "summary": cls.synthesis,
            "complex_system": cls.systems_thinking,
        }
        factory = mapping.get(problem_type, cls.council)
        return factory()

    @classmethod
    def from_mode(cls, mode: str) -> ThinkingPath | None:
        mapping = {
            "first_principles": cls.first_principles,
            "council": cls.council,
            "red_team": cls.red_team,
            "socratic": cls.socratic,
            "delphi": cls.delphi,
            "synthesis": cls.synthesis,
            "systems_thinking": cls.systems_thinking,
        }
        factory = mapping.get(mode)
        return factory() if factory else None
