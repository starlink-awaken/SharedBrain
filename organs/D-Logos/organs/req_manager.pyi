from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path

from _typeshed import Incomplete

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

class BaseMembrane:
    metadata_path: Incomplete
    organ_name: Incomplete
    organ_id: str
    def __init__(self, metadata_path: str = "unknown") -> None: ...
    def initialize(self) -> None: ...
    def shutdown(self) -> None: ...
    def call(self, *a, **kw): ...
    @property
    def status(self): ...
    @status.setter
    def status(self, v) -> None: ...

class RequirementStatus(Enum):
    DRAFT = "draft"
    REVIEW = "review"
    APPROVED = "approved"
    IMPLEMENTING = "implementing"
    IMPLEMENTED = "implemented"
    ARCHIVED = "archived"

class RequirementType(Enum):
    FUNCTIONAL = "functional"
    NON_FUNCTIONAL = "non_functional"
    TECHNICAL = "technical"
    BUSINESS = "business"

@dataclass
class Requirement:
    id: str
    title: str
    type: RequirementType
    status: RequirementStatus
    description: str
    acceptance_criteria: list[str] = field(default_factory=list)
    created_at: float = field(default_factory=Incomplete)
    updated_at: float = field(default_factory=Incomplete)
    author: str | None = ...
    priority: str = ...
    parent_id: str | None = ...
    child_ids: list[str] = field(default_factory=list)
    related_code_entities: list[str] = field(default_factory=list)
    related_tests: list[str] = field(default_factory=list)
    source_file: Path | None = ...
    source_line: int | None = ...

@dataclass
class TraceabilityMatrix:
    requirements: list[Requirement]
    code_links: dict[str, list[str]]
    test_links: dict[str, list[str]]
    coverage: float

class RequirementManager(BaseMembrane):
    root: Incomplete
    requirements: dict[str, Requirement]
    requirements_dir: Incomplete
    def __init__(self, root: Path) -> None: ...
    def health_check(self) -> dict: ...
    def describe(self) -> dict: ...
    def heartbeat(self) -> dict: ...
    def create_requirement(
        self,
        title: str,
        req_type: RequirementType,
        description: str,
        author: str | None = None,
        priority: str = "P2",
    ) -> Requirement: ...
    def update_requirement(self, req_id: str, **kwargs) -> Requirement | None: ...
    def link_to_code(self, req_id: str, code_entity: str) -> bool: ...
    def link_to_test(self, req_id: str, test_id: str) -> bool: ...
    def change_status(self, req_id: str, new_status: RequirementStatus) -> Requirement | None: ...
    def analyze_impact(self, req_id: str) -> dict: ...
    def get_traceability_matrix(self) -> TraceabilityMatrix: ...
    def extract_from_markdown(self, md_file: Path) -> list[Requirement]: ...
    def export_json(self, output_path: Path): ...
    def load_requirements(self) -> None: ...
    def save_requirements(self) -> None: ...
