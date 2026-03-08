"""Dynamic committee system for B-OS project governance.

A Committee is a collection of Roles that can deliberate, vote, and drive
project execution from requirements to delivery.

Usage:
    # Create a standard product+execution committee
    committee = Committee.create_standard("My Project")

    # Or generate a custom committee for a specific domain
    committee = CommitteeFactory.for_domain("ml-ops", goal="Deploy ML pipeline")

    # Run a deliberation
    result = committee.deliberate("Should we use async or sync workers?")
"""
from __future__ import annotations

import time
import uuid
from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class RoleType(str, Enum):
    # Executive roles
    CTO = "cto"  # Technical architecture, quality standards
    CPO = "cpo"  # Product vision, user stories, acceptance criteria
    CGO = "cgo"  # Growth, ecosystem, external integrations
    QA_LEAD = "qa_lead"  # Quality gates, test coverage, regression
    TECH_LEAD = "tech_lead"  # Day-to-day execution, workstream coordination
    # Specialist roles
    SECURITY = "security"  # Security review, RBAC, audit
    DATA_ARCHITECT = "data_architect"  # Data models, schemas, storage
    PLATFORM = "platform"  # Infrastructure, DevOps, deployment
    RESEARCHER = "researcher"  # Research, benchmarks, state-of-the-art
    DOMAIN_EXPERT = "domain_expert"  # Domain-specific expertise
    # Process roles
    FACILITATOR = "facilitator"  # Meeting facilitation, decision capture
    DEVIL_ADVOCATE = "devil_advocate"  # Challenge assumptions, red-team
    SYNTHESIZER = "synthesizer"  # Integrate perspectives, find consensus


@dataclass
class CommitteeRole:
    role_type: RoleType
    name: str
    responsibilities: list[str] = field(default_factory=list)
    decision_weight: float = 1.0  # voting weight (CTO might have 1.5 on arch decisions)
    veto_domains: list[str] = field(default_factory=list)  # domains where this role can veto
    metadata: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def prime(cls) -> CommitteeRole:
        """@Prime — CTO / 架构总监"""
        return cls(
            role_type=RoleType.CTO,
            name="@Prime",
            responsibilities=[
                "技术架构最终裁决 (ADR审批)",
                "代码质量标准 (Ruff/分层/测试)",
                "技术债务优先级",
                "Agent可读性原则 (ADR-015)",
            ],
            decision_weight=1.5,
            veto_domains=["architecture", "security", "tech_debt"],
        )

    @classmethod
    def nyx(cls) -> CommitteeRole:
        """@Nyx — CPO / 产品总监"""
        return cls(
            role_type=RoleType.CPO,
            name="@Nyx",
            responsibilities=[
                "用户故事优先级排序",
                "验收标准确认",
                "产品完整性判断",
                "用户体验一致性",
            ],
            decision_weight=1.5,
            veto_domains=["feature_scope", "user_experience", "acceptance_criteria"],
        )

    @classmethod
    def omega(cls) -> CommitteeRole:
        """@Omega — CGO / 增长总监"""
        return cls(
            role_type=RoleType.CGO,
            name="@Omega",
            responsibilities=[
                "外部生态整合 (MCP/CrewAI/LangChain)",
                "第三方插件市场规划",
                "社区增长指标",
            ],
            decision_weight=1.0,
            veto_domains=["ecosystem", "integrations"],
        )

    @classmethod
    def guardian(cls) -> CommitteeRole:
        """@Guardian — QA / 质量守护者"""
        return cls(
            role_type=RoleType.QA_LEAD,
            name="@Guardian",
            responsibilities=[
                "测试覆盖率标准 (>80%)",
                "Gate Review最终通过权",
                "回归测试策略",
                "性能基准",
            ],
            decision_weight=1.0,
            veto_domains=["quality_gates", "test_strategy"],
        )

    @classmethod
    def forge(cls) -> CommitteeRole:
        """@Forge — Tech Lead / 执行负责人"""
        return cls(
            role_type=RoleType.TECH_LEAD,
            name="@Forge",
            responsibilities=[
                "Workstream任务分配",
                "并行执行协调",
                "技术方案落地",
                "日常站会主持",
            ],
            decision_weight=1.0,
            veto_domains=["execution_plan", "workstream_assignment"],
        )


@dataclass
class DeliberationItem:
    question: str
    context: str = ""
    options: list[str] = field(default_factory=list)
    created_at: float = field(default_factory=time.time)


@dataclass
class DeliberationResult:
    item: DeliberationItem
    perspectives: dict[str, str] = field(default_factory=dict)  # role_name → perspective
    decision: str = ""
    rationale: str = ""
    decided_at: float = field(default_factory=time.time)
    consensus_level: float = 1.0  # 0.0-1.0


@dataclass
class CommitteeCharter:
    name: str
    purpose: str
    domain: str
    roles: list[CommitteeRole] = field(default_factory=list)
    decision_protocol: str = "weighted_majority"  # or "consensus", "veto_override", "cto_final"
    created_at: float = field(default_factory=time.time)
    version: str = "1.0"


class Committee:
    """A Committee drives project governance from requirements to delivery.

    Encodes the Product+Execution Committee pattern used in B-OS Phases 1-6.
    """

    def __init__(self, charter: CommitteeCharter) -> None:
        self.charter = charter
        self._deliberations: list[DeliberationResult] = []
        self._committee_id = str(uuid.uuid4())[:8]

    @property
    def roles(self) -> list[CommitteeRole]:
        return self.charter.roles

    def get_role(self, role_type: RoleType) -> CommitteeRole | None:
        return next((r for r in self.roles if r.role_type == role_type), None)

    def add_role(self, role: CommitteeRole) -> None:
        self.charter.roles.append(role)

    def deliberate(
        self,
        question: str,
        context: str = "",
        options: list[str] | None = None,
    ) -> DeliberationResult:
        """Record a deliberation decision."""
        item = DeliberationItem(question=question, context=context, options=options or [])
        result = DeliberationResult(item=item)
        self._deliberations.append(result)
        return result

    def record_decision(
        self,
        result: DeliberationResult,
        decision: str,
        rationale: str,
        perspectives: dict[str, str] | None = None,
    ) -> None:
        result.decision = decision
        result.rationale = rationale
        result.perspectives = perspectives or {}
        result.decided_at = time.time()

    def get_decision_log(self) -> list[dict[str, Any]]:
        return [
            {
                "question": r.item.question,
                "decision": r.decision,
                "rationale": r.rationale,
                "decided_at": r.decided_at,
            }
            for r in self._deliberations
        ]

    def summary(self) -> str:
        lines = [
            f"Committee: {self.charter.name}",
            f"Purpose: {self.charter.purpose}",
            f"Domain: {self.charter.domain}",
            f"Roles ({len(self.roles)}): {', '.join(r.name for r in self.roles)}",
            f"Protocol: {self.charter.decision_protocol}",
            f"Deliberations: {len(self._deliberations)}",
        ]
        return "\n".join(lines)

    @classmethod
    def create_standard(cls, project_name: str, purpose: str = "") -> Committee:
        """Create the standard B-OS Product+Execution Committee (5 roles)."""
        charter = CommitteeCharter(
            name=f"{project_name} Committee",
            purpose=purpose or f"Drive {project_name} from requirements to delivery",
            domain="software_development",
            roles=[
                CommitteeRole.prime(),
                CommitteeRole.nyx(),
                CommitteeRole.omega(),
                CommitteeRole.guardian(),
                CommitteeRole.forge(),
            ],
        )
        return cls(charter)


class CommitteeFactory:
    """Factory for generating domain-specific committees dynamically."""

    DOMAIN_PRESETS: dict[str, list[RoleType]] = {
        "software_development": [
            RoleType.CTO,
            RoleType.CPO,
            RoleType.CGO,
            RoleType.QA_LEAD,
            RoleType.TECH_LEAD,
        ],
        "ml_ops": [
            RoleType.CTO,
            RoleType.DATA_ARCHITECT,
            RoleType.PLATFORM,
            RoleType.QA_LEAD,
            RoleType.RESEARCHER,
        ],
        "security_review": [
            RoleType.CTO,
            RoleType.SECURITY,
            RoleType.QA_LEAD,
            RoleType.DEVIL_ADVOCATE,
            RoleType.FACILITATOR,
        ],
        "product_discovery": [
            RoleType.CPO,
            RoleType.RESEARCHER,
            RoleType.DOMAIN_EXPERT,
            RoleType.DEVIL_ADVOCATE,
            RoleType.SYNTHESIZER,
        ],
        "architecture_review": [
            RoleType.CTO,
            RoleType.PLATFORM,
            RoleType.SECURITY,
            RoleType.DOMAIN_EXPERT,
            RoleType.DEVIL_ADVOCATE,
        ],
        "ecosystem": [
            RoleType.CGO,
            RoleType.CTO,
            RoleType.CPO,
            RoleType.DOMAIN_EXPERT,
            RoleType.FACILITATOR,
        ],
    }

    ROLE_DEFAULTS: dict[RoleType, dict[str, Any]] = {
        RoleType.SECURITY: {
            "name": "@Shield",
            "responsibilities": ["安全审查", "威胁建模", "渗透测试规划", "合规性"],
            "veto_domains": ["security", "auth", "data_access"],
        },
        RoleType.DATA_ARCHITECT: {
            "name": "@Schema",
            "responsibilities": ["数据建模", "存储方案", "迁移策略", "数据质量"],
            "veto_domains": ["data_model", "schema_changes"],
        },
        RoleType.PLATFORM: {
            "name": "@Infra",
            "responsibilities": ["基础设施", "CI/CD", "容器化", "可观测性"],
            "veto_domains": ["infrastructure", "deployment"],
        },
        RoleType.RESEARCHER: {
            "name": "@Scout",
            "responsibilities": ["技术调研", "基准测试", "竞品分析", "前沿跟踪"],
            "veto_domains": [],
        },
        RoleType.DOMAIN_EXPERT: {
            "name": "@Expert",
            "responsibilities": ["领域知识", "业务规则", "用例验证"],
            "veto_domains": ["domain_rules"],
        },
        RoleType.DEVIL_ADVOCATE: {
            "name": "@Challenger",
            "responsibilities": ["挑战假设", "红队攻击", "风险识别", "边界条件"],
            "veto_domains": [],
        },
        RoleType.SYNTHESIZER: {
            "name": "@Bridge",
            "responsibilities": ["整合视角", "寻找共识", "化解分歧", "形成决议"],
            "veto_domains": [],
        },
        RoleType.FACILITATOR: {
            "name": "@Anchor",
            "responsibilities": ["议程管理", "时间控制", "决策记录", "行动追踪"],
            "veto_domains": [],
        },
    }

    @classmethod
    def for_domain(
        cls,
        domain: str,
        goal: str = "",
        custom_roles: list[RoleType] | None = None,
    ) -> Committee:
        """Generate a committee optimized for the given domain."""
        role_types = custom_roles or list(
            cls.DOMAIN_PRESETS.get(domain, cls.DOMAIN_PRESETS["software_development"])
        )

        roles: list[CommitteeRole] = []
        for rt in role_types:
            # Use existing named roles for standard types
            if rt == RoleType.CTO:
                roles.append(CommitteeRole.prime())
            elif rt == RoleType.CPO:
                roles.append(CommitteeRole.nyx())
            elif rt == RoleType.CGO:
                roles.append(CommitteeRole.omega())
            elif rt == RoleType.QA_LEAD:
                roles.append(CommitteeRole.guardian())
            elif rt == RoleType.TECH_LEAD:
                roles.append(CommitteeRole.forge())
            else:
                defaults = cls.ROLE_DEFAULTS.get(rt, {})
                roles.append(
                    CommitteeRole(
                        role_type=rt,
                        name=defaults.get("name", f"@{rt.value.title()}"),
                        responsibilities=list(defaults.get("responsibilities", [])),
                        veto_domains=list(defaults.get("veto_domains", [])),
                    )
                )

        charter = CommitteeCharter(
            name=f"{domain.replace('_', ' ').title()} Committee",
            purpose=goal or f"Drive {domain} initiatives to completion",
            domain=domain,
            roles=roles,
        )
        return Committee(charter)

    @classmethod
    def from_config(cls, config: dict[str, Any]) -> Committee:
        """Build a committee from a dict config (e.g., loaded from YAML)."""
        role_types = [
            RoleType(rt)
            for rt in config.get("roles", ["cto", "cpo", "qa_lead", "tech_lead"])
        ]
        return cls.for_domain(
            domain=config.get("domain", "software_development"),
            goal=config.get("goal", ""),
            custom_roles=role_types,
        )

    @classmethod
    def list_domains(cls) -> list[str]:
        return list(cls.DOMAIN_PRESETS.keys())
