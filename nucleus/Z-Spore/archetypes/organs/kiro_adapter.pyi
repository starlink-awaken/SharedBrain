from dataclasses import dataclass
from typing import Any

from _typeshed import Incomplete

from nucleus.Z_Spore.engine.agent_daemon_base import AgentDaemonBase

__all__ = ["KiroTaskResult", "KiroAdapterDaemon"]

@dataclass
class KiroTaskResult:
    task_id: str
    success: bool
    content: str
    error: str | None = ...
    timestamp: float = ...

class KiroAdapterDaemon(AgentDaemonBase):
    kiro_cli_path: Incomplete
    timeout: Incomplete
    sandbox_env: Incomplete
    response_dir: Incomplete
    def __init__(
        self, kiro_cli_path: str = "kiro", timeout: int = 300, sandbox_env: bool = True, **kwargs
    ) -> None: ...
    def process_task(self, task_payload: dict[str, Any]) -> dict[str, Any]: ...
    def deliver_task(self, task: dict[str, Any]) -> str: ...
    def poll_response(self, task_id: str, timeout: int = 3600) -> dict[str, Any]: ...
    def get_result(self, task_id: str) -> KiroTaskResult | None: ...
    def validate_internal_state(self) -> bool: ...

class BaseAdapterDaemon:
    @staticmethod
    def deliver_task(task: dict[str, Any]) -> None: ...
    @staticmethod
    def poll_response(task_id: str, timeout: int) -> dict[str, Any]: ...
