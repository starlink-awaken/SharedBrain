from dataclasses import dataclass

__all__ = ["RetrospectiveEntry", "RetrospectiveEngine"]

@dataclass
class RetrospectiveEntry:
    id: str
    iteration_id: str
    what_worked: list[str]
    what_failed: list[str]
    lessons: list[str]
    recommendations: list[str]
    created_at: str

class RetrospectiveEngine:
    def __init__(self, db_path: str | None = None) -> None: ...
    def record(
        self,
        iteration_id: str,
        what_worked: list[str],
        what_failed: list[str],
        lessons: list[str],
        recommendations: list[str],
    ) -> RetrospectiveEntry: ...
    def get(self, entry_id: str) -> RetrospectiveEntry | None: ...
    def list_recent(self, limit: int = 10) -> list[RetrospectiveEntry]: ...
    def search(self, query: str) -> list[RetrospectiveEntry]: ...
    def generate_summary(self, limit: int = 5) -> dict: ...
