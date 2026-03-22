from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any

from _typeshed import Incomplete

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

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
    metadata: dict[str, Any] = field(default_factory=dict)
    backend: StorageBackend = ...
    def to_dict(self) -> dict[str, Any]: ...

class OptimizedSnapshotManager(BaseMembrane):
    base_path: Incomplete
    backend: Incomplete
    def __init__(
        self,
        base_path: str,
        backend: StorageBackend | str | None = None,
        storage_path: str | None = None,
        **_: Any,
    ) -> None: ...
    def create_snapshot(
        self, source_path: str | Path, metadata: dict[str, Any] | None = None, **_: Any
    ) -> SnapshotInfo: ...
    def rollback(
        self, snapshot_id: str, target_path: str | None = None, force: bool = False, **_: Any
    ) -> dict[str, Any]: ...
    def delete_snapshot(self, snapshot_id: str) -> bool: ...
    def list_snapshots(self) -> list[str]: ...
