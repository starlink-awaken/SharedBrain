import builtins
from dataclasses import dataclass

ADR_DRAFT: str
ADR_REVIEW: str
ADR_DECIDED: str
ADR_ACCEPTED: str
ADR_SUPERSEDED: str

@dataclass
class ADRRecord:
    id: str
    title: str
    status: str
    context: str
    decision: str
    consequences: str
    author: str
    created_at: str
    updated_at: str
    def to_dict(self) -> dict[str, str]: ...

class SQLiteADRStorage:
    def __init__(self, db_path: str | None = None) -> None: ...
    def create(self, title: str, context: str, author: str = "@Prime") -> ADRRecord: ...
    def get(self, adr_id: str) -> ADRRecord | None: ...
    def list(self, status: str | None = None) -> list[ADRRecord]: ...
    def update(self, adr_id: str, decision: str = "", consequences: str = "") -> bool: ...
    def transition(self, adr_id: str, new_status: str) -> bool: ...
    def search(self, query: str) -> builtins.list[ADRRecord]: ...
