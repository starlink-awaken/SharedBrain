from enum import StrEnum
from typing import Any

from _typeshed import Incomplete
from pydantic import BaseModel

class PlatformType(StrEnum):
    IDE = "IDE"
    CLI = "CLI"
    PLUGIN = "PLUGIN"
    ASYNC = "ASYNC"
    CHAT = "CHAT"
    MOBILE = "MOBILE"
    ANY = "ANY"

class Layer(StrEnum):
    L0 = "L0"
    L1 = "L1"
    L2 = "L2"
    L3 = "L3"
    L4 = "L4"

class PermissionLevel(StrEnum):
    OWN = "OWN"
    GRD = "GRD"
    OPR = "OPR"
    CTR = "CTR"
    RDR = "RDR"

class BaseWorkerProfile(BaseModel):
    model_config: Incomplete
    worker_id: str
    role_type: str
    layer: Layer
    version: str
    status: str
    platform_type: PlatformType
    carrier: str | None
    trust_score: int
    can_access: str
    can_operate: list[str]
    cannot_do: str
    max_parallel_tasks: int
    task_scales: list[str]
    supported_tasks: list[str]
    quality_level: str
    delivery_format: str
    meta_rules: list[str]
    protocol_t_level: str
    archetype: str | None
    reports_to: str | None
    capabilities: dict[str, int] | None
    reasoning_interface: str
    reasoning_config: dict[str, Any]
    def to_json(self) -> str: ...
    def to_dict(self) -> dict[str, Any]: ...

class ClaudeWorkerProfile(BaseWorkerProfile):
    worker_id: str
    carrier: str | None
    trust_score: int
    platform_type: PlatformType
    capabilities: dict[str, int] | None
    archetype: str | None
    reports_to: str | None

class KiroWorkerProfile(BaseWorkerProfile):
    worker_id: str
    carrier: str | None
    trust_score: int
    platform_type: PlatformType
    capabilities: dict[str, int] | None
    archetype: str | None
    reports_to: str | None

class GeminiWorkerProfile(BaseWorkerProfile):
    worker_id: str
    carrier: str | None
    trust_score: int
    platform_type: PlatformType
    capabilities: dict[str, int] | None
    archetype: str | None
    reports_to: str | None

class OpenCodeWorkerProfile(BaseWorkerProfile):
    worker_id: str
    carrier: str | None
    trust_score: int
    platform_type: PlatformType
    capabilities: dict[str, int] | None
    archetype: str | None
    reports_to: str | None

class GenericWorkerProfile(BaseWorkerProfile):
    worker_id: str
    platform_type: PlatformType
    trust_score: int
    capabilities: dict[str, int] | None
    archetype: str | None
    task_scales: list[str]
    max_parallel_tasks: int

WORKER_REGISTRY: dict[str, type[BaseWorkerProfile]]

def get_worker_profile(worker_id: str, overrides: dict[str, Any] | None = None) -> BaseWorkerProfile: ...
