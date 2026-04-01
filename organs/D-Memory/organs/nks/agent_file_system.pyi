import time
from dataclasses import dataclass, field

from _typeshed import Incomplete

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

@dataclass
class FileNode:
    path: str
    hash: str
    size: int
    created_at: float
    modified_at: float
    content_type: str
    metadata: dict = field(default_factory=dict)

@dataclass
class OperationLog:
    op_id: str
    operation: str
    path: str
    snapshot_id: str | None = ...
    timestamp: float = field(default_factory=time.time)
    metadata: dict = field(default_factory=dict)

@dataclass
class Snapshot:
    snapshot_id: str
    timestamp: float
    description: str
    root_hash: str
    metadata: dict = field(default_factory=dict)

class AgentFileSystem(BaseMembrane):
    root_dir: Incomplete
    db_path: Incomplete
    def __init__(self, root_dir: str, db_path: str | None = None) -> None: ...
    def write_file(
        self,
        path: str,
        content: bytes | str,
        content_type: str = "application/octet-stream",
        metadata: dict | None = None,
        op_id: str | None = None,
    ) -> FileNode: ...
    def read_file(self, path: str) -> bytes: ...
    def delete_file(self, path: str, op_id: str | None = None) -> bool: ...
    def get_file_node(self, path: str) -> FileNode | None: ...
    def list_files(self, directory: str = "") -> list[FileNode]: ...
    def create_snapshot(self, description: str = "", metadata: dict | None = None) -> Snapshot: ...
    def get_snapshot(self, snapshot_id: str) -> Snapshot | None: ...
    def list_snapshots(self, limit: int = 100) -> list[Snapshot]: ...
    def get_operations_log(
        self, since: float | None = None, snapshot_id: str | None = None, limit: int = 1000
    ) -> list[OperationLog]: ...
    def ping(self) -> bool: ...
