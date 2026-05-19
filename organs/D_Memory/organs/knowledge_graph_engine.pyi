from dataclasses import dataclass
from typing import TypeAlias

import numpy as np

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

JSONScalar: TypeAlias = str | int | float | bool | None
JSONValue: TypeAlias = JSONScalar | list["JSONValue"] | dict[str, "JSONValue"]
PropertiesMap: TypeAlias = dict[str, JSONValue]

@dataclass
class Entity:
    entity_id: str
    entity_type: str
    name: str
    properties: PropertiesMap
    embedding: np.ndarray | None = ...
    domain: str = ...
    created_at: float | None = ...
    updated_at: float | None = ...

@dataclass
class Relation:
    relation_id: str
    source_entity: str
    target_entity: str
    relation_type: str
    properties: PropertiesMap
    weight: float = ...
    confidence: float = ...
    created_at: float | None = ...
    updated_at: float | None = ...

@dataclass
class Triple:
    subject: str
    predicate: str
    object: str
    confidence: float = ...

class KnowledgeGraphEngine(BaseMembrane):
    entities: dict[str, Entity]
    relations: dict[str, Relation]
    entities_by_type: dict[str, set[str]]
    relations_by_type: dict[str, set[str]]
    entities_by_domain: dict[str, set[str]]
    total_entities: int
    total_relations: int
    def __init__(self, metadata_path: str) -> None: ...
    def add_entity(
        self,
        entity_id: str,
        entity_type: str,
        name: str,
        properties: PropertiesMap,
        embedding: np.ndarray | None = None,
        domain: str = "unknown",
    ) -> str: ...
    def add_relation(
        self,
        relation_id: str,
        source_entity: str,
        target_entity: str,
        relation_type: str,
        properties: PropertiesMap,
        weight: float = 1.0,
        confidence: float = 1.0,
    ) -> str: ...
    def get_entity(self, entity_id: str) -> Entity | None: ...
    def get_relation(self, relation_id: str) -> Relation | None: ...
    def query_entities(
        self,
        entity_type: str | None = None,
        domain: str | None = None,
        properties: PropertiesMap | None = None,
        limit: int = 100,
    ) -> list[Entity]: ...
    def query_relations(
        self,
        source_entity: str | None = None,
        target_entity: str | None = None,
        relation_type: str | None = None,
        min_confidence: float = 0.0,
        limit: int = 100,
    ) -> list[Relation]: ...
    def find_path(
        self,
        source_entity: str,
        target_entity: str,
        max_depth: int = 3,
        relation_types: list[str] | None = None,
    ) -> list[list[str]]: ...
    def get_statistics(self) -> dict[str, int]: ...
    def ping(self) -> bool: ...
    def validate_internal_state(self) -> bool: ...
