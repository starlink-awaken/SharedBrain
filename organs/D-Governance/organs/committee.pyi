import time
from dataclasses import dataclass, field
from enum import StrEnum
from pathlib import Path
from typing import Any

from _typeshed import Incomplete

class RoleType(StrEnum):
    CTO = "cto"
    CPO = "cpo"
    CGO = "cgo"
    QA_LEAD = "qa_lead"
    TECH_LEAD = "tech_lead"
    SECURITY = "security"
    DATA_ARCHITECT = "data_architect"
    PLATFORM = "platform"
    RESEARCHER = "researcher"
    DOMAIN_EXPERT = "domain_expert"
    FACILITATOR = "facilitator"
    DEVIL_ADVOCATE = "devil_advocate"
    SYNTHESIZER = "synthesizer"

class DecisionAuthority(StrEnum):
    UNILATERAL = "unilateral"
    CONSENSUS = "consensus"
    MAJORITY = "majority"
    ADVISORY = "advisory"

@dataclass
class CommitteeRole:
    name: str
    role_type: RoleType | None = ...
    decision_weight: float = ...
    veto_domains: list[str] = field(default_factory=list)
    archetype: str = ...
    authority: DecisionAuthority = ...
    decision_domains: list[str] = field(default_factory=list)
    outputs_per_phase: list[str] = field(default_factory=list)
    agent_prompt_hint: str = ...
    responsibilities: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)
    def to_dict(self) -> dict[str, Any]: ...
    @classmethod
    def prime(cls) -> CommitteeRole: ...
    @classmethod
    def nyx(cls) -> CommitteeRole: ...
    @classmethod
    def omega(cls) -> CommitteeRole: ...
    @classmethod
    def guardian(cls) -> CommitteeRole: ...
    @classmethod
    def forge(cls) -> CommitteeRole: ...

@dataclass
class DeliberationItem:
    question: str
    context: str = ...
    options: list[str] = field(default_factory=list)
    created_at: float = field(default_factory=time.time)

@dataclass
class DeliberationResult:
    item: DeliberationItem
    perspectives: dict[str, str] = field(default_factory=dict)
    decision: str = ...
    rationale: str = ...
    decided_at: float = field(default_factory=time.time)
    consensus_level: float = ...

@dataclass
class CommitteeCharter:
    name: str
    purpose: str
    domain: str
    roles: list[CommitteeRole] = field(default_factory=list)
    decision_protocol: str = ...
    created_at: float = field(default_factory=time.time)
    version: str = ...

class Committee:
    charter: Incomplete
    metadata: dict[str, Any]
    def __init__(
        self,
        charter: CommitteeCharter | None = None,
        *,
        name: str = "",
        purpose: str = "",
        domain: str = "general",
        roles: list[CommitteeRole] | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> None: ...
    @property
    def name(self) -> str: ...
    @property
    def purpose(self) -> str: ...
    @property
    def roles(self) -> list[CommitteeRole]: ...
    def get_role(self, identifier: RoleType | str) -> CommitteeRole | None: ...
    def get_by_archetype(self, archetype: str) -> list[CommitteeRole]: ...
    def decision_makers(self) -> list[CommitteeRole]: ...
    def role_names(self) -> list[str]: ...
    def add_role(self, role: CommitteeRole) -> None: ...
    def deliberate(
        self, question: str, context: str = "", options: list[str] | None = None
    ) -> DeliberationResult: ...
    def record_decision(
        self,
        result: DeliberationResult,
        decision: str,
        rationale: str,
        perspectives: dict[str, str] | None = None,
    ) -> None: ...
    def get_decision_log(self) -> list[dict[str, Any]]: ...
    def summary(self) -> str: ...
    def to_markdown(self) -> str: ...
    @classmethod
    def create_standard(cls, project_name: str, purpose: str = "") -> Committee: ...

def make_product_committee() -> Committee: ...
def make_execution_committee() -> Committee: ...
def make_advisory_committee(domain: str = "general") -> Committee: ...

class CommitteeFactory:
    DOMAIN_PRESETS: dict[str, list[RoleType]]
    ROLE_DEFAULTS: dict[RoleType, dict[str, Any]]
    TEMPLATES: dict[str, Any]
    @classmethod
    def for_domain(
        cls, domain: str, goal: str = "", custom_roles: list[RoleType] | None = None
    ) -> Committee: ...
    @classmethod
    def from_config(cls, config: dict[str, Any]) -> Committee: ...
    @classmethod
    def list_domains(cls) -> list[str]: ...
    @classmethod
    def from_template(cls, template_name: str, **kwargs: Any) -> Committee: ...
    @classmethod
    def register_template(cls, name: str, factory_fn: Any) -> None: ...
    @classmethod
    def from_role_files(cls, role_dir: str | Path, name: str, purpose: str) -> Committee: ...
    @classmethod
    def full_committee(cls) -> Committee: ...
    @classmethod
    def product_committee(cls) -> Committee: ...
    @classmethod
    def execution_committee(cls) -> Committee: ...
    @classmethod
    def advisory_committee(cls, domain: str = "general") -> Committee: ...
