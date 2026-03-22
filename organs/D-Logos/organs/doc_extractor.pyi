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

class DeclarationType(Enum):
    COMPONENT = "component"
    INTERFACE = "interface"
    PROTOCOL = "protocol"
    CONFIG = "config"
    CONSTRAINT = "constraint"
    EVENT = "event"

class DeclarationStatus(Enum):
    DEFINED = "defined"
    DEPRECATED = "deprecated"
    PROPOSED = "proposed"

@dataclass
class Declaration:
    id: str
    type: DeclarationType
    status: DeclarationStatus
    source_file: Path
    line_number: int
    name: str
    description: str
    parent: str | None = ...
    parameters: list[dict] = field(default_factory=list)
    return_type: str | None = ...
    exceptions: list[str] = field(default_factory=list)
    triggers: list[dict] = field(default_factory=list)
    states: list[str] = field(default_factory=list)
    transitions: list[dict] = field(default_factory=list)
    constraints: list[str] = field(default_factory=list)
    tags: list[str] = field(default_factory=list)
    version: str | None = ...
    created: str | None = ...
    updated: str | None = ...
    raw_content: str = ...
    context_before: str = ...
    context_after: str = ...

@dataclass
class DocumentAST:
    source_file: Path
    declarations: list[Declaration]
    frontmatter: dict
    imports: list[str]
    references: list[str]

class DocStatementExtractor(BaseMembrane):
    declarations: list[Declaration]
    documents: list[DocumentAST]
    def __init__(self) -> None: ...
    def extract_from_directory(self, docs_dir: Path) -> list[DocumentAST]: ...
    def extract_from_file(self, file_path: Path) -> DocumentAST: ...
    def export_ast(self, output_path: Path): ...
