from collections.abc import Callable as Callable
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum

from _typeshed import Incomplete

from .config_bus import ConfigBus as ConfigBus
from .config_bus import Event as Event
from .config_loader import Config as Config
from .config_loader import FileConfigLoader as FileConfigLoader
from .config_loader import ValidationError as ValidationError
from .config_watcher import ChangeType as ChangeType
from .config_watcher import ConfigChangedEvent as ConfigChangedEvent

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
