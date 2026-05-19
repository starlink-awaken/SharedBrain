from dataclasses import dataclass
from typing import Any, TypedDict

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

class KnowledgeEntity(TypedDict, total=False):
    entity_id: str
    entity_type: str
    name: str
    properties: dict[str, Any]

class KnowledgeRelation(TypedDict, total=False):
    relation_id: str
    relation_type: str
    source_entity: str
    target_entity: str
    properties: dict[str, Any]
    weight: float

class KnowledgePayload(TypedDict, total=False):
    entities: list[KnowledgeEntity]
    relations: list[KnowledgeRelation]

class MappingContext(TypedDict, total=False):
    confidence_boost: float
    domain_similarity: float

@dataclass
class EntityMapping:
    mapping_id: str
    source_entity_id: str
    target_entity_id: str
    source_type: str
    target_type: str
    confidence: float
    mapping_type: str
    metadata: dict[str, Any]

@dataclass
class RelationMapping:
    mapping_id: str
    source_relation_id: str
    target_relation_id: str
    source_type: str
    target_type: str
    confidence: float
    mapping_type: str
    metadata: dict[str, Any]

@dataclass
class MappingResult:
    mapping_id: str
    source_domain: str
    target_domain: str
    entity_mappings: int
    relation_mappings: int
    avg_confidence: float
    timestamp: float = ...

class MappingEngine(BaseMembrane):
    entity_mappings: dict[str, EntityMapping]
    relation_mappings: dict[str, RelationMapping]
    mapping_history: list[MappingResult]
    total_mappings: int
    total_entity_mappings: int
    total_relation_mappings: int
    def __init__(self, metadata_path: str) -> None: ...
    def create_mapping(
        self,
        source_domain: str,
        target_domain: str,
        source_knowledge: KnowledgePayload,
        target_knowledge: KnowledgePayload,
        mapping_type: str = "semantic",
        context: MappingContext | None = None,
    ) -> MappingResult: ...
    def get_mapping(self, mapping: MappingResult) -> dict[str, Any]: ...
    def get_statistics(self) -> dict[str, Any]: ...
    def ping(self) -> bool: ...
    def validate_internal_state(self) -> None: ...
