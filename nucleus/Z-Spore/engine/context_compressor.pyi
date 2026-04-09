from typing import Any, Literal, overload

class ContextCompressor:
    DEFAULT_BUDGET: int
    token_budget: int
    graph: dict[str, Any]
    def __init__(
        self,
        graph: dict[str, Any] | None = None,
        graph_path: str = "support/docs/full_system.hifi.json",
        token_budget: int = ...,
    ) -> None: ...
    @overload
    def compress(
        self,
        context_or_seeds: dict[str, Any],
        depth: int = 0,
        *,
        budget: int | None = None,
    ) -> dict[str, Any]: ...
    @overload
    def compress(
        self,
        context_or_seeds: list[str],
        depth: int = 0,
        *,
        budget: Literal[None] = None,
    ) -> str | list[str]: ...
    @overload
    def compress(
        self,
        context_or_seeds: list[Any],
        depth: int = 0,
        *,
        budget: int | None = None,
    ) -> list[Any]: ...
    @overload
    def compress(
        self,
        context_or_seeds: str,
        depth: int = 0,
        *,
        budget: int | None = None,
    ) -> str: ...
    def validate_internal_state(self) -> bool: ...
