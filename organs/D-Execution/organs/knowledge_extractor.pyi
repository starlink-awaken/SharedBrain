from dataclasses import dataclass
from typing import Any

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

@dataclass
class ExtractedEntity:
    entity_id: str
    name: str
    type: str
    properties: dict[str, Any]
    confidence: float = ...
    context: dict[str, Any] | None = ...

@dataclass
class ExtractedRelation:
    relation_id: str
    source: str
    target: str
    type: str
    properties: dict[str, Any]
    confidence: float = ...
    context: dict[str, Any] | None = ...

@dataclass
class ExtractedPattern:
    pattern_id: str
    name: str
    description: str
    examples: list[dict[str, Any]]
    confidence: float = ...

class KnowledgeExtractor(BaseMembrane):
    extraction_history: list[dict[str, Any]]
    total_extractions: int
    total_entities: int
    total_relations: int
    total_patterns: int
    def __init__(self, metadata_path: str) -> None: ...
    def extract_from_text(
        self, text: str, source_domain: str, entity_types: list[str] | None = None
    ) -> dict[str, Any]: ...
    def get_statistics(self) -> dict[str, Any]: ...
    def ping(self) -> bool: ...
    def validate_internal_state(self) -> None: ...
