from typing import Any

from _typeshed import Incomplete

from nucleus.Z_Microkernel.membrane.base_membrane import BaseMembrane
from nucleus.Z_Microkernel.organs.context_compressor import ContextCompressor as ContextCompressor
from nucleus.Z_Microkernel.organs.paths import ProjectPaths as ProjectPaths
from nucleus.Z_Microkernel.organs.vector_indexer import VectorIndexer as VectorIndexer
from nucleus.Z_Microkernel.utilities.sqlite_utils import managed_connection as managed_connection

class _HubProxy(BaseMembrane):
    def __getattr__(self, name: str) -> Any: ...

Hub: Incomplete

class CognitiveGateway(BaseMembrane):
    db_path: Incomplete
    def __init__(self, db_path: str | None = None) -> None: ...
    def initialize(self) -> None: ...
    def call(
        self,
        prompt: str,
        iq_req: float = 5.0,
        spec: str = "general",
        seed_node_ids: list[str] | None = None,
        **kwargs: Any,
    ) -> dict[str, Any]: ...
    def validate_internal_state(self) -> bool: ...

Gateway: Incomplete
