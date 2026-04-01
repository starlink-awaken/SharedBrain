from __future__ import annotations

from typing import Any

class MemorySovereigntyContext:
    owner_id: str
    primary_scope: str
    role_id: str
    task_id: str
    mount_summary: dict[str, Any]
    sovereignty_level: str

    def __init__(
        self,
        owner_id: str,
        primary_scope: str,
        role_id: str = "",
        task_id: str = "",
        mount_summary: dict[str, Any] = ...,
        sovereignty_level: str = "",
    ) -> None: ...

    def to_dict(self) -> dict[str, Any]: ...
    def visible_scopes(self) -> set[str]: ...
    def can_access(self, *, owner_id: str = "", governance_scope: str = "") -> bool: ...
