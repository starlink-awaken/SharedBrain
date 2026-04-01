import types
from collections.abc import Callable as Callable
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

from _typeshed import Incomplete

logger: Incomplete

@dataclass
class Event:
    topic: str
    data: Any
    timestamp: datetime = field(default_factory=datetime.now)
    source: str | None = ...
    def to_dict(self) -> dict: ...

class Subscription:
    topic: Incomplete
    handler: Incomplete
    once: Incomplete
    cancelled: bool
    def __init__(
        self, topic: str, handler: Callable[[Event], None], once: bool = False
    ) -> None: ...
    def execute(self, event: Event) -> None: ...
    def cancel(self) -> None: ...

class ConfigBus:
    async_mode: Incomplete
    def __init__(self, async_mode: bool = True) -> None: ...
    def publish(self, event: Event) -> None: ...
    def subscribe(
        self, topic: str, handler: Callable[[Event], None], once: bool = False
    ) -> Subscription: ...
    def unsubscribe(self, subscription: Subscription) -> None: ...
    def stop(self) -> None: ...
    def get_subscriber_count(self, topic: str) -> int: ...
    def list_topics(self) -> list[str]: ...
    def __enter__(self): ...
    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: types.TracebackType | None,
    ) -> None: ...
