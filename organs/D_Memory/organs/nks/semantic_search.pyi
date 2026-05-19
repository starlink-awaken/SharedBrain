from dataclasses import dataclass, field

import numpy as np
from _typeshed import Incomplete

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

from .graph_store import Entity as Entity
from .graph_store import GraphStore as GraphStore

HAS_SENTENCE_TRANSFORMERS: bool

class BaseMembrane:
    def __init__(self, *args: object, **kwargs: object) -> None: ...

@dataclass
class SearchResult:
    entity: Entity
    vector_score: float
    graph_score: float = ...
    popularity_score: float = ...
    final_score: float = ...
    explanation: dict = field(default_factory=dict)
    def to_dict(self) -> dict[str, object]: ...

def set_memory_bound(
    cache: object, entity_id: str, content_hash: str, vec: np.ndarray
) -> None: ...

class EmbeddingCache(BaseMembrane):
    max_memory_entries: Incomplete
    cache_path: Incomplete
    def __init__(
        self, cache_path: str | None = None, max_memory_entries: int = 1000, **kwargs: object
    ) -> None: ...
    def get(self, entity: Entity) -> np.ndarray | None: ...
    def set(self, entity: Entity, embedding: np.ndarray) -> None: ...
    def get_stats(self) -> dict: ...
    def ping(self) -> bool: ...

class EmbeddingManager(BaseMembrane):
    cache: Incomplete
    model_name: Incomplete
    def __init__(
        self,
        model_name: str = "all-MiniLM-L6-v2",
        cache: EmbeddingCache | None = None,
        **kwargs: object
    ) -> None: ...
    @property
    def is_available(self) -> bool: ...
    @property
    def vector_dimension(self) -> int: ...
    def embed_entity(self, entity: Entity, force_refresh: bool = False) -> np.ndarray: ...
    def embed_query(self, query: str) -> np.ndarray: ...
    @staticmethod
    def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float: ...
    def get_stats(self) -> dict[str, object]: ...

class SemanticSearchEngine(BaseMembrane):
    graph_store: Incomplete
    embedding_manager: Incomplete
    weights: Incomplete
    def __init__(
        self,
        graph_store: GraphStore | None = None,
        embedding_manager: EmbeddingManager | None = None,
        weights: dict[str, float] | None = None,
        **kwargs: object,
    ) -> None: ...
    def ping(self) -> bool: ...
    def get_stats(self) -> dict: ...
    def search(
        self,
        query: str,
        top_k: int = 10,
        entity_types: list[str] | None = None,
        min_score: float = 0.0,
        expand_graph: bool = True,
        **kwargs: object,
    ) -> list[SearchResult]: ...
    def precompute_embeddings(self) -> dict: ...

def create_semantic_search_engine(
    db_path: str | None = None, cache_path: str | None = None, **kwargs: object
) -> SemanticSearchEngine: ...
def quick_search(
    query: str, documents: list[str], top_k: int = 5, **kwargs: object
) -> list[SearchResult]: ...
