from enum import StrEnum
from typing import Any

from _typeshed import Incomplete

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

logger: Incomplete

class PluginState(StrEnum):
    REGISTERED = "registered"
    ACTIVE = "active"
    INACTIVE = "inactive"
    ERROR = "error"

class BosPlugin(BaseMembrane):
    plugin_id: str
    plugin_version: str
    plugin_tags: list[str]
    plugin_author: str
    plugin_description: str
    def __init__(self) -> None: ...
    def configure(self, config: dict[str, Any]) -> None: ...
    def activate(self) -> bool: ...
    def deactivate(self) -> bool: ...
    def health_check(self) -> dict[str, Any]: ...
    def describe(self) -> dict[str, Any]: ...
    @property
    def state(self) -> PluginState: ...
    @property
    def is_active(self) -> bool: ...
