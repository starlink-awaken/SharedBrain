from dataclasses import dataclass, field
from enum import Enum

from _typeshed import Incomplete

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

class AccessLevel(Enum):
    NONE = 0
    READ = 1
    WRITE = 2
    ADMIN = 3

@dataclass
class Role:
    role_name: str
    access_level: AccessLevel
    allowed_paths: list[str] = field(default_factory=list)
    allowed_operations: list[str] = field(default_factory=list)
    constraints: dict = field(default_factory=dict)

@dataclass
class PolicyRule:
    rule_id: str
    rule_type: str
    description: str
    pattern: str
    action: str
    target_paths: list[str] = field(default_factory=list)
    metadata: dict = field(default_factory=dict)

@dataclass
class AccessRequest:
    requester_role: str
    operation: str
    target_path: str
    context: dict = field(default_factory=dict)

@dataclass
class AccessDecision:
    allowed: bool
    reason: str
    rule_id: str | None = ...
    access_level: AccessLevel = ...
    metadata: dict = field(default_factory=dict)

class SOULParser(BaseMembrane):
    rules: list[PolicyRule]
    def __init__(self) -> None: ...
    def parse_rule_block(self, content: str) -> list[PolicyRule]: ...
    def parse_rbac_section(self, content: str) -> dict[str, Role]: ...

class PolicyEngine(BaseMembrane):
    parser: Incomplete
    rules: list[PolicyRule]
    roles: dict[str, Role]
    soul_path: Incomplete
    def __init__(self, soul_path: str | None = None) -> None: ...
    def add_rule(self, rule: PolicyRule) -> None: ...
    def add_role(self, role: Role) -> None: ...
    def authorize(self, request: AccessRequest) -> AccessDecision: ...
    def check_file_access(
        self, requester_role: str, operation: str, file_path: str
    ) -> AccessDecision: ...
    def check_graph_access(
        self, requester_role: str, operation: str, entity_id: str | None = None
    ) -> AccessDecision: ...
    def get_policies_summary(self) -> dict: ...
    def ping(self) -> bool: ...
