from typing import Any

from _typeshed import Incomplete

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
from organs.D_Memory.organs.fact_graph import FactGraph as FactGraph
from organs.D_Memory.organs.holo_memory import HoloMemory as HoloMemory

class BaseMembrane:
    def __init__(self, metadata_path: str = "unknown", **kwargs: object) -> None: ...
    def validate_internal_state(self) -> bool: ...

class HoloMemoryAPI(BaseMembrane):
    hot_memory: Incomplete
    warm_db_path: Incomplete
    cold_memory: Incomplete
    def __init__(
        self,
        hot_db_path: str | None = None,
        warm_db_path: str | None = None,
        cold_db_path: str | None = None,
    ) -> None: ...
    def store_hot(
        self,
        key: str,
        value: str,
        *,
        importance: float = 0.5,
        tags: list[str] | None = None,
        sacred: bool = False,
    ) -> None: ...
    def store_warm(
        self,
        key: str,
        value: str,
        *,
        tags: list[str] | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> None: ...
    def record_fact(
        self,
        subject: str,
        predicate: str,
        object_value: str,
        metadata: dict[str, Any] | None = None,
    ) -> str: ...
    def promote_to_warm(self, key: str) -> bool: ...
    def recall(self, key: str) -> dict[str, Any] | None: ...
    def search(self, query: str, limit: int = 10) -> list[dict[str, Any]]: ...
    def get_stats(self) -> dict[str, int]: ...
    def health_check(self) -> dict[str, Any]: ...
