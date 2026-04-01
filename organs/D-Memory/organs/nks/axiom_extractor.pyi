from dataclasses import dataclass, field

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

from .graph_store import CandidateEntity as CandidateEntity
from .graph_store import CandidateRelation as CandidateRelation

@dataclass
class AxiomExtractionResult:
    entities: list[CandidateEntity] = field(default_factory=list)
    relations: list[CandidateRelation] = field(default_factory=list)
    metadata: dict = field(default_factory=dict)

class AxiomExtractor(BaseMembrane):
    def __init__(self) -> None: ...
    def extract_from_axioms(self, content: str, source_file: str) -> AxiomExtractionResult: ...
    def ping(self) -> bool: ...
