from dataclasses import dataclass, field
from pathlib import Path

from _typeshed import Incomplete

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
from organs.D_Memory.organs.nks.graph_store import CandidateEntity as CandidateEntity
from organs.D_Memory.organs.nks.graph_store import CandidateRelation as CandidateRelation

@dataclass
class CandidateEntity:
    entity_id: str
    name: str
    properties: dict = field(default_factory=dict)
    source_file: str = ...
    embedding: list[float] | None = ...

@dataclass
class CandidateRelation:
    source_id: str
    target_id: str
    relation_type: str
    properties: dict = field(default_factory=dict)
    confidence: float = ...
    source_file: str = ...

class BaseMembrane:
    def __init__(self, *args: object, **kwargs: object) -> None: ...

@dataclass
class TreeSitterExtractionResult:
    file_path: str
    language: str
    entities: list = field(default_factory=list)
    relations: list = field(default_factory=list)
    metadata: dict = field(default_factory=dict)
    error: str | None = ...
    @property
    def success(self) -> bool: ...

class TreeSitterExtractor(BaseMembrane):
    SUPPORTED_LANGUAGES: dict
    languages: Incomplete
    def __init__(self, *, languages: list[str] | None = None) -> None: ...
    def ping(self) -> bool: ...
    def extract_from_file(
        self, source_code: str, file_path: str, language: str
    ) -> TreeSitterExtractionResult: ...
    def extract(
        self, source_code: str, *, language: str = "python", file_path: str = "<string>"
    ) -> TreeSitterExtractionResult: ...
    def extract_file(self, file_path: str | Path) -> TreeSitterExtractionResult: ...
    def extract_batch(self, file_paths: list[str | Path]) -> list[TreeSitterExtractionResult]: ...
    def extract_source(
        self, source_code: str, language: str = "python"
    ) -> TreeSitterExtractionResult: ...
