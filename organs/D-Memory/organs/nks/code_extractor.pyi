from dataclasses import dataclass, field

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

from .graph_store import CandidateEntity as CandidateEntity
from .graph_store import CandidateRelation as CandidateRelation

@dataclass
class CodeExtractionResult:
    entities: list[CandidateEntity] = field(default_factory=list)
    relations: list[CandidateRelation] = field(default_factory=list)
    metadata: dict = field(default_factory=dict)

class CodeExtractor(BaseMembrane):
    def __init__(self) -> None: ...
    def extract_from_python(self, content: str, source_file: str) -> CodeExtractionResult: ...
    def ping(self) -> bool: ...
