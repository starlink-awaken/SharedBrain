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
    def call(self, *a: object, **kw: object) -> object: ...
    @property
    def status(self) -> object: ...
    @status.setter
    def status(self, v: object) -> None: ...

class DiffType(Enum):
    TYPE_A = "type_a"
    TYPE_B = "type_b"
    TYPE_C = "type_c"
    TYPE_D = "type_d"

class MatchConfidence(Enum):
    EXACT = "exact"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    NO_MATCH = "no_match"

@dataclass
class MatchResult:
    doc_declaration_id: str
    doc_declaration_type: str
    doc_source: str
    doc_line: int
    code_entity_id: str | None = ...
    code_entity_type: str | None = ...
    code_source: str | None = ...
    code_line: int | None = ...
    confidence: MatchConfidence = ...
    match_reason: str = ...
    diff_type: DiffType | None = ...
    diff_description: str = ...
    param_mismatch: list[str] = field(default_factory=list)
    return_type_mismatch: str | None = ...
    missing_methods: list[str] = field(default_factory=list)
    extra_methods: list[str] = field(default_factory=list)

@dataclass
class DiffReport:
    total_declarations: int
    total_entities: int
    matched_count: int
    unmatched_doc_count: int
    unmatched_code_count: int
    diff_type_a: int
    diff_type_b: int
    diff_type_c: int
    diff_type_d: int
    matches: list[MatchResult]
    recommendations: list[dict]

class DiffAnalyzer(BaseMembrane):
    matches: list[MatchResult]
    def __init__(self) -> None: ...
    def analyze(self, doc_ast_path: Path, impl_manifest_path: Path) -> DiffReport: ...
    def export_report(self, report: DiffReport, output_path: Path) -> None: ...
