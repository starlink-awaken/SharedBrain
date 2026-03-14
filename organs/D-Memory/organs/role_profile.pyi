from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any

class RoleType(Enum):
    ARCHITECT = 'architect'
    DEVELOPER = 'developer'
    ANALYST = 'analyst'
    TESTER = 'tester'
    OPERATOR = 'operator'
    MANAGER = 'manager'
    CUSTOM = 'custom'

@dataclass
class Personality:
    traits: list[str]
    communication_style: str
    decision_making: str
    expertise_areas: list[str]
    work_style: str
    def to_dict(self) -> dict[str, Any]: ...

@dataclass
class Permissions:
    access_level: int
    allowed_operations: list[str]
    resource_quota: dict[str, int]
    domain_access: list[str]
    def to_dict(self) -> dict[str, Any]: ...

@dataclass
class RoleState:
    current_task: str | None
    active_worker: str | None
    last_active: datetime
    session_count: int
    status: str
    def to_dict(self) -> dict[str, Any]: ...

@dataclass
class RoleProfile:
    role_id: str
    name: str
    type: RoleType
    version: str
    created_at: datetime
    updated_at: datetime
    personality: Personality
    permissions: Permissions
    state: RoleState
    metadata: dict[str, Any] = field(default_factory=dict)
    def to_dict(self) -> dict[str, Any]: ...
    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> RoleProfile: ...
    def validate(self) -> bool: ...
