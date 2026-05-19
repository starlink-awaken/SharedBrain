from dataclasses import dataclass, field
from typing import Any, Protocol

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

__all__ = ["UnifiedMemoryAPI", "MemoryItem", "QueryResult"]

@dataclass
class MemoryItem:
    content: str
    source: str
    score: float = ...
    metadata: dict[str, Any] = field(default_factory=dict)
    def dedup_key(self) -> str: ...

@dataclass
class QueryResult:
    items: list[MemoryItem]
    sources: list[str]
    total: int
    elapsed_ms: float

class _SubsystemProtocol(Protocol):
    def keyword_search(self, q: str, limit: int) -> list[dict]: ...
    def query(self, q: str, limit: int) -> list[dict]: ...

class UnifiedMemoryAPI(BaseMembrane):
    DEFAULT_LIMIT: int
    def __init__(
        self,
        holo_memory: _SubsystemProtocol | None = None,
        fact_graph: _SubsystemProtocol | None = None,
        nks_query_engine: _SubsystemProtocol | None = None,
    ) -> None: ...
    async def query(
        self, q: str, memory_types: list[str] | None = None, limit: int = ...
    ) -> QueryResult: ...
    def query_sync(
        self, q: str, memory_types: list[str] | None = None, limit: int = ..., timeout: float = 30.0
    ) -> QueryResult: ...
    def health_check(self) -> dict: ...
    async def store(
        self,
        key: str,
        value: str,
        importance: float = 0.5,
        ttl: float = 3600.0,
        sacred: bool = False,
        tags: list[str] | None = None,
    ) -> None: ...
    async def update(
        self,
        key: str,
        value: str,
        importance: float = 0.5,
        ttl: float = 3600.0,
        sacred: bool = False,
        tags: list[str] | None = None,
    ) -> None: ...
    async def forget(self, key: str) -> bool: ...
    async def consolidate(self, key: str) -> bool: ...
    async def consolidate_all(self) -> None: ...
