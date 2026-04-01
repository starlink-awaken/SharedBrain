from dataclasses import dataclass
from typing import Any

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

@dataclass
class MergeResult:
    merge_id: str
    source_branch_id: str
    target_branch_id: str
    status: str
    conflicts_resolved: int
    conflicts_remaining: int
    versions_merged: int
    timestamp: float

@dataclass
class KnowledgeVersion:
    version_id: str
    entity_id: str
    version: int
    content: dict[str, Any]
    parent_version: int | None
    created_by: str
    created_at: float
    metadata: dict[str, Any]

@dataclass
class Branch:
    branch_id: str
    name: str
    parent_branch_id: str | None
    created_at: float
    is_active: bool

@dataclass
class DiffResult:
    entity_id: str
    version_a: int
    version_b: int
    added: list[str]
    removed: list[str]
    modified: list[dict[str, Any]]

class VersionControl(BaseMembrane):
    versions: dict[str, list[KnowledgeVersion]]
    branches: dict[str, Branch]
    current_versions: dict[str, int]
    total_versions: int
    total_branches: int
    total_merges: int
    total_rollbacks: int
    def __init__(self, metadata_path: str) -> None: ...
    def create_version(
        self,
        entity_id: str,
        content: dict[str, Any],
        created_by: str = "system",
        metadata: dict[str, Any] | None = None,
        branch_id: str | None = None,
    ) -> str: ...
    def create_branch(
        self, name: str, parent_branch_id: str | None = None, from_version: int | None = None
    ) -> str: ...
    def merge_branch(
        self, source_branch_id: str, target_branch_id: str, merge_strategy: str = "auto"
    ) -> MergeResult: ...
    def get_statistics(self) -> dict[str, Any]: ...
    def get_version(self, entity_id: str, version: int) -> KnowledgeVersion | None: ...
    def get_current_version(self, entity_id: str) -> KnowledgeVersion | None: ...
    def get_all_versions(self, entity_id: str) -> list[KnowledgeVersion]: ...
    def rollback(self, entity_id: str, target_version: int, created_by: str = "system") -> bool: ...
    def calculate_diff(
        self, entity_id: str, version_a: int, version_b: int
    ) -> DiffResult | None: ...
    def ping(self) -> bool: ...
    def validate_internal_state(self) -> None: ...
