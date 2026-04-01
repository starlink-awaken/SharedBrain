from dataclasses import dataclass
from typing import Any

@dataclass
class EvolutionSnapshot:
    id: str
    snapshot_at: str
    archetype_count: int
    knowledge_entries: int
    gate_reviews_passed: int
    gate_reviews_total: int
    success_rate: float
    cognitive_loop_iterations: int
    adr_count: int
    freshness_avg: float
    def to_dict(self) -> dict[str, Any]: ...

class EvolutionMetrics:
    def __init__(self, db_path: str | None = None) -> None: ...
    def take_snapshot(self) -> EvolutionSnapshot: ...
    def get_snapshots(self, limit: int = 10) -> list[EvolutionSnapshot]: ...
    def get_latest(self) -> EvolutionSnapshot | None: ...
    def compute_growth_rate(self) -> dict[str, float]: ...
    def summary(self) -> dict[str, Any]: ...
