from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Any

from _typeshed import Incomplete

__all__ = [
    "StorageBackend",
    "SnapshotInfo",
    "OptimizedSnapshotManager",
    "SnapshotManager",
    "get_snapshot_manager",
]

class StorageBackend(Enum):
    SQLITE = "sqlite"
    FILE = "file"
    MEMORY = "memory"

@dataclass
class SnapshotInfo:
    snapshot_id: str
    timestamp: datetime
    size_bytes: int
    backend: StorageBackend
    metadata: dict[str, Any]

class OptimizedSnapshotManager:
    backend: Incomplete
    storage_path: Incomplete
    def __init__(self, backend: StorageBackend = ..., storage_path: str | None = None) -> None: ...
    def save_snapshot(
        self, snapshot_id: str, data: Any, metadata: dict[str, Any] | None = None
    ) -> SnapshotInfo: ...
    def load_snapshot(self, snapshot_id: str) -> Any: ...
    def delete_snapshot(self, snapshot_id: str) -> bool: ...
    def list_snapshots(self) -> list[SnapshotInfo]: ...

SnapshotManager = OptimizedSnapshotManager

def get_snapshot_manager(
    backend: StorageBackend = ..., storage_path: str | None = None
) -> OptimizedSnapshotManager: ...
