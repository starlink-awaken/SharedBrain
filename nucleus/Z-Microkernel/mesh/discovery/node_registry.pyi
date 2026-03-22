from typing import Any

from _typeshed import Incomplete

from nucleus.Z_Microkernel.membrane.base_membrane import BaseMembrane
from nucleus.Z_Microkernel.organs.paths import ProjectPaths as ProjectPaths

logger: Incomplete

class NodeRegistry(BaseMembrane):
    db_path: Incomplete
    def __init__(self, db_path: str | None = None) -> None: ...
    def register_node(
        self, node_id: str, ip: str, port: int, capabilities: dict[str, Any], verified: bool = False
    ) -> None: ...
    def unregister_node(self, node_id: str) -> None: ...
    def get_active_nodes(self) -> list[dict[str, Any]]: ...
    def validate_internal_state(self) -> bool: ...

def get_node_registry() -> NodeRegistry: ...

Registry: Incomplete

def __getattr__(name: str) -> object: ...
