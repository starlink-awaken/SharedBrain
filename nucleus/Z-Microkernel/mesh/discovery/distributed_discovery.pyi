from typing import Any

from _typeshed import Incomplete

from nucleus.Z_Microkernel.infrastructure.storage.persistence_provider import (
    PersistenceProvider as PersistenceProvider,
)
from nucleus.Z_Microkernel.organs.paths import ProjectPaths as ProjectPaths

class DistributedDiscovery:
    REGISTRY_DB: Incomplete
    node_id: Incomplete
    db_path: Incomplete
    def __init__(self, node_id: str | None = None) -> None: ...
    def _init_db(self) -> None: ...
    def register(
        self,
        uri: str,
        endpoint: str,
        capabilities: dict[str, Any] | None = None,
        load_score: float = 0.0,
    ) -> None: ...
    def lookup(self, uri: str) -> list[dict[str, Any]]: ...

Discovery: Incomplete
