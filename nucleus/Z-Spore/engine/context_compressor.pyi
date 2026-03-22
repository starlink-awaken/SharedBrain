from typing import Any

from _typeshed import Incomplete

class ContextCompressor:
    DEFAULT_BUDGET: int
    token_budget: int
    graph: Incomplete
    def __init__(
        self,
        graph: dict[str, Any] | None = None,
        graph_path: str = "support/docs/full_system.hifi.json",
        token_budget: int = ...,
    ) -> None: ...
    def compress(
        self, context_or_seeds: dict | list | str, depth: int = 0, *, budget: int | None = None
    ) -> dict | list | str: ...
    def validate_internal_state(self) -> bool: ...
