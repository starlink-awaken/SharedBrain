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

class AlignmentSeverity(Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"

class AlignmentCategory(Enum):
    API_MISMATCH = "api_mismatch"
    PARAM_MISMATCH = "param_mismatch"
    RETURN_TYPE_MISMATCH = "return_type_mismatch"
    DOC_OUTDATED = "doc_outdated"
    IMPLEMENTATION_MISSING = "implementation_missing"
    DOC_ERROR = "doc_error"
    EXTRA_IMPLEMENTATION = "extra_implementation"
    INDEX_ORPHAN = "index_orphan"
    INDEX_GHOST = "index_ghost"
    DOC_STALE = "doc_stale"

@dataclass
class AlignmentIssue:
    id: str
    category: AlignmentCategory
    severity: AlignmentSeverity
    doc_source: Path | None = ...
    doc_line: int | None = ...
    code_source: Path | None = ...
    code_line: int | None = ...
    declaration_name: str = ...
    description: str = ...
    suggestion: str = ...
    param_diffs: list[dict] = field(default_factory=list)
    return_diff: str | None = ...

@dataclass
class ScanResult:
    doc_ast_path: Path
    impl_manifest_path: Path
    doc_count: int
    code_entity_count: int
    scan_time: float

@dataclass
class EnhancedDiffReport:
    total_declarations: int
    total_entities: int
    matched_count: int
    unmatched_doc_count: int
    alignment_rate: float
    diff_type_a: int
    diff_type_b: int
    diff_type_c: int
    diff_type_d: int
    issues: list[AlignmentIssue]
    by_severity: dict[str, int]
    by_category: dict[str, int]
    recommendations: list[dict]

class AlignmentEngine(BaseMembrane):
    root: Incomplete
    output_dir: Incomplete
    def __init__(self, root: Path = ...) -> None: ...
    def health_check(self) -> dict: ...
    def scan(
        self,
        docs_dir: Path | None = None,
        code_dir: Path | None = None,
        skip_docs: bool = False,
        skip_code: bool = False,
        requesting_agent: str | None = None,
    ) -> ScanResult: ...
    def analyze(
        self, doc_ast_path: Path | None = None, impl_manifest_path: Path | None = None
    ) -> EnhancedDiffReport: ...
    def generate_report(
        self,
        output_path: Path,
        format: str = "markdown",
        enhanced_report: EnhancedDiffReport | None = None,
    ) -> None: ...
    def verify(self, threshold: float = 90.0, fail_on: str = "type_b") -> bool: ...

class IndexAuditor(BaseMembrane):
    def audit(self, docs_root: Path, index_path: Path) -> list[AlignmentIssue]: ...

class DocFreshnessScanner(BaseMembrane):
    def __init__(self, state_dir: Path | None = None) -> None: ...
    def compute_hash(self, path: Path) -> str: ...
    def scan(self, docs_root: Path, cache_path: Path | None = None) -> list[AlignmentIssue]: ...
