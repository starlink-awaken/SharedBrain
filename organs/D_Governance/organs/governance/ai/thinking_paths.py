from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Layer: L3
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Thinking Paths ≡ Module
# 内涵 ≝ {Thinking, Paths}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, ThinkingPaths)}
# 功能 ⊢ {Thinking_Paths, Init_Thinking, Validate_Paths}
# =============================================================================


"""Thinking path library — canonical source (nucleus/governance).

conductor/thinking_paths.py is a thin re-export facade.

Two complementary models are unified:
  - ThinkingPath factory functions (conductor-style, keyed by name in _PATHS)
  - ThinkingPathLibrary static methods (nucleus-style, keyed by ThinkingMode)
"""

from dataclasses import dataclass, field
from enum import StrEnum

# ─────────────────────────────────────────────────────────────────
# Unified ThinkingMode enum (ReasoningMode + ThinkingMode merged)
# ─────────────────────────────────────────────────────────────────


class ThinkingMode(StrEnum):
    # ── Path-level modes (from nucleus ThinkingMode) ──────────────
    COUNCIL = "council"
    RED_TEAM = "red_team"
    SOCRATIC = "socratic"
    DELPHI = "delphi"
    DESIGN_THINKING = "design_thinking"
    SYSTEMS_THINKING = "systems_thinking"
    # ── Step-level reasoning modes (from conductor ReasoningMode) ──
    OBSERVE = "observe"
    FIRST_PRINCIPLES = "first_principles"
    ASSUMPTION_AUDIT = "assumption_audit"
    DEVILS_ADVOCATE = "devils_advocate"
    CONSTRAINT_MAPPING = "constraint_mapping"
    RISK_DECOMPOSITION = "risk_decomposition"
    DIVERGE = "diverge"
    CONVERGE = "converge"
    SYNTHESIS = "synthesis"
    VALIDATE = "validate"
    RETROSPECT = "retrospect"


# Backward-compatible alias (conductor tests import ReasoningMode)
ReasoningMode = ThinkingMode


# ─────────────────────────────────────────────────────────────────
# ThinkingStep — merged from both models
# ─────────────────────────────────────────────────────────────────


@dataclass
class ThinkingStep:
    """A single reasoning step within a ThinkingPath.

    Field order preserves conductor-style positional usage:
      ThinkingStep(ReasoningMode.OBSERVE, "List all facts.")
    Optional fields support nucleus-style named usage:
      ThinkingStep(ThinkingMode.OBSERVE, "...", step_id="fp-1", perspective="architect")
    """

    mode: ThinkingMode
    prompt: str
    output_format: str = "free"  # free | bullet_list | scored_options | decision
    required: bool = True
    min_depth: int = 1
    step_id: str = ""
    perspective: str = ""

    def render_prompt(self, context: str = "") -> str:
        base = f"[{self.mode.value.upper()}] {self.prompt}"
        if context:
            base = f"Context: {context}\n\n{base}"
        if self.output_format == "bullet_list":
            base += "\n\nRespond with a bullet list."
        elif self.output_format == "scored_options":
            base += "\n\nRespond with each option scored 1-10."
        elif self.output_format == "decision":
            base += "\n\nConclude with a clear DECISION statement."
        return base


# ─────────────────────────────────────────────────────────────────
# ThinkingPath — merged from both models
# ─────────────────────────────────────────────────────────────────


@dataclass
class ThinkingPath:
    """An ordered sequence of reasoning steps for structured deliberation."""

    name: str
    description: str
    best_for: list[str] = field(default_factory=list)
    steps: list[ThinkingStep] = field(default_factory=list)
    mode: ThinkingMode | None = None
    avoid_when: list[str] = field(default_factory=list)
    typical_duration_min: int = 30

    # ── Conductor-style methods ────────────────────────────────────

    def step_names(self) -> list[str]:
        return [s.mode.value for s in self.steps]

    def required_steps(self) -> list[ThinkingStep]:
        return [s for s in self.steps if s.required]

    def render_full_prompt(self, context: str = "") -> str:
        sections = [f"# {self.name}", f"_{self.description}_", ""]
        for i, step in enumerate(self.steps, 1):
            sections.append(f"## Step {i}: {step.mode.value.replace('_', ' ').title()}")
            sections.append(step.render_prompt(context if i == 1 else ""))
            sections.append("")
        return "\n".join(sections)

    def to_dict(self) -> dict:  # type: ignore[type-arg]
        return {
            "name": self.name,
            "description": self.description,
            "best_for": self.best_for,
            "steps": [{"mode": s.mode.value, "prompt": s.prompt} for s in self.steps],
        }

    # ── Nucleus-style methods ──────────────────────────────────────

    def get_step(self, step_id: str) -> ThinkingStep | None:
        return next((s for s in self.steps if s.step_id == step_id), None)

    def summary(self) -> str:
        return f"{self.name}: {len(self.steps)} steps — {self.description[:60]}"


# ─────────────────────────────────────────────────────────────────
# Conductor-style factory functions (registered in ThinkingPathLibrary)
# ─────────────────────────────────────────────────────────────────


def first_principles_path() -> ThinkingPath:
    """Decompose problem to fundamentals before building up."""
    return ThinkingPath(
        name="First Principles",
        description="Break to fundamentals, challenge inherited assumptions, rebuild from scratch",
        best_for=["architectural decisions", "novel feature design", "performance problems"],
        mode=ThinkingMode.FIRST_PRINCIPLES,
        steps=[
            ThinkingStep(
                ThinkingMode.OBSERVE,
                "List all known facts about the problem. No interpretation.",
                "bullet_list",
            ),
            ThinkingStep(
                ThinkingMode.FIRST_PRINCIPLES,
                "What are the irreducible fundamentals? Strip away inherited conventions.",
                "bullet_list",
                min_depth=3,
            ),
            ThinkingStep(
                ThinkingMode.ASSUMPTION_AUDIT,
                "What are we assuming? Which assumptions are load-bearing vs. optional?",
                "bullet_list",
            ),
            ThinkingStep(
                ThinkingMode.SYNTHESIS,
                "Given only the fundamentals and challenged assumptions, what solution emerges?",
                "decision",
            ),
        ],
    )


def adversarial_review_path() -> ThinkingPath:
    """Red-team a proposal before committing."""
    return ThinkingPath(
        name="Adversarial Review",
        description="Play devil's advocate to stress-test assumptions and find failure modes",
        best_for=["validating plans", "security review", "pre-mortem analysis"],
        mode=ThinkingMode.RED_TEAM,
        steps=[
            ThinkingStep(ThinkingMode.OBSERVE, "Summarize the proposal being reviewed.", "free"),
            ThinkingStep(
                ThinkingMode.ASSUMPTION_AUDIT,
                "List every assumption the proposal depends on.",
                "bullet_list",
            ),
            ThinkingStep(
                ThinkingMode.DEVILS_ADVOCATE,
                "Argue strongly that this will FAIL. What are the three most likely failure modes?",
                "bullet_list",
                min_depth=3,
            ),
            ThinkingStep(
                ThinkingMode.RISK_DECOMPOSITION,
                "For each failure mode: probability (H/M/L), impact (H/M/L), mitigation.",
                "bullet_list",
            ),
            ThinkingStep(
                ThinkingMode.SYNTHESIS,
                "Given the risks, should we proceed? If yes, what safeguards?",
                "decision",
            ),
        ],
    )


def constraint_first_path() -> ThinkingPath:
    """Map hard constraints before generating solutions."""
    return ThinkingPath(
        name="Constraint First",
        description="Map non-negotiable limits before exploring the solution space",
        best_for=["technical planning", "capacity planning", "compliance-heavy decisions"],
        mode=ThinkingMode.CONSTRAINT_MAPPING,
        steps=[
            ThinkingStep(
                ThinkingMode.CONSTRAINT_MAPPING,
                "List ALL hard constraints (immovable). Then soft constraints (negotiable).",
                "bullet_list",
                min_depth=2,
            ),
            ThinkingStep(
                ThinkingMode.OBSERVE,
                "Within the constrained space, what facts define the problem?",
                "bullet_list",
            ),
            ThinkingStep(
                ThinkingMode.DIVERGE,
                "Generate 3+ approaches that respect ALL hard constraints.",
                "scored_options",
            ),
            ThinkingStep(
                ThinkingMode.CONVERGE,
                "Which approach best satisfies soft constraints too?",
                "decision",
            ),
        ],
    )


def multi_perspective_path() -> ThinkingPath:
    """Gather diverse viewpoints before converging."""
    return ThinkingPath(
        name="Multi-Perspective",
        description="Collect opposing views from different stakeholders before synthesizing",
        best_for=["committee decisions", "trade-off analysis", "cross-team alignment"],
        mode=ThinkingMode.COUNCIL,
        steps=[
            ThinkingStep(
                ThinkingMode.OBSERVE,
                "Frame the decision: what exactly are we choosing between?",
                "free",
            ),
            ThinkingStep(
                ThinkingMode.DIVERGE,
                "From each stakeholder angle (user/engineer/ops/business), what would they want?",
                "bullet_list",
            ),
            ThinkingStep(
                ThinkingMode.DEVILS_ADVOCATE,
                "What would a critic of the leading option say?",
                "bullet_list",
            ),
            ThinkingStep(
                ThinkingMode.SYNTHESIS,
                "Integrate all perspectives. What solution satisfies the most stakeholders?",
                "decision",
            ),
        ],
    )


def scientific_validation_path() -> ThinkingPath:
    """Form hypothesis, design experiment, validate empirically."""
    return ThinkingPath(
        name="Scientific Validation",
        description="Treat the decision as a hypothesis — define falsifiable tests",
        best_for=["A/B decisions", "performance claims", "architecture proposals"],
        mode=ThinkingMode.DELPHI,
        steps=[
            ThinkingStep(
                ThinkingMode.FIRST_PRINCIPLES,
                "State the hypothesis precisely and measurably.",
                "free",
            ),
            ThinkingStep(
                ThinkingMode.ASSUMPTION_AUDIT,
                "What must be true for the hypothesis to hold? List preconditions.",
                "bullet_list",
            ),
            ThinkingStep(
                ThinkingMode.VALIDATE,
                "Design a minimal experiment that could falsify the hypothesis. What metrics?",
                "free",
            ),
            ThinkingStep(
                ThinkingMode.RISK_DECOMPOSITION,
                "What are the costs if the hypothesis is wrong?",
                "bullet_list",
            ),
            ThinkingStep(
                ThinkingMode.SYNTHESIS,
                "Given the evidence and costs, proceed or reject?",
                "decision",
            ),
        ],
    )


def retrospective_extraction_path() -> ThinkingPath:
    """Extract durable principles from a completed phase."""
    return ThinkingPath(
        name="Retrospective Extraction",
        description="Distill principles and patterns from what just happened",
        best_for=["phase retrospectives", "incident reviews", "learning sessions"],
        mode=ThinkingMode.RETROSPECT,
        steps=[
            ThinkingStep(
                ThinkingMode.OBSERVE,
                "What happened? Describe the phase/incident objectively.",
                "free",
            ),
            ThinkingStep(
                ThinkingMode.RETROSPECT,
                "What went well? What went poorly? What was surprising?",
                "bullet_list",
            ),
            ThinkingStep(
                ThinkingMode.FIRST_PRINCIPLES,
                "Beneath the surface events, what underlying patterns drove outcomes?",
                "bullet_list",
                min_depth=2,
            ),
            ThinkingStep(
                ThinkingMode.SYNTHESIS,
                "State 3-5 durable principles that should guide future behavior.",
                "bullet_list",
                min_depth=3,
            ),
        ],
    )


def creative_divergence_path() -> ThinkingPath:
    """Maximum creative exploration before any evaluation."""
    return ThinkingPath(
        name="Creative Divergence",
        description="Defer judgment — generate the widest possible solution space first",
        best_for=["brainstorming", "feature ideation", "novel problem solving"],
        mode=ThinkingMode.DIVERGE,
        steps=[
            ThinkingStep(
                ThinkingMode.OBSERVE,
                "Describe the opportunity or problem without constraints.",
                "free",
            ),
            ThinkingStep(
                ThinkingMode.DIVERGE,
                "Generate 10+ ideas — wild, impractical, and conventional all welcome.",
                "bullet_list",
                min_depth=8,
            ),
            ThinkingStep(
                ThinkingMode.DIVERGE,
                "Now generate 5 more ideas by combining pairs from above.",
                "bullet_list",
                min_depth=5,
            ),
            ThinkingStep(
                ThinkingMode.CONVERGE,
                "Score top 5 ideas by feasibility (1-10) and novelty (1-10).",
                "scored_options",
            ),
            ThinkingStep(
                ThinkingMode.SYNTHESIS, "Recommend the 2 best ideas to explore further.", "decision"
            ),
        ],
    )


# ─────────────────────────────────────────────────────────────────
# ThinkingPathLibrary — unified registry + static methods
# ─────────────────────────────────────────────────────────────────


class ThinkingPathLibrary:
    """Registry and factory for all thinking paths.

    Class-level _PATHS dict stores the 7 conductor-named paths (SSOT for name-based
    access). Static methods provide nucleus-style direct construction.
    """

    _PATHS: dict[str, ThinkingPath] = {}
    _initialized: bool = False

    # ── Conductor-style registry interface ────────────────────────

    @classmethod
    def _ensure_init(cls) -> None:
        if not cls._initialized:
            for fn in [
                first_principles_path,
                adversarial_review_path,
                constraint_first_path,
                multi_perspective_path,
                scientific_validation_path,
                retrospective_extraction_path,
                creative_divergence_path,
            ]:
                path = fn()
                cls._PATHS[path.name] = path
            cls._initialized = True

    @classmethod
    def get(cls, name: str) -> ThinkingPath:
        cls._ensure_init()
        if name not in cls._PATHS:
            raise KeyError(f"ThinkingPath {name!r} not found. Available: {list(cls._PATHS)}")
        return cls._PATHS[name]

    @classmethod
    def all_paths(cls) -> list[ThinkingPath]:
        cls._ensure_init()
        return list(cls._PATHS.values())

    @classmethod
    def names(cls) -> list[str]:
        cls._ensure_init()
        return list(cls._PATHS.keys())

    @classmethod
    def register(cls, path: ThinkingPath) -> None:
        cls._PATHS[path.name] = path

    @classmethod
    def for_context(cls, best_for_keyword: str) -> list[ThinkingPath]:
        """Return paths whose best_for list contains the keyword."""
        cls._ensure_init()
        kw = best_for_keyword.lower()
        return [p for p in cls._PATHS.values() if any(kw in b.lower() for b in p.best_for)]

    # ── Nucleus-style static constructors ─────────────────────────

    @staticmethod
    def first_principles() -> ThinkingPath:
        return ThinkingPath(
            mode=ThinkingMode.FIRST_PRINCIPLES,
            name="First Principles Analysis",
            description="打破假设，回归本质，从基础重建答案",
            steps=[
                ThinkingStep(
                    ThinkingMode.OBSERVE, "当前问题是什么？用一句话表述。", step_id="fp-1"
                ),
                ThinkingStep(
                    ThinkingMode.ASSUMPTION_AUDIT,
                    "我们对此有哪些假设？列出所有假设（尤其是'理所当然'的）。",
                    step_id="fp-2",
                ),
                ThinkingStep(
                    ThinkingMode.FIRST_PRINCIPLES,
                    "将问题分解到最基础的事实。哪些假设可以被验证？",
                    step_id="fp-3",
                ),
                ThinkingStep(
                    ThinkingMode.DIVERGE,
                    "从这些基础事实出发，有哪些可能的解决路径？",
                    step_id="fp-4",
                ),
                ThinkingStep(
                    ThinkingMode.CONVERGE, "评估每条路径的可行性，选择最优解。", step_id="fp-5"
                ),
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
                ThinkingStep(
                    ThinkingMode.OBSERVE,
                    "技术视角：这个方案的技术可行性、复杂度和风险如何？",
                    step_id="c-1",
                    perspective="architect",
                ),
                ThinkingStep(
                    ThinkingMode.DIVERGE,
                    "产品视角：这能解决用户真实痛点吗？MVP是什么？",
                    step_id="c-2",
                    perspective="product_manager",
                ),
                ThinkingStep(
                    ThinkingMode.OBSERVE,
                    "用户视角：作为最终用户，我的体验如何？",
                    step_id="c-3",
                    perspective="user",
                ),
                ThinkingStep(
                    ThinkingMode.RISK_DECOMPOSITION,
                    "风险视角：最坏情况是什么？如何缓解？",
                    step_id="c-4",
                    perspective="risk_manager",
                ),
                ThinkingStep(
                    ThinkingMode.DIVERGE,
                    "创新视角：有没有更好的方案我们没想到？",
                    step_id="c-5",
                    perspective="innovator",
                ),
                ThinkingStep(
                    ThinkingMode.SYNTHESIS,
                    "综合：整合以上视角，形成最优决策。",
                    step_id="c-6",
                    perspective="synthesizer",
                ),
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
                ThinkingStep(ThinkingMode.OBSERVE, "列出我们的核心假设和方案。", step_id="rt-1"),
                ThinkingStep(
                    ThinkingMode.DEVILS_ADVOCATE,
                    "作为'恶意攻击者'，如何破坏这个系统？列出攻击向量。",
                    step_id="rt-2",
                    perspective="attacker",
                ),
                ThinkingStep(
                    ThinkingMode.DEVILS_ADVOCATE,
                    "作为'悲观用户'，这个方案最可能在哪里让用户失望？",
                    step_id="rt-3",
                    perspective="pessimist",
                ),
                ThinkingStep(
                    ThinkingMode.ASSUMPTION_AUDIT,
                    "作为'竞品分析师'，竞争对手会如何应对？我们的护城河是什么？",
                    step_id="rt-4",
                    perspective="competitor",
                ),
                ThinkingStep(
                    ThinkingMode.RISK_DECOMPOSITION,
                    "列出所有被挑战的假设，评估哪些需要修改方案。",
                    step_id="rt-5",
                ),
                ThinkingStep(ThinkingMode.SYNTHESIS, "更新方案，加强薄弱环节。", step_id="rt-6"),
            ],
            best_for=["安全设计评审", "security review", "风险评估", "重要发布前", "架构设计终稿"],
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
                ThinkingStep(ThinkingMode.OBSERVE, "核心问题是什么？", step_id="s-1"),
                ThinkingStep(
                    ThinkingMode.FIRST_PRINCIPLES,
                    "为什么这是个问题？（追问至少3次'为什么'）",
                    step_id="s-2",
                ),
                ThinkingStep(
                    ThinkingMode.ASSUMPTION_AUDIT,
                    "我们是否真的理解了问题？给出反例。",
                    step_id="s-3",
                ),
                ThinkingStep(
                    ThinkingMode.DEVILS_ADVOCATE, "如果我们的假设是错的，会怎样？", step_id="s-4"
                ),
                ThinkingStep(ThinkingMode.VALIDATE, "什么证据会改变我们的结论？", step_id="s-5"),
                ThinkingStep(ThinkingMode.SYNTHESIS, "结论是什么？置信度如何？", step_id="s-6"),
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
                ThinkingStep(
                    ThinkingMode.DIVERGE,
                    "第一轮：各角色独立给出方案/估算，不相互影响。",
                    "list",
                    step_id="d-1",
                ),
                ThinkingStep(ThinkingMode.OBSERVE, "汇总第一轮结果，识别分歧点。", step_id="d-2"),
                ThinkingStep(
                    ThinkingMode.DEVILS_ADVOCATE, "分歧最大的角色阐述理由。", step_id="d-3"
                ),
                ThinkingStep(
                    ThinkingMode.CONVERGE,
                    "第二轮：基于他人理由重新评估，修改或坚持。",
                    "bullet_list",
                    step_id="d-4",
                ),
                ThinkingStep(
                    ThinkingMode.VALIDATE, "汇总第二轮，检查是否收敛（差异<20%）。", step_id="d-5"
                ),
                ThinkingStep(
                    ThinkingMode.SYNTHESIS,
                    "形成最终共识决策，记录少数意见。",
                    "decision",
                    step_id="d-6",
                ),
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
                ThinkingStep(
                    ThinkingMode.OBSERVE, "收集所有已有的分析、方案和视角。", step_id="sy-1"
                ),
                ThinkingStep(ThinkingMode.OBSERVE, "识别共同主题和模式。", step_id="sy-2"),
                ThinkingStep(ThinkingMode.CONSTRAINT_MAPPING, "找出矛盾和张力点。", step_id="sy-3"),
                ThinkingStep(
                    ThinkingMode.SYNTHESIS, "提出能统一各视角的综合框架。", step_id="sy-4"
                ),
                ThinkingStep(
                    ThinkingMode.VALIDATE, "验证：这个框架是否比单一视角更好？", step_id="sy-5"
                ),
                ThinkingStep(
                    ThinkingMode.SYNTHESIS, "输出统一洞察和行动建议。", "decision", step_id="sy-6"
                ),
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
                ThinkingStep(
                    ThinkingMode.CONSTRAINT_MAPPING,
                    "绘制系统边界：系统包含什么？不包含什么？",
                    step_id="st-1",
                ),
                ThinkingStep(
                    ThinkingMode.OBSERVE, "识别主要组件和它们之间的关系。", step_id="st-2"
                ),
                ThinkingStep(
                    ThinkingMode.FIRST_PRINCIPLES,
                    "找出正反馈环（放大）和负反馈环（稳定）。",
                    step_id="st-3",
                ),
                ThinkingStep(
                    ThinkingMode.RISK_DECOMPOSITION,
                    "识别时滞：哪些效果是延迟显现的？",
                    step_id="st-4",
                ),
                ThinkingStep(
                    ThinkingMode.DIVERGE, "找到杠杆点：在哪里小改变能产生大影响？", step_id="st-5"
                ),
                ThinkingStep(
                    ThinkingMode.SYNTHESIS, "预测系统行为，提出干预方案。", step_id="st-6"
                ),
            ],
            best_for=["复杂系统设计", "涌现问题分析", "长期战略", "组织设计"],
            avoid_when=["简单线性问题", "局部优化"],
            typical_duration_min=60,
        )

    # ── Nucleus-style recommend / from_mode ───────────────────────

    @classmethod
    def recommend(cls, problem_type: str) -> ThinkingPath:
        dispatch = {
            "architecture": cls.council,
            "root_cause": cls.socratic,
            "security": cls.red_team,
            "innovation": cls.first_principles,
            "consensus": cls.delphi,
            "summary": cls.synthesis,
            "complex_system": cls.systems_thinking,
        }
        factory = dispatch.get(problem_type, cls.council)
        return factory()

    @classmethod
    def from_mode(cls, mode: str) -> ThinkingPath | None:
        dispatch = {
            "first_principles": cls.first_principles,
            "council": cls.council,
            "red_team": cls.red_team,
            "socratic": cls.socratic,
            "delphi": cls.delphi,
            "synthesis": cls.synthesis,
            "systems_thinking": cls.systems_thinking,
        }
        factory = dispatch.get(mode)
        return factory() if factory else None

    @classmethod
    def from_name(cls, name: str) -> ThinkingPath | None:
        """Alias for get() that returns None instead of raising."""
        try:
            return cls.get(name)
        except KeyError:
            return None


__all__ = [
    "ReasoningMode",
    "ThinkingMode",
    "ThinkingPath",
    "ThinkingPathLibrary",
    "ThinkingStep",
    # factory functions
    "adversarial_review_path",
    "constraint_first_path",
    "creative_divergence_path",
    "first_principles_path",
    "multi_perspective_path",
    "retrospective_extraction_path",
    "scientific_validation_path",
]
