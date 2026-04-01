from dataclasses import dataclass

SEVERITY_INFO: str
SEVERITY_WARN: str
SEVERITY_ERROR: str

@dataclass
class AuditEvent:
    id: str
    event_type: str
    domain: str
    actor: str
    payload: dict
    timestamp: str
    severity: str
    def to_dict(self) -> dict: ...

class AuditQueryEngine:
    def __init__(self, db_path: str | None = None) -> None: ...
    def record(
        self, event_type: str, domain: str, actor: str, payload: dict, severity: str = ...
    ) -> AuditEvent: ...
    def query(
        self,
        *,
        domain: str | None = None,
        event_type: str | None = None,
        severity: str | None = None,
        since: str | None = None,
        limit: int = 50,
    ) -> list[AuditEvent]: ...
    def get(self, event_id: str) -> AuditEvent | None: ...
    def count(self, domain: str | None = None) -> int: ...
    def purge_before(self, timestamp: str) -> int: ...
