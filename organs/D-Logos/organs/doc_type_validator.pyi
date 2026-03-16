from pathlib import Path

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
from organs.D_Logos.organs.meta_validate_types import DocType as DocType
from organs.D_Logos.organs.meta_validate_types import ValidationIssue as ValidationIssue
from organs.D_Logos.organs.meta_validate_types import (
    ValidationIssueSeverity as ValidationIssueSeverity,
)

BaseMembrane = object

class DocTypeValidator(BaseMembrane):
    def __init__(self) -> None: ...
    REQUIRED_FRONTMATTER: list[str]
    VALID_STATUSES: set[str]
    VALID_LAYERS: set[str]
    SECTION_TYPE_MAP: dict[str, DocType]
    def validate_frontmatter(self, doc_path: Path, content: str) -> list[ValidationIssue]: ...
    def validate_filename(self, doc_path: Path) -> list[ValidationIssue]: ...
    def validate_placement(self, doc_path: Path, declared_type: str) -> list[ValidationIssue]: ...
