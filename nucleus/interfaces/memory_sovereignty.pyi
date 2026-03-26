from __future__ import annotations

from typing import Any

class MemorySovereigntyContext:
    owner_id: str
    primary_scope: str
    role_id: str
    task_id: str
    mount_summary: dict[str, Any]

    def __init__(
        self,
        owner_id: str,
        primary_scope: str,
        role_id: str = "",
        task_id: str = "",
        mount_summary: dict[str, Any] = ...,
    ) -> None: ...

    def to_dict(self) -> dict[str, Any]: ...
