import time
import types
from dataclasses import dataclass, field
from pathlib import Path

from _typeshed import Incomplete

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

def scan_input_file_content(file_path: str) -> tuple[bool, str]: ...

@dataclass
class SandboxDiff:
    staging_id: str
    agent_id: str
    task_id: str
    created_at: float = field(default_factory=time.time)
    added_files: list[str] = field(default_factory=list)
    modified_files: list[str] = field(default_factory=list)
    deleted_files: list[str] = field(default_factory=list)
    patch_content: str = ...
    @property
    def has_changes(self) -> bool: ...
    def to_dict(self) -> dict[str, object]: ...

class SandboxSecurityError(Exception): ...
class DiskQuotaExceededError(Exception): ...

class WorkspaceSandbox(BaseMembrane):
    agent_id: Incomplete
    task_id: Incomplete
    master_path: Incomplete
    writable_patterns: Incomplete
    quota_bytes: Incomplete
    private_path: Incomplete
    staging_id: Incomplete
    staging_path: Incomplete
    def __init__(
        self,
        agent_id: str,
        task_id: str,
        master_path: Path,
        writable_patterns: list[str] | None = None,
        base_workspace_dir: Path | None = None,
        base_staging_dir: Path | None = None,
        quota_bytes: int = ...,
        security_manager: object | None = None,
    ) -> None: ...
    def enter(self) -> WorkspaceSandbox: ...
    def exit(self) -> SandboxDiff: ...
    def cleanup(self) -> None: ...
    def __enter__(self) -> WorkspaceSandbox: ...
    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: types.TracebackType | None,
    ) -> None: ...
