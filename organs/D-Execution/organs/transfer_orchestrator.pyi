from dataclasses import dataclass
from typing import Any

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

@dataclass
class TransferTask:
    task_id: str
    source_domain: str
    target_domain: str
    knowledge: dict[str, Any]
    status: str
    progress: float = ...
    result: dict[str, Any] | None = ...
    error: str | None = ...
    created_at: float = ...
    updated_at: float = ...

@dataclass
class TransferResult:
    task_id: str
    status: str
    entities_transferred: int
    relations_transferred: int
    validation_passed: bool
    metrics: dict[str, float]
    timestamp: float = ...

class TransferOrchestrator(BaseMembrane):
    tasks: dict[str, TransferTask]
    pending_tasks: list[str]
    in_progress_tasks: list[str]
    completed_tasks: list[str]
    failed_tasks: list[str]
    total_tasks: int
    total_transferred: int
    total_failed: int
    def __init__(self, metadata_path: str) -> None: ...
    def submit_transfer(
        self, source_domain: str, target_domain: str, knowledge: dict[str, Any]
    ) -> str: ...
    def execute_transfer(self, task_id: str) -> TransferResult | None: ...
    def batch_execute(self, task_ids: list[str]) -> list[TransferResult]: ...
    def get_task(self, task_id: str) -> TransferTask | None: ...
    def get_statistics(self) -> dict[str, Any]: ...
    def ping(self) -> bool: ...
    def validate_internal_state(self) -> None: ...
