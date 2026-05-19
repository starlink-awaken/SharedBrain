import time
from dataclasses import dataclass, field
from typing import Any

from _typeshed import Incomplete

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

from .graph_store import Entity as Entity
from .graph_store import Relation as Relation
from .query_engine import CallGraphNode as CallGraphNode
from .query_engine import CentralityScore as CentralityScore
from .query_engine import GraphQueryEngine as GraphQueryEngine
from .query_engine import PathResult as PathResult

@dataclass
class CacheEntry:
    key: str
    result: object
    created_at: float
    ttl: float
    access_count: int = ...
    last_accessed: float = field(default_factory=time.time)
    entity_tags: set[str] = field(default_factory=set)
    relation_tags: set[str] = field(default_factory=set)
    size_bytes: int = ...
    def is_expired(self) -> bool: ...
    def touch(self) -> None: ...
    @property
    def age_seconds(self) -> float: ...

class QueryCache(BaseMembrane):
    default_ttl: Incomplete
    max_size: Incomplete
    cleanup_interval: Incomplete
    def __init__(
        self, default_ttl: float = 300.0, max_size: int = 1000, cleanup_interval: float = 60.0
    ) -> None: ...
    def get(self, key: str) -> object | None: ...
    def set(
        self,
        key: str,
        result: object,
        ttl: float | None = None,
        entity_tags: set[str] | None = None,
        relation_tags: set[str] | None = None,
    ) -> None: ...
    def invalidate(
        self, entity_ids: list[str] | None = None, relation_ids: list[str] | None = None
    ) -> int: ...
    def invalidate_pattern(self, pattern: str) -> int: ...
    def invalidate_all(self) -> None: ...
    def get_stats(self) -> dict[str, Any]: ...
    def ping(self) -> bool: ...
    def generate_cache_key(self, query_type: str, **kwargs: object) -> str: ...

class CachingQueryEngine(BaseMembrane):
    TTL_CONFIG: dict[str, float]
    engine: Incomplete
    cache: Incomplete
    default_bypass: Incomplete
    def __init__(
        self, engine: GraphQueryEngine, cache: QueryCache, default_bypass: bool = False
    ) -> None: ...
    def find_paths(
        self,
        source_id: str,
        target_id: str,
        max_depth: int = 5,
        relation_types: list[str] | None = None,
        max_paths: int = 10,
        bypass_cache: bool = False,
    ) -> list[PathResult]: ...
    def find_shortest_path(
        self,
        source_id: str,
        target_id: str,
        max_depth: int = 10,
        relation_types: list[str] | None = None,
        bypass_cache: bool = False,
    ) -> PathResult | None: ...
    def get_call_graph(
        self,
        function_id: str,
        depth: int = 2,
        direction: str = "both",
        relation_types: list[str] | None = None,
        bypass_cache: bool = False,
    ) -> dict[str, CallGraphNode]: ...
    def get_call_chain(
        self, caller_id: str, callee_id: str, max_depth: int = 10, bypass_cache: bool = False
    ) -> list[str] | None: ...
    def find_orphans(
        self,
        entity_types: list[str] | None = None,
        exclude_patterns: list[str] | None = None,
        bypass_cache: bool = False,
    ) -> list[Entity]: ...
    def find_leaf_functions(self, bypass_cache: bool = False) -> list[Entity]: ...
    def find_entry_points(self, bypass_cache: bool = False) -> list[Entity]: ...
    def get_centrality_scores(
        self, top_n: int = 50, entity_types: list[str] | None = None, bypass_cache: bool = False
    ) -> list[CentralityScore]: ...
    def get_most_connected(
        self, top_n: int = 10, bypass_cache: bool = False
    ) -> list[CentralityScore]: ...
    def find_cycles(
        self,
        start_id: str,
        max_depth: int = 10,
        relation_types: list[str] | None = None,
        bypass_cache: bool = False,
    ) -> list[PathResult]: ...
    def get_neighbors(
        self,
        entity_id: str,
        direction: str = "both",
        relation_types: list[str] | None = None,
        bypass_cache: bool = False,
    ) -> list[tuple[Entity, Relation]]: ...
    def get_common_neighbors(
        self, entity_id1: str, entity_id2: str, bypass_cache: bool = False
    ) -> list[Entity]: ...
    def export_subgraph(
        self, center_id: str, depth: int = 2, direction: str = "both", bypass_cache: bool = False
    ) -> dict[str, Any]: ...
    def invalidate_entity(self, entity_id: str) -> int: ...
    def invalidate_relation(self, relation_id: str) -> int: ...
    def invalidate_entities(self, entity_ids: list[str]) -> int: ...
    def get_cache_stats(self) -> dict[str, Any]: ...
    def ping(self) -> bool: ...
