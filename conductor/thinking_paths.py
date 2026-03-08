"""Thinking Paths for B-OS committee deliberation.

A ThinkingPath is an ordered sequence of reasoning steps that guide
how a committee or agent approaches a complex decision. Each path
is tuned for a different problem type.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class ReasoningMode(str, Enum):
    OBSERVE = "observe"                        # gather facts, no interpretation yet
    FIRST_PRINCIPLES = "first_principles"      # decompose to fundamentals
    ASSUMPTION_AUDIT = "assumption_audit"      # list + challenge all assumptions
    DEVILS_ADVOCATE = "devils_advocate"        # argue the opposite
    CONSTRAINT_MAPPING = "constraint_mapping"  # map hard limits first
    RISK_DECOMPOSITION = "risk_decomposition"  # identify, quantify, mitigate
    DIVERGE = "diverge"                        # generate many possibilities
    CONVERGE = "converge"                      # narrow to best option
    SYNTHESIS = "synthesis"                    # integrate perspectives
    VALIDATE = "validate"                      # test conclusions against evidence
    RETROSPECT = "retrospect"                  # what did we learn


@dataclass
class ThinkingStep:
    mode: ReasoningMode
    prompt: str                  # instruction for agent at this step
    output_format: str = "free"  # free | bullet_list | scored_options | decision
    required: bool = True
    min_depth: int = 1           # minimum number of points required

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


@dataclass
class ThinkingPath:
    """An ordered sequence of reasoning steps for structured deliberation."""

    name: str
    description: str
    best_for: list[str] = field(default_factory=list)
    steps: list[ThinkingStep] = field(default_factory=list)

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


# ─────────────────────────────────────────
# Built-in Thinking Paths (7 paths)
# ─────────────────────────────────────────


def first_principles_path() -> ThinkingPath:
    """Decompose problem to fundamentals before building up."""
    return ThinkingPath(
        name="First Principles",
        description="Break to fundamentals, challenge inherited assumptions, rebuild from scratch",
        best_for=["architectural decisions", "novel feature design", "performance problems"],
        steps=[
            ThinkingStep(
                ReasoningMode.OBSERVE,
                "List all known facts about the problem. No interpretation.",
                "bullet_list",
            ),
            ThinkingStep(
                ReasoningMode.FIRST_PRINCIPLES,
                "What are the irreducible fundamentals? Strip away inherited conventions.",
                "bullet_list",
                min_depth=3,
            ),
            ThinkingStep(
                ReasoningMode.ASSUMPTION_AUDIT,
                "What are we assuming? Which assumptions are load-bearing vs. optional?",
                "bullet_list",
            ),
            ThinkingStep(
                ReasoningMode.SYNTHESIS,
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
        steps=[
            ThinkingStep(
                ReasoningMode.OBSERVE,
                "Summarize the proposal being reviewed.",
                "free",
            ),
            ThinkingStep(
                ReasoningMode.ASSUMPTION_AUDIT,
                "List every assumption the proposal depends on.",
                "bullet_list",
            ),
            ThinkingStep(
                ReasoningMode.DEVILS_ADVOCATE,
                "Argue strongly that this will FAIL. What are the three most likely failure modes?",
                "bullet_list",
                min_depth=3,
            ),
            ThinkingStep(
                ReasoningMode.RISK_DECOMPOSITION,
                "For each failure mode: probability (H/M/L), impact (H/M/L), mitigation.",
                "bullet_list",
            ),
            ThinkingStep(
                ReasoningMode.SYNTHESIS,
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
        steps=[
            ThinkingStep(
                ReasoningMode.CONSTRAINT_MAPPING,
                "List ALL hard constraints (immovable). Then soft constraints (negotiable).",
                "bullet_list",
                min_depth=2,
            ),
            ThinkingStep(
                ReasoningMode.OBSERVE,
                "Within the constrained space, what facts define the problem?",
                "bullet_list",
            ),
            ThinkingStep(
                ReasoningMode.DIVERGE,
                "Generate 3+ approaches that respect ALL hard constraints.",
                "scored_options",
            ),
            ThinkingStep(
                ReasoningMode.CONVERGE,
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
        steps=[
            ThinkingStep(
                ReasoningMode.OBSERVE,
                "Frame the decision: what exactly are we choosing between?",
                "free",
            ),
            ThinkingStep(
                ReasoningMode.DIVERGE,
                "From each stakeholder angle (user/engineer/ops/business), what would they want?",
                "bullet_list",
            ),
            ThinkingStep(
                ReasoningMode.DEVILS_ADVOCATE,
                "What would a critic of the leading option say?",
                "bullet_list",
            ),
            ThinkingStep(
                ReasoningMode.SYNTHESIS,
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
        steps=[
            ThinkingStep(
                ReasoningMode.FIRST_PRINCIPLES,
                "State the hypothesis precisely and measurably.",
                "free",
            ),
            ThinkingStep(
                ReasoningMode.ASSUMPTION_AUDIT,
                "What must be true for the hypothesis to hold? List preconditions.",
                "bullet_list",
            ),
            ThinkingStep(
                ReasoningMode.VALIDATE,
                "Design a minimal experiment that could falsify the hypothesis. What metrics?",
                "free",
            ),
            ThinkingStep(
                ReasoningMode.RISK_DECOMPOSITION,
                "What are the costs if the hypothesis is wrong?",
                "bullet_list",
            ),
            ThinkingStep(
                ReasoningMode.SYNTHESIS,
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
        steps=[
            ThinkingStep(
                ReasoningMode.OBSERVE,
                "What happened? Describe the phase/incident objectively.",
                "free",
            ),
            ThinkingStep(
                ReasoningMode.RETROSPECT,
                "What went well? What went poorly? What was surprising?",
                "bullet_list",
            ),
            ThinkingStep(
                ReasoningMode.FIRST_PRINCIPLES,
                "Beneath the surface events, what underlying patterns drove outcomes?",
                "bullet_list",
                min_depth=2,
            ),
            ThinkingStep(
                ReasoningMode.SYNTHESIS,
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
        steps=[
            ThinkingStep(
                ReasoningMode.OBSERVE,
                "Describe the opportunity or problem without constraints.",
                "free",
            ),
            ThinkingStep(
                ReasoningMode.DIVERGE,
                "Generate 10+ ideas — wild, impractical, and conventional all welcome.",
                "bullet_list",
                min_depth=8,
            ),
            ThinkingStep(
                ReasoningMode.DIVERGE,
                "Now generate 5 more ideas by combining pairs from above.",
                "bullet_list",
                min_depth=5,
            ),
            ThinkingStep(
                ReasoningMode.CONVERGE,
                "Score top 5 ideas by feasibility (1-10) and novelty (1-10).",
                "scored_options",
            ),
            ThinkingStep(
                ReasoningMode.SYNTHESIS,
                "Recommend the 2 best ideas to explore further.",
                "decision",
            ),
        ],
    )


class ThinkingPathLibrary:
    """Registry and selector for all built-in thinking paths."""

    _PATHS: dict[str, ThinkingPath] = {}
    _initialized = False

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
            raise KeyError(
                f"ThinkingPath {name!r} not found. Available: {list(cls._PATHS)}"
            )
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
