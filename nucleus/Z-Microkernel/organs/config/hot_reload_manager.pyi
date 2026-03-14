from .config_bus import ConfigBus as ConfigBus, Event as Event
from .config_loader import Config as Config, FileConfigLoader as FileConfigLoader, ValidationError as ValidationError
from .config_watcher import ChangeType as ChangeType, ConfigChangedEvent as ConfigChangedEvent
from _typeshed import Incomplete
from collections.abc import Callable as Callable
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum

class ReloadStatus(Enum):
    PENDING = 'pending'
    IN_PROGRESS = 'in_progress'
    SUCCESS = 'success'
    FAILED = 'failed'

@dataclass
class ReloadResult:
    component_type: str
    component_id: str
    status: ReloadStatus
    timestamp: datetime = field(default_factory=datetime.now)
    error: str | None = ...
    metadata: dict = field(default_factory=dict)

class HotReloadManager:
    config_loader: Incomplete
    config_bus: Incomplete
    def __init__(self, config_loader: FileConfigLoader, config_bus: ConfigBus) -> None: ...
    def register_worker_handler(self, worker_id: str, handler: Callable[[Config], None]): ...
    def register_tool_handler(self, tool_id: str, handler: Callable[[Config], None]): ...
    def reload_worker(self, worker_id: str) -> ReloadResult: ...
    def reload_tool(self, tool_id: str) -> ReloadResult: ...
    def broadcast_change(self, event: ConfigChangedEvent): ...
    def get_reload_history(self, limit: int = 10) -> list[ReloadResult]: ...
    def get_reload_statistics(self) -> dict: ...
