from dataclasses import dataclass
from typing import Any

from _typeshed import Incomplete

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

@dataclass
class SyncNode:
    node_id: str
    role: str
    term: int
    voted_for: str | None
    log: list[dict[str, Any]]
    commit_index: int
    last_applied: int
    next_index: dict[str, int]
    match_index: dict[str, int]
    last_heartbeat: float = ...

@dataclass
class Conflict:
    conflict_id: str
    type: str
    entity_id: str
    existing_data: dict[str, Any]
    new_data: dict[str, Any]
    resolved: bool = ...
    resolution: str = ...
    timestamp: float = ...

@dataclass
class SyncResult:
    sync_id: str
    source_domain: str
    target_domain: str
    status: str
    conflicts_resolved: int
    conflicts_remaining: int
    entities_synced: int
    relations_synced: int
    timestamp: float = ...
    consensus_achieved: bool = ...

class SyncEngine(BaseMembrane):
    node: SyncNode
    conflicts: dict[str, Conflict]
    sync_history_list: list[SyncResult]
    total_syncs: int
    total_conflicts: int
    total_resolutions: int
    election_timeout: float
    heartbeat_interval: float
    last_heartbeat_time: Incomplete
    def __init__(self, metadata_path: str) -> None: ...
    def sync_knowledge(
        self,
        source_domain: str,
        target_domain: str,
        knowledge: dict[str, Any],
        conflict_resolution: str = "merge",
    ) -> dict[str, Any]: ...
    def start_election(self) -> bool: ...
    def send_heartbeat(self) -> bool: ...
    def batch_sync(
        self, sync_tasks: list[dict[str, Any]], conflict_resolution: str = "merge"
    ) -> dict[str, Any]: ...
    def get_statistics(self) -> dict[str, Any]: ...
    def ping(self) -> bool: ...
    def validate_internal_state(self) -> None: ...
