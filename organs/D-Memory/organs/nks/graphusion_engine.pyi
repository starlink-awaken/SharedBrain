import time
from collections.abc import Callable as Callable
from dataclasses import dataclass, field

from _typeshed import Incomplete

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

from .graph_store import CandidateEntity as CandidateEntity
from .graph_store import CandidateRelation as CandidateRelation
from .graph_store import Entity as Entity
from .graph_store import GraphStore as GraphStore
from .graph_store import Relation as Relation

@dataclass
class FusionResult:
    entities_merged: int = ...
    entities_created: int = ...
    relations_merged: int = ...
    relations_created: int = ...
    conflicts_resolved: int = ...
    duration_seconds: float = ...
    metadata: dict = field(default_factory=dict)

@dataclass
class ConflictResolution:
    conflict_type: str
    item_id: str
    description: str
    resolution: str
    timestamp: float = field(default_factory=time.time)

class EntityMatcher(BaseMembrane):
    @staticmethod
    def exact_name_match(candidate: CandidateEntity, canonical: Entity) -> float: ...
    @staticmethod
    def fuzzy_name_match(
        candidate: CandidateEntity, canonical: Entity, threshold: float = 0.8
    ) -> float: ...
    @staticmethod
    def embedding_similarity(
        candidate: CandidateEntity, canonical: Entity, threshold: float = 0.85
    ) -> float: ...

class GraphusionEngine(BaseMembrane):
    graph_store: Incomplete
    matcher: Incomplete
    def __init__(self, graph_store: GraphStore) -> None: ...
    def find_best_match(
        self, candidate: CandidateEntity, match_strategies: list[Callable] | None = None
    ) -> Entity | None: ...
    def merge_entity(self, candidate: CandidateEntity, canonical: Entity) -> Entity: ...
    def create_canonical_entity(self, candidate: CandidateEntity) -> Entity: ...
    def resolve_relation(
        self, candidate: CandidateRelation, entity_id_map: dict[str, str]
    ) -> Relation | None: ...
    def fuse(
        self,
        source_file: str | None = None,
        match_strategies: list[Callable] | None = None,
        verbose: bool = False,
    ) -> FusionResult: ...
    def fuse_batch(
        self,
        candidates: list[CandidateEntity],
        relations: list[CandidateRelation],
        match_strategies: list[Callable] | None = None,
    ) -> FusionResult: ...
    def ping(self) -> bool: ...
