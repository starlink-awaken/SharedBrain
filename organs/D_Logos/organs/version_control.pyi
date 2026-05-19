from dataclasses import dataclass
from datetime import datetime

from _typeshed import Incomplete

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

class BaseMembrane:
    metadata_path: Incomplete
    organ_name: Incomplete
    organ_id: str
    def __init__(self, metadata_path: str = "unknown") -> None: ...
    def initialize(self) -> None: ...
    def shutdown(self) -> None: ...
    def call(self, *a: object, **kw: object) -> object: ...
    @property
    def status(self) -> object: ...
    @status.setter
    def status(self, v: object) -> None: ...

@dataclass
class VersionCommit:
    hash: str
    short_hash: str
    message: str
    author: str
    date: datetime
    files_changed: list[str]

@dataclass
class ChangeSummary:
    total_commits: int
    commits: list[dict]
    added_files: list[str]
    modified_files: list[str]
    deleted_files: list[str]

class GitVC(BaseMembrane):
    repo_path: Incomplete
    def __init__(self, repo_path: str = ".") -> None: ...
    def commit(self, message: str, files: list[str] | None = None) -> str: ...
    def history(self, limit: int = 10, file: str | None = None) -> list[VersionCommit]: ...
    def rollback(self, commit_hash: str) -> None: ...
    def changelog(self, since: str | None = None, until: str | None = None) -> ChangeSummary: ...
    def get_current_version(self) -> str | None: ...
    def get_current_branch(self) -> str: ...
    def list_branches(self) -> list[str]: ...
