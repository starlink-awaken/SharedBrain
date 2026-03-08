"""Dynamic Committee Formation for B-OS Orchestration.

A Committee is a named set of Role instances assembled for a specific mission.
Committees can be formed dynamically from the role registry or from built-in templates.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any


class DecisionAuthority(str, Enum):
    UNILATERAL = "unilateral"  # single role decides
    CONSENSUS = "consensus"  # all roles must agree
    MAJORITY = "majority"  # >50% agree
    ADVISORY = "advisory"  # role advises, no veto


@dataclass
class CommitteeRole:
    """A role within a committee with explicit responsibilities and authority."""

    name: str  # e.g. "@Prime"
    archetype: str  # e.g. "CTO", "CPO", "QA"
    responsibilities: list[str] = field(default_factory=list)
    decision_domains: list[str] = field(default_factory=list)
    authority: DecisionAuthority = DecisionAuthority.ADVISORY
    outputs_per_phase: list[str] = field(default_factory=list)
    agent_prompt_hint: str = ""  # context hint for spawning agent with this role

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "archetype": self.archetype,
            "responsibilities": self.responsibilities,
            "decision_domains": self.decision_domains,
            "authority": self.authority.value,
            "outputs_per_phase": self.outputs_per_phase,
        }


@dataclass
class Committee:
    """A named collection of roles assembled for a specific mission."""

    name: str
    purpose: str
    roles: list[CommitteeRole] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    def get_role(self, name: str) -> CommitteeRole | None:
        return next((r for r in self.roles if r.name == name), None)

    def get_by_archetype(self, archetype: str) -> list[CommitteeRole]:
        return [r for r in self.roles if r.archetype == archetype]

    def decision_makers(self) -> list[CommitteeRole]:
        return [r for r in self.roles if r.authority != DecisionAuthority.ADVISORY]

    def role_names(self) -> list[str]:
        return [r.name for r in self.roles]

    def to_markdown(self) -> str:
        lines = [f"# {self.name}", f"> {self.purpose}", ""]
        for role in self.roles:
            lines += [
                f"## {role.name} — {role.archetype}",
                "",
                "**Responsibilities:**",
                *[f"- {r}" for r in role.responsibilities],
                "",
                f"**Authority:** {role.authority.value}",
                "",
                "**Decision Domains:**",
                *[f"- {d}" for d in role.decision_domains],
                "",
            ]
        return "\n".join(lines)


# ────────────────────────────────────────────
# Built-in Committee Templates
# ────────────────────────────────────────────


def make_product_committee() -> Committee:
    """Standard 3-role product committee for requirement review."""
    return Committee(
        name="Product Committee",
        purpose="Requirement review, feature scope, user story prioritization",
        roles=[
            CommitteeRole(
                name="@CPO",
                archetype="CPO",
                responsibilities=[
                    "Feature scope definition",
                    "User story prioritization",
                    "Acceptance criteria",
                ],
                decision_domains=["feature_scope", "user_stories", "ux_consistency"],
                authority=DecisionAuthority.UNILATERAL,
                outputs_per_phase=["Product spec", "Acceptance criteria per workstream"],
                agent_prompt_hint="You are the Chief Product Officer. Focus on user value, scope, and acceptance criteria.",
            ),
            CommitteeRole(
                name="@CGO",
                archetype="CGO",
                responsibilities=[
                    "Ecosystem integrations",
                    "Growth metrics",
                    "External compatibility",
                ],
                decision_domains=["ecosystem", "integrations", "external_api"],
                authority=DecisionAuthority.ADVISORY,
                outputs_per_phase=["Ecosystem requirements", "Integration spec"],
                agent_prompt_hint="You are the Chief Growth Officer. Focus on ecosystem fit and external integration.",
            ),
            CommitteeRole(
                name="@QA",
                archetype="QA",
                responsibilities=["Test strategy", "Coverage standards", "Quality gates"],
                decision_domains=["test_strategy", "quality_gates", "coverage"],
                authority=DecisionAuthority.UNILATERAL,
                outputs_per_phase=["Test plan per workstream", "Gate review criteria"],
                agent_prompt_hint="You are the QA Champion. Define test strategy and quality gates.",
            ),
        ],
    )


def make_execution_committee() -> Committee:
    """Standard 3-role execution committee for implementation oversight."""
    return Committee(
        name="Execution Committee",
        purpose="Workstream decomposition, technical architecture, delivery oversight",
        roles=[
            CommitteeRole(
                name="@CTO",
                archetype="CTO",
                responsibilities=[
                    "Technical architecture",
                    "ADR approvals",
                    "Tech debt prioritization",
                ],
                decision_domains=["architecture", "tech_stack", "code_quality"],
                authority=DecisionAuthority.UNILATERAL,
                outputs_per_phase=["Architecture review", "ADR updates"],
                agent_prompt_hint="You are the CTO. Focus on architecture, code quality, and technical correctness.",
            ),
            CommitteeRole(
                name="@Lead",
                archetype="TechLead",
                responsibilities=[
                    "Workstream decomposition",
                    "Agent task specs",
                    "Day-to-day delivery",
                ],
                decision_domains=["workstream_split", "task_specs", "agent_dispatch"],
                authority=DecisionAuthority.UNILATERAL,
                outputs_per_phase=["Workstream specs", "Execution plan"],
                agent_prompt_hint="You are the Lead Engineer. Break work into parallel workstreams and write detailed task specs.",
            ),
            CommitteeRole(
                name="@QA",
                archetype="QA",
                responsibilities=["Gate review execution", "Regression prevention"],
                decision_domains=["gate_pass", "test_baseline"],
                authority=DecisionAuthority.UNILATERAL,
                outputs_per_phase=["Gate review report", "Test delta"],
                agent_prompt_hint="You are the QA Guardian. Run gate reviews and ensure no regressions.",
            ),
        ],
    )


def make_advisory_committee(domain: str = "general") -> Committee:
    """Advisory committee for strategic review — pure advisory, no blockers."""
    return Committee(
        name=f"Advisory Committee ({domain})",
        purpose=f"Strategic advisors for {domain} decisions — advisory only",
        roles=[
            CommitteeRole(
                name="@Advisor-Security",
                archetype="SecurityAdvisor",
                responsibilities=["Security review", "Threat modeling"],
                decision_domains=["security"],
                authority=DecisionAuthority.ADVISORY,
                agent_prompt_hint="You are the Security Advisor. Identify security risks and suggest mitigations.",
            ),
            CommitteeRole(
                name="@Advisor-Perf",
                archetype="PerformanceAdvisor",
                responsibilities=["Performance review", "Scalability concerns"],
                decision_domains=["performance"],
                authority=DecisionAuthority.ADVISORY,
                agent_prompt_hint="You are the Performance Advisor. Identify bottlenecks and suggest optimizations.",
            ),
        ],
    )


class CommitteeFactory:
    """Creates committees dynamically — from templates or role registry."""

    TEMPLATES: dict[str, Any] = {
        "product": make_product_committee,
        "execution": make_execution_committee,
        "advisory": make_advisory_committee,
    }

    @classmethod
    def from_template(cls, template_name: str, **kwargs: Any) -> Committee:
        fn = cls.TEMPLATES.get(template_name)
        if not fn:
            raise ValueError(
                f"Unknown template: {template_name!r}. Available: {list(cls.TEMPLATES)}"
            )
        return fn(**kwargs)

    @classmethod
    def register_template(cls, name: str, factory_fn: Any) -> None:
        cls.TEMPLATES[name] = factory_fn

    @classmethod
    def from_role_files(cls, role_dir: str | Path, name: str, purpose: str) -> Committee:
        """Build a committee from role YAML/MD files in a directory."""
        from nucleus.interfaces.role_registry import get_role_registry

        registry = get_role_registry()
        roles_data = registry.list_roles()
        roles = []
        for role_name in roles_data:
            role_info = registry.get_role(role_name)
            if role_info:
                roles.append(
                    CommitteeRole(
                        name=f"@{role_info.get('name', role_name)}",
                        archetype=role_info.get(
                            "archetype", role_info.get("type", "Contributor")
                        ),
                        responsibilities=role_info.get("responsibilities", []),
                        decision_domains=role_info.get("domains", []),
                        authority=DecisionAuthority.ADVISORY,
                    )
                )
        return Committee(name=name, purpose=purpose, roles=roles)

    @classmethod
    def full_committee(cls) -> Committee:
        """Merge product + execution committees for joint sessions."""
        product = cls.from_template("product")
        execution = cls.from_template("execution")
        all_roles = product.roles + [
            r for r in execution.roles if r.name not in product.role_names()
        ]
        return Committee(
            name="Full Project Committee",
            purpose="Joint product + execution oversight for major decisions",
            roles=all_roles,
        )
