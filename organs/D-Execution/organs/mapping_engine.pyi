from dataclasses import dataclass
from typing import Any

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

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
        source_knowledge: dict[str, Any],
        target_knowledge: dict[str, Any],
        mapping_type: str = "semantic",
        context: dict[str, Any] | None = None,
    ) -> MappingResult: ...
    def get_mapping(self, mapping: MappingResult) -> dict[str, Any]: ...
    def get_statistics(self) -> dict[str, Any]: ...
    def ping(self) -> bool: ...
    def validate_internal_state(self) -> None: ...
