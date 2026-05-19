from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path

from _typeshed import Incomplete

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

class StorageBackend(Enum):
    FILE = "file"
    SQLITE = "sqlite"
    MEMORY = "memory"
    REFLINK = "reflink"
    HARDLINK = "hardlink"
    COPY = "copy"

@dataclass
class SnapshotInfo:
    snapshot_id: str
    source_path: str
    snapshot_path: str
    created_at: float
    metadata: dict[str, object] = field(default_factory=dict)
    backend: StorageBackend = ...
    def to_dict(self) -> dict[str, object]: ...

class OptimizedSnapshotManager(BaseMembrane):
    base_path: Incomplete
    backend: Incomplete
    def __init__(
        self,
        base_path: str,
        backend: StorageBackend | str | None = None,
        storage_path: str | None = None,
        **_: object,
    ) -> None: ...
    def create_snapshot(
        self, source_path: str | Path, metadata: dict[str, object] | None = None, **_: object
    ) -> SnapshotInfo: ...
    def rollback(
        self, snapshot_id: str, target_path: str | None = None, force: bool = False, **_: object
    ) -> dict[str, object]: ...
    def delete_snapshot(self, snapshot_id: str) -> bool: ...
    def list_snapshots(self) -> list[str]: ...
