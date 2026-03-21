from typing import Any, Protocol

class ConflictArbitrator(Protocol):
    """Protocol stub for ConflictArbitrator — concrete impl lives in D-Execution."""

    def resolve(self, conflict: dict[str, Any]) -> dict[str, Any]: ...
    def evaluate(self, candidates: list[dict[str, Any]]) -> dict[str, Any]: ...


__all__ = ['ConflictArbitrator']
